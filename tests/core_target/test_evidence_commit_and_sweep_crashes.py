"""Concurrent candidates and interruptions at durable storage boundaries."""
from contextlib import closing, contextmanager
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import sqlite3
import subprocess
import sys
from threading import Event

import pytest

from stratbox.core.observability.facts import FactPublisher
from stratbox.core.runtime.source_projection import bind_source_state
from stratbox.core.storage.evidence.store import StateEvidenceStore
from stratbox.core.storage.evidence.acceptance import commit_acceptance
from stratbox.core.storage.source_state import MemorySourceState
from stratbox.shared.data.source_context import SourceCoordinate, SourceUse
from stratbox.shared.data.state_evidence import AcceptedUseRef, AuthorityQuery
from stratbox.shared.errors import StratboxRuntimeError
from stratbox.shared.errors.failures import ExecutionFailure


def _members(prefix):
    return tuple({'accepted_value_id':prefix+str(index), 'value_identity':'value.'+str(index),
        'producer_action_id':'command.fixture', 'producer_authority':'validation',
        'certificate_ids':('certificate.'+str(index),)} for index in range(2))


def test_parallel_candidates_never_acknowledge_a_failed_prefix(tmp_path, monkeypatch):
    with StateEvidenceStore.open(tmp_path/'journal') as journal:
        bad_inside, release = Event(), Event()
        insert = journal._backend._insert_fact
        def fault(fact, raw):
            if fact.run_id == 'bad':
                bad_inside.set()
                if not release.wait(10):
                    raise TimeoutError('Test release was not delivered')
                raise OSError('Candidate failed before its SQLite commit')
            return insert(fact, raw)
        monkeypatch.setattr(journal._backend, '_insert_fact', fault)
        observed = []
        class Observer:
            def offer(self, fact, **kwargs):
                # A separate connection sees only the already committed cut.
                with closing(sqlite3.connect(journal.directory/'ledger.sqlite')) as reader:
                    accepted = reader.execute('SELECT count(*) FROM accepted_uses').fetchone()[0]
                    facts = reader.execute('SELECT count(*) FROM facts').fetchone()[0]
                observed.append((fact.run_id, accepted, facts))
        publisher = FactPublisher(append=journal.journal.append, observer=Observer())

        def publish_candidate(run_id):
            try:
                fact = commit_acceptance(journal.acceptance, commit_id=run_id, run_id=run_id,
                    kind='acceptance.committed', records=_members(run_id))
            except Exception:
                publisher.record_publication_failure()
                raise
            publisher.observe_committed(fact)
            return fact

        with ThreadPoolExecutor(max_workers=2) as pool:
            bad = pool.submit(publish_candidate, 'bad')
            try:
                assert bad_inside.wait(10)
                good = pool.submit(publish_candidate, 'good')
                with closing(sqlite3.connect(journal.directory/'ledger.sqlite')) as reader:
                    assert reader.execute('SELECT count(*) FROM accepted_uses').fetchone()[0] == 0
                    assert reader.execute('SELECT count(*) FROM facts').fetchone()[0] == 0
                assert not good.done() and not observed
            finally:
                release.set()
            with pytest.raises(OSError):
                bad.result(timeout=10)
            fact = good.result(timeout=10)
        assert fact.sequence == 1
        assert journal.acceptance.resolve_commit('bad') is None
        assert observed == [('good', 2, 1)]
        assert publisher.statistics['published'] == 1 and publisher.statistics['failed'] == 1
        journal.validate_integrity()


def _projection_candidate():
    return dict(commit_id='candidate', run_id='fixture', kind='acceptance.committed',
        records=tuple({**record, 'output_name': 'value', 'data_stage': 'raw',
            'source_uses': (SourceUse(SourceCoordinate('source')),)}
        for record in _members('member.')))


