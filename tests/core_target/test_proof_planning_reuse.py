"""Shared immutable proofs are encoded once across ports and logical consumers."""
from collections import Counter
from dataclasses import replace
from threading import Event
from time import monotonic, sleep
from types import MappingProxyType

import pytest

from plan_helpers import authored_plan
from stratbox.actions.model import MethodRef, PortContract, ReuseContract
from stratbox.actions.plan.models import BoundCommand, CommandTask, PreparedPlan, ValueRef
from stratbox.core.execution.service import ExecutionService
from stratbox.core.storage.evidence.store import StateEvidenceStore
from stratbox.core.storage.evidence import objects as object_module
from stratbox.core.storage.evidence import proofs as proof_module
from stratbox.core.storage.evidence.proofs import ProofPlanner, expand_record
from stratbox.shared.data.assessment import Assessment
from stratbox.shared.data.datasets.models import SourceDataset
from stratbox.shared.data.source_context import SourceCoordinate, SourceUse
from stratbox.shared.data.state_evidence import AcceptedUseRef, AuthorityQuery
from stratbox.shared.data.codecs.identity import fingerprint


ENTERED, RELEASE, CALLS = Event(), Event(), []


@pytest.fixture(autouse=True)
def reset_gate():
    ENTERED.clear()
    RELEASE.clear()
    CALLS.clear()
    yield
    RELEASE.set()


@pytest.fixture
def proof_counts(monkeypatch):
    encodings, hashes = Counter(), Counter()
    encode, digest = object_module._object_bytes, object_module.sha256
    def counted_encode(kind, value):
        raw = encode(kind, value)
        if kind.startswith('proof.'):
            encodings[raw] += 1
        return raw
    def counted_hash(raw=b''):
        if b'["kind","proof.' in raw[:160]:
            hashes[raw] += 1
        return digest(raw)
    monkeypatch.setattr(object_module, '_object_bytes', counted_encode)
    monkeypatch.setattr(object_module, 'sha256', counted_hash)
    return encodings, hashes


def shared_value():
    uses = tuple(SourceUse(SourceCoordinate('source.' + str(index)), 'input', 'observed')
        for index in range(129))
    return SourceDataset('fixture.proofs', ({'subject':'one', 'value':42},), source_uses=uses,
        assessment=Assessment('complete', observed=('one',), qualifications=frozenset({'observed'})))


def emit(inputs, settings, context):
    CALLS.append(1)
    if settings['shared']:
        ENTERED.set()
        assert RELEASE.wait(5)
    return {'value' + str(index):inputs['value'] for index in range(settings['ports'])}


def plan(ports, *, shared=False):
    outputs = {'value' + str(index):PortContract('dataset', SourceDataset) for index in range(ports)}
    command = BoundCommand('command.fixture.proof-planning', MethodRef(__name__ + ':emit', work_dependencies=() if shared else None),
        {'ports':ports, 'shared':shared}, {'value':PortContract('dataset', SourceDataset)}, outputs,
        reuse=ReuseContract.deterministic_work() if shared else ReuseContract())
    task = CommandTask('work', command, {'value':shared_value()})
    return authored_plan(PreparedPlan('proof-planning', (task,), (),
        {name:ValueRef('work', name) for name in outputs}, 'proof-planning', 'build'))


def selected_proofs(counts):
    return {raw:count for raw, count in counts.items()
        if b'data.source_use' in raw or b'data.assessment' in raw}


@pytest.mark.parametrize('ports', (3, 10))
def test_runtime_multiport_shared_proofs_encode_and_hash_once_per_physical_body(proof_counts, ports):
    encodings, hashes = proof_counts
    with StateEvidenceStore.memory() as journal, ExecutionService(store=journal) as service:
        with service.run(plan(ports)) as result:
            assert result.outcome == 'succeeded', result.diagnostics
            uses = tuple(result.accepted_use('value' + str(index)) for index in range(ports))
            assert len(set(uses)) == ports
            # Two source-use chunks and one shared assessment body. First
            # publication hashes planning bytes, supplied bytes and stored bytes.
            assert len(selected_proofs(encodings)) == 3
            assert set(selected_proofs(encodings).values()) == {1}
            assert set(selected_proofs(hashes).values()) == {3}
            records = tuple(journal.evidence.accepted_record(use) for use in uses)
            assert len({record['record_ref'] for record in records}) == ports
            assert all(record['source_uses'] == records[0]['source_uses'] for record in records)
            assert all(record['assessment'] == records[0]['assessment'] for record in records)
            # Actual canonical reads remain full digest checks.
            assert min(selected_proofs(hashes).values()) > 3


