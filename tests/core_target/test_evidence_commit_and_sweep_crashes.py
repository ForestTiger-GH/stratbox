"""Concurrent candidates and process interruption at irreversible collection steps."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import sqlite3
import subprocess
import sys
from threading import Event

import pytest

from stratbox.core.observability.facts import FactContext, FactPublisher
from stratbox.core.observability.journal import SQLiteJournal
from stratbox.shared.data.state_evidence import AcceptedUseRef, AuthorityQuery


def _members(prefix):
    return tuple({'accepted_value_id':prefix+str(index), 'value_identity':'value.'+str(index),
        'producer_action_id':'command.fixture', 'producer_authority':'validation',
        'certificate_ids':('certificate.'+str(index),)} for index in range(2))


def test_parallel_candidates_never_acknowledge_a_failed_prefix(tmp_path, monkeypatch):
    with SQLiteJournal(tmp_path/'journal') as journal:
        bad_inside, release = Event(), Event()
        insert = journal._insert_fact
        def fault(fact, raw):
            if fact.run_id == 'bad':
                bad_inside.set()
                if not release.wait(10):
                    raise TimeoutError('Test release was not delivered')
                raise OSError('Candidate failed before its SQLite commit')
            return insert(fact, raw)
        monkeypatch.setattr(journal, '_insert_fact', fault)
        observed = []
        class Observer:
            def offer(self, fact, **kwargs):
                # A separate connection sees only the already committed cut.
                with sqlite3.connect(journal.directory/'ledger.sqlite') as reader:
                    accepted = reader.execute('SELECT count(*) FROM accepted_uses').fetchone()[0]
                    facts = reader.execute('SELECT count(*) FROM facts').fetchone()[0]
                observed.append((fact.run_id, accepted, facts))
        publisher = FactPublisher(journal, Observer())
        with ThreadPoolExecutor(max_workers=2) as pool:
            bad = pool.submit(publisher.commit_acceptance, FactContext('bad'),
                commit_id='bad', records=_members('bad'))
            try:
                assert bad_inside.wait(10)
                good = pool.submit(publisher.commit_acceptance, FactContext('good'),
                    commit_id='good', records=_members('good'))
                with sqlite3.connect(journal.directory/'ledger.sqlite') as reader:
                    assert reader.execute('SELECT count(*) FROM accepted_uses').fetchone()[0] == 0
                    assert reader.execute('SELECT count(*) FROM facts').fetchone()[0] == 0
                assert not good.done() and not observed
            finally:
                release.set()
            with pytest.raises(OSError):
                bad.result(timeout=10)
            fact = good.result(timeout=10)
        assert fact.sequence == 1
        assert journal.resolve_commit('bad') is None
        assert observed == [('good', 2, 1)]
        assert publisher.statistics['published'] == 1 and publisher.statistics['failed'] == 1
        journal.validate_integrity()


@pytest.mark.parametrize('phase', ('before_unlink', 'after_unlink'))
def test_process_exit_during_sweep_recovers_exact_usage_and_preserves_live_roots(tmp_path, phase):
    program = r'''
import os,sys
from pathlib import Path
from stratbox.core.observability.journal import SQLiteJournal
from stratbox.shared.data.state_evidence import AcceptedUseRef
j=SQLiteJournal(sys.argv[1])
for name in ('retired','live'):
    j.commit_acceptance(commit_id=name,run_id='fixture',records=({
        'accepted_value_id':name,'value_identity':name,'producer_action_id':'fixture',
        'producer_authority':'validation','certificate_ids':('certificate',)},))
j.register_consumer('projection')
j.acknowledge('projection',j.read_page())
j.prune(2)
j.retire_accepted((AcceptedUseRef(j.stream_id,'retired','retired'),))
j.retire_group('retired')
original=Path.unlink
def crash(path,*args,**kwargs):
    if path.parent==j.objects.directory and len(path.name)==64:
        if sys.argv[2]=='after_unlink':original(path,*args,**kwargs)
        os._exit(82 if sys.argv[2]=='after_unlink' else 81)
    return original(path,*args,**kwargs)
Path.unlink=crash
j.collect_objects()
raise AssertionError('No eligible object reached the deletion boundary')
'''
    process = subprocess.run([sys.executable, '-c', program, str(tmp_path/'journal'), phase], timeout=30)
    assert process.returncode == (82 if phase == 'after_unlink' else 81)
    with SQLiteJournal(tmp_path/'journal') as journal:
        live = AcceptedUseRef(journal.stream_id, 'live', 'live')
        retired = AcceptedUseRef(journal.stream_id, 'retired', 'retired')
        assert journal.authority(AuthorityQuery('validation_certificate', 'certificate', live)).authorized
        assert journal.authority(AuthorityQuery('validation_certificate', 'certificate', retired)).status == 'retired'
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
        assert journal.accepted_record(live)['value_identity'] == 'live'
        assert journal.collect_objects()['objects_deleted'] == 0
        assert journal.usage()['accepted_uses'] == 1
        assert journal.usage()['accepted_uses_total'] == 2


def test_process_exit_after_link_publication_recovers_without_relaxing_object_quota(tmp_path):
    program = r'''
import os,sys
from stratbox.core.observability.journal import SQLiteJournal
j=SQLiteJournal(sys.argv[1],max_objects=5)
j.commit_acceptance(commit_id='live',run_id='fixture',records=({
    'accepted_value_id':'live','value_identity':'live','producer_action_id':'fixture'},))
assert j.usage()['objects']==4
original=os.link
def crash(source,destination,*args,**kwargs):
    original(source,destination,*args,**kwargs)
    os._exit(83)
os.link=crash
j.objects.put('proof.value',{'orphan':'interrupted-publish'})
'''
    process=subprocess.run([sys.executable,'-c',program,str(tmp_path/'journal')],timeout=30)
    assert process.returncode==83
    directory=tmp_path/'journal'/'objects'
    before=tuple(directory.iterdir())
    assert len(before)==6 and sum(path.name.startswith('.stage-') for path in before)==1
    with SQLiteJournal(tmp_path/'journal',max_objects=5) as journal:
        assert journal.usage()['objects']==5 and not any(path.name.startswith('.stage-') for path in directory.iterdir())
        live=AcceptedUseRef(journal.stream_id,'live','live')
        assert journal.accepted_record(live)['value_identity']=='live'
        assert journal.collect_objects()['objects_deleted']==1
        assert journal.usage()['objects']==4
        journal.validate_integrity()