def _assert_members(journal, fact):
    members = tuple(journal.evidence.acceptance_records(fact))
    expected = tuple(AcceptedUseRef(journal.journal.stream_id, f'member.{index}', f'value.{index}')
        for index in range(2))
    assert tuple(record['accepted_use_ref'] for record in members) == expected
    for index, ref in enumerate(expected):
        assert journal.evidence.authority(AuthorityQuery('validation_certificate', f'certificate.{index}', ref)).authorized


def test_interruption_after_sqlite_commit_preserves_tail_and_spends_reservation_once(tmp_path, monkeypatch):
    candidate = _projection_candidate()
    with StateEvidenceStore.open(tmp_path/'control', capacity=4) as control, MemorySourceState() as state:
        bind_source_state(control, state)
        control.capacity.reserve_work('work', output_slots=2)
        control.acceptance.commit_acceptance(**candidate, reservation_id='work')
        control_usage = control.usage()

    with StateEvidenceStore.open(tmp_path/'journal', capacity=4) as journal, MemorySourceState() as state:
        bind_source_state(journal, state)
        journal.capacity.reserve_work('work', output_slots=2)
        before = journal.usage()
        transact = journal._backend.ledger.transaction

        @contextmanager
        def lose_response():
            with transact() as connection:
                yield connection
            raise OSError('Acceptance response lost after SQLite COMMIT')

        with monkeypatch.context() as fault:
            fault.setattr(journal._backend.ledger, 'transaction', lose_response)
            fact = commit_acceptance(journal.acceptance, **candidate, reservation_id='work')

        assert journal.journal.checkpoint().tail == fact.sequence == 1
        usage = journal.usage()
        assert usage['records'] == 1 and usage['acceptance_groups'] == 1
        assert usage['reserved_acceptance_groups'] == before['reserved_acceptance_groups'] - 1
        assert usage['bytes'] > 0 and usage['reserved_bytes'] + usage['bytes'] == before['reserved_bytes']
        assert usage['pending_projection_records'] > 0 and usage['pending_projection_bytes'] > 0
        for key in ('reserved_records', 'reserved_accepted_uses', 'reserved_acceptance_groups',
                    'reserved_projection_records', 'reserved_projection_bytes',
                    'pending_projection_records', 'pending_projection_bytes'):
            assert usage[key] == control_usage[key]
        with closing(sqlite3.connect(journal.directory/'ledger.sqlite')) as reader:
            ((sequence, raw, size),) = reader.execute('SELECT sequence,payload,size FROM facts').fetchall()
            assert sequence == fact.sequence and len(raw) == size == usage['bytes']
            assert reader.execute('SELECT sequence,fact FROM acceptance_groups').fetchall() == [(sequence, raw)]
            assert reader.execute('SELECT accepted_id FROM accepted_uses ORDER BY accepted_id').fetchall() == [
                ('member.0',), ('member.1',)]
            assert reader.execute('SELECT * FROM projection_charges').fetchall() == [
                (sequence, usage['pending_projection_records'], usage['pending_projection_bytes'])]

        ordinary = tuple(journal.journal.append(kind='stage.completed', run_id='fixture', reservation_id='work')
            for _ in range(2))
        with pytest.raises(StratboxRuntimeError, match='capacity_exhausted'):
            journal.journal.append(kind='stage.completed', run_id='fixture', reservation_id='work')
        terminal = journal.journal.append(kind='work.finished', run_id='fixture', reservation_id='work')
        assert terminal.sequence == 4
        assert journal.acceptance.resolve_commit('candidate') == fact
        assert journal.journal.read_page().facts == (fact, *ordinary, terminal)
        _assert_members(journal, fact)
        journal.validate_integrity()