def test_shared_physical_work_reuses_proofs_across_separate_consumer_commits(proof_counts):
    encodings, hashes = proof_counts
    with StateEvidenceStore.memory() as journal, ExecutionService(store=journal) as service:
        work = plan(3, shared=True)
        first = service.submit(work)
        try:
            assert ENTERED.wait(3)
            second = service.submit(work)
            deadline = monotonic() + 3
            while second.snapshot()['tasks']['work'] != 'waiting_shared' and monotonic() < deadline:
                sleep(.002)
            assert second.snapshot()['tasks']['work'] == 'waiting_shared'
        finally:
            RELEASE.set()
        with first.result(5) as left, second.result(5) as right:
            assert left.outcome == right.outcome == 'succeeded'
            refs = tuple(result.accepted_use('value' + str(index))
                for result in (left, right) for index in range(3))
            assert len(set(refs)) == 6 and CALLS == [1]
            assert len(selected_proofs(encodings)) == 3
            assert set(selected_proofs(encodings).values()) == {1}
            assert set(selected_proofs(hashes).values()) == {3}


def commit(journal, identity, *, vector=(), assessment=None, trusted=()):
    records = ({'accepted_value_id':identity, 'value_identity':'same-value',
        'producer_action_id':'command.fixture', 'source_uses':vector,
        'trusted_source_uses':trusted, 'assessment':assessment},)
    return journal.acceptance.commit_acceptance(commit_id=identity, run_id='run', records=records)


@pytest.mark.parametrize('proxy', (False, True), ids=('mutable-dict', 'aliased-proxy'))
def test_nested_mutable_assessment_is_replanned_and_detached_between_commits(proof_counts, proxy):
    original = {'coordinate':'first'}
    assessment = Assessment(coverage=MappingProxyType(original) if proxy else original)
    with StateEvidenceStore.memory() as journal:
        first = commit(journal, 'first', assessment=assessment)
        original['coordinate'] = 'second'
        second = commit(journal, 'second', assessment=assessment)
        left, = journal.evidence.acceptance_records(first)
        right, = journal.evidence.acceptance_records(second)
        assert left['assessment'].coverage == {'coordinate':'first'}
        assert right['assessment'].coverage == {'coordinate':'second'}
        assert len(selected_proofs(proof_counts[0])) == 2
        assert set(selected_proofs(proof_counts[0]).values()) == {1}


def test_mutable_dataclass_field_is_detached_before_prepared_proof_publication():
    coverage = {'coordinate':'captured'}
    with StateEvidenceStore.memory() as journal:
        planner = journal._backend._proof_planner
        compact, planned = planner.record({'assessment':Assessment(coverage=coverage)})
        coverage['coordinate'] = 'changed after preparation'
        planner.publish(planned)
        expanded = expand_record(compact, journal._backend.objects, max_bytes=100000)
        assert expanded['assessment'].coverage == {'coordinate':'captured'}


@pytest.mark.parametrize('missing', (False, True), ids=('corrupt', 'missing'))
def test_cached_proof_publication_never_repairs_unexpected_external_damage(tmp_path, missing):
    assessment = Assessment(observed=('shared',))
    with StateEvidenceStore.open(tmp_path / 'ledger') as journal:
        first = commit(journal, 'first', assessment=assessment)
        record, = journal.evidence.acceptance_records(first)
        proof = journal.evidence.read_object(record['record_ref'])['proof_refs']['assessment']
        path = journal.directory / 'objects' / proof.digest
        if missing:
            path.unlink()
        else:
            path.write_bytes(b'x' * proof.size)
        with pytest.raises(ValueError, match='evidence.object_missing' if missing else 'evidence.object_corrupt'):
            commit(journal, 'second', assessment=assessment)
        assert journal.journal.checkpoint().tail == 1 and journal.usage()['accepted_uses'] == 1
        assert journal.acceptance.resolve_commit('second') is None


