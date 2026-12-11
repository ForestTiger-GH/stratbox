"""One payload encoding per live sealed generation, with independent leases."""
from concurrent.futures import ThreadPoolExecutor
from threading import Event
from time import monotonic, sleep

import pytest

from plan_helpers import authored_plan
from stratbox.actions.model import MethodRef, PortContract, ReuseContract
from stratbox.actions.plan.models import BoundCommand, CommandTask, PreparedPlan, ValueRef
from stratbox.core.execution.service import ExecutionService
from stratbox.core.execution.values.owned import OwnedValues
from stratbox.core.storage.evidence.store import StateEvidenceStore
from stratbox.core.storage.evidence.sqlite import SQLiteStateEvidence
from stratbox.core.storage.evidence import payloads
from stratbox.shared.data.materials.acquisition import RequestSpec


ENTERED, RELEASE, PHYSICAL_CALLS = Event(), Event(), []
PAYLOAD = bytes(range(256)) * 1024


@pytest.fixture(autouse=True)
def reset_probe():
    ENTERED.clear()
    RELEASE.clear()
    PHYSICAL_CALLS.clear()
    yield
    RELEASE.set()


@pytest.fixture
def encodings(monkeypatch):
    calls = []
    original = payloads.prepare_payload

    def counted(value, objects, *, max_value_bytes, shared_ref=None):
        calls.append(id(value))
        return original(value, objects, max_value_bytes=max_value_bytes, shared_ref=shared_ref)

    monkeypatch.setattr(payloads, 'prepare_payload', counted)
    return calls


def emit(inputs, settings, context):
    PHYSICAL_CALLS.append(1)
    return {'value' + str(index): inputs['value'] for index in range(settings['ports'])}


def gated(inputs, settings, context):
    ENTERED.set()
    assert RELEASE.wait(5)
    return emit(inputs, settings, context)


def plan(ports, *, shared=False):
    outputs = {'value' + str(index): PortContract('payload', bytes) for index in range(ports)}
    command = BoundCommand('command.fixture.payload-preparation',
        MethodRef(__name__ + (':gated' if shared else ':emit'), work_dependencies=() if shared else None), {'ports': ports},
        {'value': PortContract('payload', bytes)}, outputs,
        reuse=ReuseContract.deterministic_work() if shared else ReuseContract())
    task = CommandTask('work', command, {'value': PAYLOAD})
    return authored_plan(PreparedPlan('payload-preparation', (task,), (),
        {name: ValueRef('work', name) for name in outputs}, 'payload-preparation', 'build'))


class RecordingJournal(SQLiteStateEvidence):
    def __init__(self, **limits):
        self.retained_leases = []
        super().__init__(None, capacity=10000, minimum_free_bytes=0, **limits)

    def retain_prepared(self, reference, *, lease_id):
        self.retained_leases.append(lease_id)
        return super().retain_prepared(reference, lease_id=lease_id)


def stage(values, value, journal, lease_id):
    return values.prepare_payload(value, prepare=journal.acceptance.prepare_value,
        retain=journal.acceptance.retain_prepared, lease_id=lease_id)


def test_new_wrapper_reuses_owned_child_geometry_and_preserves_reference_conflicts():
    from dataclasses import replace
    from stratbox.shared.data.datasets.models import SourceDataset
    from stratbox.shared.data.materials.carriers import StagedMaterialRef
    from stratbox.shared.identity import ByteIdentity

    values = OwnedValues(max_bytes=4 * 1024**2)
    reference = StagedMaterialRef('stage', 'provider', 'session', ByteIdentity.of(b'original'))
    dataset = values.seal(SourceDataset('fixture.rows', ({'value': 2, 'row': 1},), lineage=(reference,)),
        'dataset')
    wrapper = values.seal({'rows': (dataset, dataset)}, 'wrapper', as_bundle=True)
    values.release('dataset')
    assert values.descriptor(wrapper).cells == 4
    assert values.references(wrapper) == (reference,)
    assert values.descriptor(wrapper).input_references == (reference,)
    assert values.descriptor(dataset) is not None
    altered = values.seal(replace(dataset, lineage=(replace(reference, identity=ByteIdentity.of(b'altered')),)),
        'other')
    with pytest.raises(ValueError, match='stage.conflicting_descriptor'):
        values.seal({'rows': (dataset, altered)}, 'conflict', as_bundle=True)
    values.release('wrapper')
    values.release('other')
    assert values.resident_bytes == 0