def test_interruption_before_sqlite_commit_rolls_back_group_but_keeps_object_charges(tmp_path, monkeypatch):
    candidate = _projection_candidate()
    with StateEvidenceStore.open(tmp_path/'journal') as journal, MemorySourceState() as state:
        bind_source_state(journal, state)
        journal.capacity.reserve_work('work', output_slots=2)
        prior = journal.journal.append(kind='work.started', run_id='fixture', reservation_id='work')
        before = journal.usage()
        transact = journal._backend.ledger.transaction

        @contextmanager
        def refuse_after_staging():
            with transact() as connection:
                yield connection
                assert connection.execute('SELECT count(*) FROM acceptance_groups').fetchone() == (1,)
                raise OSError('Acceptance failed before SQLite COMMIT')

        with monkeypatch.context() as fault:
            fault.setattr(journal._backend.ledger, 'transaction', refuse_after_staging)
            with pytest.raises(OSError, match='failed before SQLite COMMIT'):
                commit_acceptance(journal.acceptance, **candidate, reservation_id='work')

        assert journal.journal.checkpoint().tail == prior.sequence
        assert journal.acceptance.resolve_commit('candidate') is None
        usage = journal.usage()
        for key in ('records', 'bytes', 'acceptance_groups', 'accepted_uses', 'authority_rows',
                    'reserved_records', 'reserved_bytes', 'reserved_accepted_uses', 'reserved_acceptance_groups',
                    'pending_projection_records', 'pending_projection_bytes'):
            assert usage[key] == before[key]
        assert usage['object_bytes'] > before['object_bytes']
        assert usage['reserved_object_bytes'] < before['reserved_object_bytes']

        fact = commit_acceptance(journal.acceptance, **candidate, reservation_id='work')
        assert fact.sequence == prior.sequence + 1
        assert journal.journal.read_page().facts == (prior, fact)
        _assert_members(journal, fact)
        journal.validate_integrity()


@pytest.mark.parametrize('durable', (True, False), ids=('marker-unreadable', 'transaction-open'))
def test_uncertain_sqlite_cut_reopens_to_the_exact_candidate(tmp_path, monkeypatch, durable):
    directory = tmp_path/'journal'
    candidate = _projection_candidate()
    expected = {key: value for key, value in candidate.items() if key != 'commit_id'}
    stale = 'journal.writer_state_stale_reopen_required'
    with StateEvidenceStore.open(directory) as journal:
        journal.capacity.reserve_work('work', output_slots=2)
        transact = journal._backend.ledger.transaction

        @contextmanager
        def break_transaction_exit():
            if durable:
                with transact() as connection:
                    yield connection
            else:
                journal._backend._db.execute('BEGIN IMMEDIATE')
                yield journal._backend._db
                assert journal._backend._db.in_transaction
            raise OSError('The transaction exit lost its response')

        def unavailable_marker(*args):
            raise OSError('The acceptance marker could not be read')

        monkeypatch.setattr(journal._backend.ledger, 'transaction', break_transaction_exit)
        if durable:
            monkeypatch.setattr(journal._backend, '_read_acceptance_cut', unavailable_marker)
        with pytest.raises(ExecutionFailure, match='acceptance.commit_unknown') as failure:
            commit_acceptance(journal.acceptance, **candidate, reservation_id='work')
        assert failure.value.outcome == 'unknown'
        for read in (journal.journal.checkpoint, journal.journal.read_page, lambda: journal.acceptance.resolve_commit('candidate', **expected)):
            with pytest.raises(StratboxRuntimeError, match=stale):
                read()
        with pytest.raises(StratboxRuntimeError, match=stale):
            journal.journal.append(kind='work.finished', run_id='fixture', reservation_id='work')

        with StateEvidenceStore.open(directory) as recovered:
            fact = recovered.acceptance.resolve_commit('candidate', **expected)
            if durable:
                assert fact.sequence == 1
                assert recovered.journal.read_page().facts == (fact,)
                _assert_members(recovered, fact)
            else:
                assert fact is None
                assert recovered.journal.read_page().facts == ()
                assert recovered.usage()['accepted_uses'] == 0
            assert recovered.journal.append(kind='run.finished', run_id='fixture').sequence == 1 + durable
            recovered.validate_integrity()