def test_lookup_signature_collision_cannot_rebind_different_immutable_leaves(monkeypatch):
    monkeypatch.setattr(proof_module, '_identity_key', lambda value: ('collision', 0))
    with StateEvidenceStore.memory() as journal:
        left = (SourceUse(SourceCoordinate('left')),)
        right = (SourceUse(SourceCoordinate('right')),)
        first = commit(journal, 'first', vector=left)
        second = commit(journal, 'second', vector=right)
        assert next(journal.evidence.acceptance_records(first))['source_uses'] == left
        assert next(journal.evidence.acceptance_records(second))['source_uses'] == right


def test_same_proof_bytes_never_transfer_authority_and_exact_retry_stays_idempotent(proof_counts):
    vector = (SourceUse(SourceCoordinate('source'), 'input', 'verified'),)
    with StateEvidenceStore.memory() as journal:
        first = commit(journal, 'first', vector=vector, trusted=vector)
        before = journal.usage()['objects']
        assert commit(journal, 'first', vector=vector, trusted=vector) == first
        assert journal.usage()['objects'] == before
        with pytest.raises(ValueError, match='evidence.commit_conflict'):
            commit(journal, 'first', vector=vector)
        assert journal.usage()['objects'] == before
        second = commit(journal, 'second', vector=vector)
        first_ref = next(journal.evidence.acceptance_records(first))['accepted_use_ref']
        second_ref = next(journal.evidence.acceptance_records(second))['accepted_use_ref']
        query = AuthorityQuery('source_use', fingerprint(vector[0]), first_ref, vector[0].coordinate)
        assert journal.evidence.authority(query).authorized
        assert not journal.evidence.authority(replace(query, accepted_use=second_ref)).authorized
        assert set(selected_proofs(proof_counts[0]).values()) == {1}


def test_aborted_group_leaves_no_claim_and_collected_proofs_republish_without_reencoding(monkeypatch, proof_counts):
    value = shared_value()
    with StateEvidenceStore.memory() as journal:
        insert = journal._backend._insert_fact
        def cancel(*args):
            raise RuntimeError('cancelled before commit')
        monkeypatch.setattr(journal._backend, '_insert_fact', cancel)
        with pytest.raises(RuntimeError, match='cancelled before commit'):
            commit(journal, 'cancelled', vector=value.source_uses, assessment=value.assessment)
        assert journal.journal.checkpoint().tail == 0 and journal.usage()['accepted_uses'] == 0
        assert journal.acceptance.resolve_commit('cancelled') is None
        assert journal.collect_objects()['objects_deleted'] > 0
        assert journal.usage()['objects'] == 0 and journal._backend._proof_planner.usage()['bytes'] > 0
        monkeypatch.setattr(journal._backend, '_insert_fact', insert)
        fact = commit(journal, 'next', vector=value.source_uses, assessment=value.assessment)
        assert fact.sequence == 1 and journal.usage()['accepted_uses'] == 1
        assert set(selected_proofs(proof_counts[0]).values()) == {1}
        assert not journal.evidence.authority(AuthorityQuery('source_use', fingerprint(value.source_uses[0]),
            AcceptedUseRef(journal.journal.stream_id, 'cancelled', 'same-value'))).authorized


def test_owner_memo_budgets_fall_back_without_losing_proof_content():
    with StateEvidenceStore.memory() as journal:
        planner = ProofPlanner(journal._backend.objects, max_entries=2, max_objects=3, max_bytes=5000)
        for index in range(20):
            original = {'assessment':Assessment(observed=(str(index),))}
            compact, planned = planner.record(original)
            planner.publish(planned)
            assert expand_record(compact, journal._backend.objects, max_bytes=100000) == original
            usage = planner.usage()
            assert usage['entries'] <= 2 and usage['objects'] <= 3 and usage['bytes'] <= 5000
        wide = {'source_uses':shared_value().source_uses}
        compact, planned = planner.record(wide)
        planner.publish(planned)
        assert expand_record(compact, journal._backend.objects, max_bytes=1000000) == wide
        assert planner.usage()['bytes'] <= 5000