@pytest.mark.parametrize('ports', (3, 10))
def test_multiport_acceptance_encodes_one_shared_payload_with_distinct_accepted_uses(encodings, ports):
    with StateEvidenceStore(RecordingJournal()) as journal, ExecutionService(store=journal) as service:
        with service.run(plan(ports)) as result:
            assert result.outcome == 'succeeded', result.diagnostics
            references = tuple(result.accepted_use('value' + str(index)) for index in range(ports))
            assert len(set(references)) == ports
            assert len({reference.value_identity for reference in references}) == 1
            assert all(result.output('value' + str(index)) == PAYLOAD for index in range(ports))
            assert len(encodings) == 1
            assert len(journal._backend.retained_leases) == ports - 1
            assert len(set(journal._backend.retained_leases)) == 1
            facts = tuple(fact for fact in journal.journal.read(run_id=result.run_id)
                if fact.kind == 'acceptance.committed')
            assert len(facts) == 1
            members = tuple(journal.evidence.acceptance_records(facts[0]))
            assert len(members) == ports
            assert len({member['value_payload_ref'] for member in members}) == 1
            assert journal.evidence.value(references[0], max_bytes=1024**2) == PAYLOAD
        assert journal.usage()['accepted_uses'] == ports
        assert not journal._backend._prepared
        assert journal.usage()['work_reservations'] == 0
    assert PHYSICAL_CALLS == [1]


def test_shared_physical_output_reuses_encoding_and_acquires_each_logical_lease(encodings):
    with StateEvidenceStore(RecordingJournal()) as journal, ExecutionService(store=journal) as service:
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
            left_refs = tuple(left.accepted_use('value' + str(index)) for index in range(3))
            right_refs = tuple(right.accepted_use('value' + str(index)) for index in range(3))
            assert len(set((*left_refs, *right_refs))) == 6
            assert len({reference.value_identity for reference in (*left_refs, *right_refs)}) == 1
            assert len(encodings) == 1
            assert set(journal._backend.retained_leases) == {left.run_id + ':work', right.run_id + ':work'}
            assert journal.usage()['accepted_uses'] == 6
        assert not journal._backend._prepared
        assert journal.usage()['work_reservations'] == 0
    assert PHYSICAL_CALLS == [1]


def test_singleflight_staging_keeps_exact_entry_alive_outside_the_values_lock(monkeypatch):
    values = OwnedValues(max_bytes=4 * 1024**2)
    value = values.seal(PAYLOAD, 'caller')
    entered, finish, second_pinned = Event(), Event(), Event()
    calls = []
    original = payloads.prepare_payload
    preparation_owners = []
    original_pin = values._pin

    def observed_pin(item, owner):
        original_pin(item, owner)
        if item is value and owner.startswith('payload-preparation:'):
            preparation_owners.append(owner)
            if len(preparation_owners) == 2:
                second_pinned.set()

    def blocked(value, objects, *, max_value_bytes, shared_ref=None):
        calls.append(id(value))
        entered.set()
        assert finish.wait(5)
        return original(value, objects, max_value_bytes=max_value_bytes, shared_ref=shared_ref)

    monkeypatch.setattr(payloads, 'prepare_payload', blocked)
    monkeypatch.setattr(values, '_pin', observed_pin)
    with StateEvidenceStore.memory() as journal, ThreadPoolExecutor(2) as pool:
        first = pool.submit(stage, values, value, journal, 'first')
        try:
            assert entered.wait(3)

            second = pool.submit(stage, values, value, journal, 'second')
            # Thread entry alone grants no ownership. Wait for the second
            # actual temporary pin before releasing the shared caller owner.
            assert second_pinned.wait(3)
            assert len(set(preparation_owners)) == 2 and not second.done()
            values.release('caller')
            assert values.descriptor(value) is not None
            assert set(values._owners) == set(preparation_owners)
        finally:
            finish.set()
        left, right = first.result(3), second.result(3)
        assert left == right and len(calls) == 1
        assert journal._backend._prepared == {'first': {left}, 'second': {left}}
        assert values.descriptor(value) is None
        assert not values._entries and not values._owners and values.resident_bytes == 0
        journal.acceptance.release_prepared('first')
        assert journal.collect_objects()['objects_deleted'] == 0
        journal.acceptance.release_prepared('second')
        assert journal.collect_objects()['objects_deleted'] > 0