@pytest.mark.parametrize('phase', ('before_unlink', 'after_unlink'))
def test_process_exit_during_sweep_recovers_exact_usage_and_preserves_live_roots(tmp_path, phase):
    program = r'''
import os,sys
from pathlib import Path
from stratbox.core.storage.evidence.store import StateEvidenceStore
from stratbox.shared.data.state_evidence import AcceptedUseRef
j=StateEvidenceStore.open(sys.argv[1])
for name in ('retired','live'):
    j.acceptance.commit_acceptance(commit_id=name,run_id='fixture',records=({
        'accepted_value_id':name,'value_identity':name,'producer_action_id':'fixture',
        'producer_authority':'validation','certificate_ids':('certificate',)},))
j.journal.register_consumer('projection')
j.journal.acknowledge('projection',j.journal.read_page())
j.journal.prune(2)
j.retire_accepted((AcceptedUseRef(j.journal.stream_id,'retired','retired'),))
j.retire_group('retired')
original=Path.unlink
def crash(path,*args,**kwargs):
    if path.parent==j._backend.objects.directory and len(path.name)==64:
        if sys.argv[2]=='after_unlink':original(path,*args,**kwargs)
        os._exit(82 if sys.argv[2]=='after_unlink' else 81)
    return original(path,*args,**kwargs)
Path.unlink=crash
j.collect_objects()
raise AssertionError('No eligible object reached the deletion boundary')
'''
    process = subprocess.run([sys.executable, '-c', program, str(tmp_path/'journal'), phase], timeout=30)
    assert process.returncode == (82 if phase == 'after_unlink' else 81)
    with StateEvidenceStore.open(tmp_path/'journal') as journal:
        live = AcceptedUseRef(journal.journal.stream_id, 'live', 'live')
        retired = AcceptedUseRef(journal.journal.stream_id, 'retired', 'retired')
        assert journal.evidence.authority(AuthorityQuery('validation_certificate', 'certificate', live)).authorized
        assert journal.evidence.authority(AuthorityQuery('validation_certificate', 'certificate', retired)).status == 'retired'
        for _ in range(20):
            journal.validate_integrity()
            usage = journal.usage()
            files = tuple((journal.directory/'objects').iterdir())
            assert usage['objects'] == len(files)
            assert usage['object_bytes'] == sum(path.stat().st_size for path in files)
            if journal.collect_objects(limit=1)['objects_deleted'] == 0:
                break
        else:
            pytest.fail('The finite orphan set did not converge')
        assert journal.evidence.accepted_record(live)['value_identity'] == 'live'
        assert journal.collect_objects()['objects_deleted'] == 0
        assert journal.usage()['accepted_uses'] == 1
        assert journal.usage()['accepted_uses_total'] == 2


def test_process_exit_after_link_publication_recovers_without_relaxing_object_quota(tmp_path):
    program = r'''
import os,sys
from stratbox.core.storage.evidence.store import StateEvidenceStore
j=StateEvidenceStore.open(sys.argv[1],max_objects=5)
j.acceptance.commit_acceptance(commit_id='live',run_id='fixture',records=({
    'accepted_value_id':'live','value_identity':'live','producer_action_id':'fixture'},))
assert j.usage()['objects']==4
original=os.link
def crash(source,destination,*args,**kwargs):
    original(source,destination,*args,**kwargs)
    os._exit(83)
os.link=crash
j._backend.objects.put('proof.value',{'orphan':'interrupted-publish'})
'''
    process=subprocess.run([sys.executable,'-c',program,str(tmp_path/'journal')],timeout=30)
    assert process.returncode==83
    directory=tmp_path/'journal'/'objects'
    before=tuple(directory.iterdir())
    assert len(before)==6 and sum(path.name.startswith('.stage-') for path in before)==1
    with StateEvidenceStore.open(tmp_path/'journal',max_objects=5) as journal:
        assert journal.usage()['objects']==5 and not any(path.name.startswith('.stage-') for path in directory.iterdir())
        live=AcceptedUseRef(journal.journal.stream_id,'live','live')
        assert journal.evidence.accepted_record(live)['value_identity']=='live'
        assert journal.collect_objects()['objects_deleted']==1
        assert journal.usage()['objects']==4
        journal.validate_integrity()