def test_release_and_reseal_do_not_reuse_an_old_generation_memo(encodings):
    values = OwnedValues(max_bytes=4 * 1024**2)
    with StateEvidenceStore.memory() as journal:
        values.seal(PAYLOAD, 'first')
        first_generation = values.descriptor(PAYLOAD).value_id
        first = stage(values, PAYLOAD, journal, 'first')
        journal.acceptance.release_prepared('first')
        values.release('first')
        assert not values._entries and not values._owners
        values.seal(PAYLOAD, 'second')
        assert values.descriptor(PAYLOAD).value_id != first_generation
        assert stage(values, PAYLOAD, journal, 'second') == first
        assert len(encodings) == 2
        values.release('second')
        journal.acceptance.release_prepared('second')
        assert values.resident_bytes == 0


def test_payload_memo_is_bound_to_its_journal_owner_and_realm(encodings):
    values = OwnedValues(max_bytes=4 * 1024**2)
    values.seal(PAYLOAD, 'caller')
    with StateEvidenceStore.memory() as first, StateEvidenceStore.memory() as second:
        left = stage(values, PAYLOAD, first, 'left')
        right = stage(values, PAYLOAD, second, 'right')
        assert left.realm != right.realm
        assert len(encodings) == 2
        assert first._backend._prepared == {'left': {left}}
        assert second._backend._prepared == {'right': {right}}
    values.release('caller')
    assert not values._entries


def test_known_collection_reprepares_from_the_live_sealed_value(encodings):
    values = OwnedValues(max_bytes=4 * 1024**2)
    values.seal(PAYLOAD, 'caller')
    with StateEvidenceStore.memory() as journal:
        first = stage(values, PAYLOAD, journal, 'first')
        journal.acceptance.release_prepared('first')
        assert journal.collect_objects()['objects_deleted'] > 0
        assert first.digest not in journal._backend.objects._sizes
        assert stage(values, PAYLOAD, journal, 'second') == first
        assert len(encodings) == 2
        assert journal._backend._prepared == {'second': {first}}
        journal.acceptance.release_prepared('second')
    values.release('caller')


@pytest.mark.parametrize('damage', ('missing', 'corrupt'))
def test_unexpected_payload_damage_is_not_hidden_by_repreparation(encodings, damage):
    values = OwnedValues(max_bytes=4 * 1024**2)
    values.seal(PAYLOAD, 'caller')
    with StateEvidenceStore.memory() as journal:
        reference = stage(values, PAYLOAD, journal, 'first')
        journal.acceptance.release_prepared('first')
        if damage == 'missing':
            journal._backend.objects._memory.pop(reference.digest)
        else:
            raw = journal._backend.objects._memory[reference.digest]
            journal._backend.objects._memory[reference.digest] = bytes([raw[0] ^ 1]) + raw[1:]
        with pytest.raises(ValueError, match='evidence.object_' + damage):
            stage(values, PAYLOAD, journal, 'second')
        assert len(encodings) == 1
        assert 'second' not in journal._backend._prepared
    values.release('caller')


def test_session_only_result_is_memoized_without_a_storage_root(encodings):
    values = OwnedValues(max_bytes=1024**2)
    value = values.seal(RequestSpec('https://fixture.invalid/transient'), 'caller')
    with StateEvidenceStore(RecordingJournal()) as journal:
        assert stage(values, value, journal, 'first') is None
        assert stage(values, value, journal, 'second') is None
        assert len(encodings) == 1
        assert not journal._backend.retained_leases and not journal._backend._prepared
        assert journal.usage()['objects'] == 0
    values.release('caller')
    assert not values._entries


def test_missing_payload_retention_port_is_refused_before_execution():
    with StateEvidenceStore.memory() as journal:
        journal.acceptance.retain_prepared = None
        with pytest.raises(TypeError, match='evidence.provider_unsupported'):
            ExecutionService(store=journal)
        assert journal.journal.checkpoint().tail == 0
        assert PHYSICAL_CALLS == []
