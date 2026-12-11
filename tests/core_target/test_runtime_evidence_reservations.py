"""Canonical capacity belongs to each admitted logical use before execution."""
from dataclasses import replace
from concurrent.futures import ThreadPoolExecutor
from threading import Event
from time import monotonic, sleep

import pytest

from plan_helpers import authored_plan
from stratbox.actions.model import MethodRef, PortContract, ReuseContract
from stratbox.actions.plan.models import BoundCommand, CommandTask, MapTask, PreparedPlan, TemplateInput, ValueRef
from stratbox.core.effects.contracts import EffectScope
from stratbox.core.execution.contracts import ExecutionSettings
from stratbox.core.execution.service import ExecutionService
from stratbox.core.observability.diagnostics import diagnostic_for, normalize_exception
from stratbox.core.storage.evidence.store import StateEvidenceStore
from stratbox.core.storage.evidence.sqlite import SQLiteStateEvidence


ENTERED, RELEASE, CALLS = Event(), Event(), []


@pytest.fixture(autouse=True)
def reset_probe():
    global ENTERED, RELEASE, CALLS
    ENTERED, RELEASE, CALLS = Event(), Event(), []
    yield
    RELEASE.set()


def echo(inputs, settings, context):
    CALLS.append(('echo', inputs['value']))
    return {'value': inputs['value']}


def gated(inputs, settings, context):
    CALLS.append(('gated', inputs['value']))
    ENTERED.set()
    assert RELEASE.wait(5)
    return {'value': inputs['value']}


def pair(inputs, settings, context):
    CALLS.append(('pair', inputs['value']))
    return {'left': inputs['value'], 'right': inputs['value']}


def fail(inputs, settings, context):
    raise ValueError('fixture failure')


def unknown_effect(inputs, settings, context):
    def uncertain():
        CALLS.append(('effect', inputs['value']))
        raise OSError('lost external acknowledgement')
    return {'value': context.effect('test.write', 'runtime-reservation-effect', uncertain,
        resource='fixture', intent={'operation': 'write'})}


def settle(inputs, settings, context):
    receipt = inputs['receipt']
    CALLS.append(('settle', receipt.effect_id))
    context.reconcile_effect(receipt.effect_id,
        lambda identity: {'status': 'confirmed', 'effect_id': identity})
    if settings.get('new_claim'):
        context.effect('test.write', 'unreserved-new-effect',
            lambda: CALLS.append(('new-effect', 1)), resource='new', intent={'new': True})
    return {'value': 1}


def command(method='echo', *, shareable=False, effects=(), inputs=None, outputs=None, settings=None):
    return BoundCommand('command.fixture.reservation.' + method,
        MethodRef(__name__ + ':' + method, work_dependencies=() if shareable else None), settings or {},
        inputs or {'value': PortContract('value', int)},
        outputs or {'value': PortContract('value')},
        reuse=ReuseContract.deterministic_work(completed=True) if shareable else ReuseContract(),
        effects=frozenset(effects))


def plan(*tasks, outputs=None):
    return authored_plan(PreparedPlan('reservation.fixture', tuple(tasks), (),
        outputs or {'value': ValueRef(tasks[-1].task_id)}, 'reservation.fixture', 'build'))


def one(method='echo', value=1, **options):
    return plan(CommandTask('work', command(method, **options), {'value': value}))


def eventually(predicate):
    deadline = monotonic() + 3
    while not predicate() and monotonic() < deadline:
        sleep(.002)
    assert predicate()


def no_work_reservations(journal):
    usage = journal.usage()
    assert usage['reserved_bytes'] == 0
    assert usage['reserved_objects'] == 0
    assert usage['reserved_accepted_uses'] == 0


def test_two_runs_cannot_execute_against_the_same_last_accepted_slot():
    journal = StateEvidenceStore.memory(max_accepted_uses=1)
    service = ExecutionService(store=journal, settings=ExecutionSettings(max_workers=2))
    try:
        first = service.submit(one('gated'))
        assert ENTERED.wait(3)
        assert journal.usage()['reserved_accepted_uses'] == 1
        assert journal.usage()['reserved_bytes'] > 0
        second = service.submit(one('echo', 2))
        with second.result(3) as refused:
            assert refused.outcome == 'failed'
            assert 'evidence.capacity_exhausted' in refused.diagnostic_codes
        assert CALLS == [('gated', 1)]
        RELEASE.set()
        with first.result(3) as committed:
            assert committed.outcome == 'succeeded', committed.diagnostics
        assert journal.usage()['accepted_uses'] == 1
        no_work_reservations(journal)
    finally:
        RELEASE.set()
        service.close()


def test_shared_physical_work_reserves_each_consumers_separate_commitment():
    journal = StateEvidenceStore.memory(max_accepted_uses=2)
    service = ExecutionService(store=journal, settings=ExecutionSettings(max_workers=2))
    try:
        first = service.submit(one('gated', shareable=True))
        assert ENTERED.wait(3)
        second = service.submit(one('gated', shareable=True))
        eventually(lambda: second.snapshot()['tasks']['work'] == 'waiting_shared')
        assert journal.usage()['reserved_accepted_uses'] == 2
        RELEASE.set()
        with first.result(3) as left, second.result(3) as right:
            assert left.outcome == right.outcome == 'succeeded'
            assert left.accepted_use() != right.accepted_use()
        assert CALLS == [('gated', 1)]
        assert journal.usage()['accepted_uses'] == 2
        no_work_reservations(journal)
    finally:
        RELEASE.set()
        service.close()


def test_completed_cache_requires_a_new_logical_capacity_reservation():
    journal = StateEvidenceStore.memory(max_accepted_uses=1)
    with ExecutionService(store=journal) as service:
        with service.run(one(shareable=True)) as first:
            assert first.outcome == 'succeeded'
        with service.run(one(shareable=True)) as second:
            assert second.outcome == 'failed'
            assert 'evidence.capacity_exhausted' in second.diagnostic_codes
        assert CALLS == [('echo', 1)]
        no_work_reservations(journal)


@pytest.mark.parametrize('method,effects,outcome', (
    ('echo', (), 'succeeded'), ('fail', (), 'failed'),
    ('unknown_effect', ('test.write',), 'unknown')))
def test_every_terminal_work_outcome_releases_unused_capacity(method, effects, outcome):
    journal = StateEvidenceStore.memory()
    with ExecutionService(store=journal) as service:
        with service.run(one(method, effects=effects)) as result:
            assert result.outcome == outcome, result.diagnostics
        no_work_reservations(journal)


@pytest.mark.parametrize('closing', (False, True))
def test_cancelled_worker_and_service_drain_release_capacity(closing):
    journal = StateEvidenceStore.memory()
    service = ExecutionService(store=journal)
    try:
        handle = service.submit(one('gated'))
        assert ENTERED.wait(3)
        if closing:
            service.close(wait=False, cancel=True)
        else:
            assert handle.cancel()
        RELEASE.set()
        with handle.result(3) as result:
            assert result.outcome == 'cancelled'
        no_work_reservations(journal)
    finally:
        RELEASE.set()
        service.close()


def test_cancel_during_reservation_io_releases_without_starting_handler():
    reserved, continue_reservation = Event(), Event()

    class DelayedReservation(SQLiteStateEvidence):
        def reserve_work(self, identity, **options):
            result = super().reserve_work(identity, **options)
            if not options.get('service_only'):
                reserved.set()
                assert continue_reservation.wait(5)
            return result

    journal = StateEvidenceStore(DelayedReservation(None, capacity=10000, minimum_free_bytes=0))
    service = ExecutionService(store=journal)
    try:
        handle = service.submit(one())
        assert reserved.wait(3)
        assert handle.cancel()
        assert journal.usage()['reserved_accepted_uses'] == 1
        continue_reservation.set()
        with handle.result(3) as result:
            assert result.outcome == 'cancelled'
        assert not CALLS
        no_work_reservations(journal)
    finally:
        continue_reservation.set()
        service.close()


def test_service_close_waits_for_failed_admissions_reservation_release():
    releasing, continue_release = Event(), Event()

    class FailedAdmission(SQLiteStateEvidence):
        def append(self, **record):
            if record['kind'] == 'run.admitted':
                raise OSError('fixture admission publication failed')
            return super().append(**record)

        def release_work(self, identity):
            if identity.startswith('plan:'):
                releasing.set()
                assert continue_release.wait(5)
            return super().release_work(identity)

    journal = StateEvidenceStore(FailedAdmission(None, capacity=10000, minimum_free_bytes=0))
    service = ExecutionService(store=journal)
    try:
        with ThreadPoolExecutor(1) as pool:
            pending = pool.submit(service.submit, one())
            assert releasing.wait(3)
            service.close(wait=False)
            assert not service.wait_closed(.02)
            assert journal.usage()['reserved_bytes'] > 0
            continue_release.set()
            with pytest.raises(OSError, match='admission publication failed'):
                pending.result(3)
        assert service.wait_closed(3)
        assert not CALLS
        no_work_reservations(journal)
    finally:
        continue_release.set()
        service.close()


def test_direct_dependency_minimum_is_reserved_before_multiple_outputs_execute():
    journal = StateEvidenceStore.memory(max_edges=1)
    first = CommandTask('first', command(), {'value': 7})
    second = CommandTask('second', command('pair', outputs={
        'left': PortContract('value'), 'right': PortContract('value')}),
        {'value': ValueRef('first')}, deps=('first',))
    with ExecutionService(store=journal) as service:
        with service.run(plan(first, second, outputs={'value': ValueRef('second', 'left')})) as result:
            assert result.outcome == 'failed'
            assert 'evidence.capacity_exhausted' in result.diagnostic_codes
        assert CALLS == [('echo', 7)]
        assert journal.usage()['accepted_uses'] == 1
        no_work_reservations(journal)


def test_dynamic_instances_share_cumulative_canonical_capacity():
    journal = StateEvidenceStore.memory(max_accepted_uses=2)
    template = plan(CommandTask('item', command(), {'value': TemplateInput('item')}))
    mapped = MapTask('mapped', template, (1, 2, 3, 4), item_output='value', window=2)
    with ExecutionService(store=journal, settings=ExecutionSettings(max_workers=2)) as service:
        with service.run(plan(mapped, outputs={'value': ValueRef('mapped', 'items')})) as result:
            assert result.outcome == 'failed'
        assert len(CALLS) == 2
        assert journal.usage()['accepted_uses'] == 2
        no_work_reservations(journal)


def retained_unknown(service):
    scope = EffectScope('fixture-seed', checkpoint=lambda: None, admit=lambda request: None,
        verify_providers=lambda: None, record=lambda *args, **kwargs: None,
        failure=lambda error, **kwargs: normalize_exception(error)[-1],
        diagnostic=lambda code, stage='effect', **kwargs: diagnostic_for(code, **kwargs),
        retain=lambda occurrence: None, pin=lambda identity: None)

    def uncertain():
        raise OSError('fixture retained unknown effect')

    return service._coordinator.effects.execute(scope, 'test.write', 'retained-effect',
        uncertain, resource='retained', intent={'operation': 'write'})


@pytest.mark.parametrize('new_claim', (False, True))
def test_existing_effect_can_settle_under_output_pressure_without_new_claims(new_claim):
    journal = StateEvidenceStore.memory(max_accepted_uses=1)
    with ExecutionService(store=journal) as service:
        with service.run(one()) as seed:
            assert seed.outcome == 'succeeded'
        receipt = retained_unknown(service)
        work = command('settle', effects=('test.write',), inputs={'receipt': PortContract('receipt')},
            settings={'new_claim': new_claim})
        with service.run(plan(CommandTask('settle', work, {'receipt': receipt}))) as result:
            assert result.outcome == 'failed'
            assert 'evidence.capacity_exhausted' in result.diagnostic_codes
        assert service.lookup_effect(receipt.effect_id).status == 'confirmed'
        assert service.lookup_effect('unreserved-new-effect') is None
        assert ('new-effect', 1) not in CALLS
        no_work_reservations(journal)


def test_mismatched_receipt_cannot_select_settlement_fallback():
    journal = StateEvidenceStore.memory(max_accepted_uses=1)
    with ExecutionService(store=journal) as service:
        with service.run(one()) as seed:
            assert seed.outcome == 'succeeded'
        receipt = retained_unknown(service)
        work = command('settle', effects=('test.write',), inputs={'receipt': PortContract('receipt')})
        forged = replace(receipt, resource='other-resource')
        with service.run(plan(CommandTask('settle', work, {'receipt': forged}))) as result:
            assert result.outcome == 'failed'
        assert ('settle', receipt.effect_id) not in CALLS
        assert service.lookup_effect(receipt.effect_id).status == 'unknown'
        no_work_reservations(journal)


def test_existing_effect_uses_finite_settlement_pool_when_ordinary_journal_is_full():
    journal = StateEvidenceStore.memory(capacity=24, settlement_reserve_records=8)
    with ExecutionService(store=journal) as service:
        receipt = retained_unknown(service)
        for number in range(16):
            journal.journal.append(kind='fixture.retained', run_id='previous', data={'number': number})
        with pytest.raises(RuntimeError, match='evidence.capacity_exhausted'):
            service.submit(one())
        assert not CALLS
        work = command('settle', effects=('test.write',), inputs={'receipt': PortContract('receipt')})
        with service.run(plan(CommandTask('settle', work, {'receipt': receipt}))) as result:
            assert result.outcome == 'succeeded', result.diagnostics
            assert result.output() == 1
            terminal = journal.journal.read(run_id=result.run_id)[-1]
            assert terminal.kind == 'run.finished' and terminal.data['outcome'] == 'succeeded'
        assert service.lookup_effect(receipt.effect_id).status == 'confirmed'
        usage = journal.usage()
        assert 16 < usage['records'] <= usage['max_records'] == 24
        no_work_reservations(journal)
        with pytest.raises(RuntimeError, match='evidence.capacity_exhausted'):
            service.submit(one(value=2))


def test_full_object_store_keeps_effect_truth_and_protected_terminal_facts():
    journal = StateEvidenceStore.memory(max_objects=5)
    with ExecutionService(store=journal) as service:
        receipt = retained_unknown(service)
        for number in range(5):
            journal._backend.objects.put('fixture.capacity', number)
        assert journal.usage()['objects'] == 5
        work = command('settle', effects=('test.write',), inputs={'receipt': PortContract('receipt')})
        with service.run(plan(CommandTask('settle', work, {'receipt': receipt}))) as result:
            assert result.outcome == 'failed'
            assert not result.outputs
            assert 'journal.publication_failed' in result.diagnostic_codes
            terminals = [fact for fact in journal.journal.read(run_id=result.run_id)
                if fact.kind in {'work.finished', 'run.finished'}]
            assert {fact.kind for fact in terminals} == {'work.finished', 'run.finished'}
            for fact in terminals:
                assert fact.data['journal_failed'] is True
                assert fact.data['diagnostic_details_status'] == 'publication_failed'
                assert fact.data['diagnostic_count'] > 0
                assert not {'details_ref', 'findings', 'dependencies'} & fact.data.keys()
        assert service.lookup_effect(receipt.effect_id).status == 'confirmed'
        assert journal.usage()['objects'] == 5
        no_work_reservations(journal)


def test_append_only_provider_is_rejected_at_service_construction():
    class AppendOnly:
        def append(self, **fact):
            raise AssertionError('provider must be rejected before publication')
    with pytest.raises(TypeError, match='evidence.provider_unsupported'):
        ExecutionService(store=AppendOnly())


def test_repeated_service_reuses_the_journals_bound_projection_after_safe_prune():
    from stratbox.actions.catalog.assembly import catalog_snapshot
    from stratbox.core.storage.source_state.projection import SourceStateIndex
    from stratbox.sdk.bootstrap import payload_codecs

    codecs = payload_codecs(catalog_snapshot())
    with StateEvidenceStore.memory() as journal:
        with ExecutionService(store=journal, payload_codecs=codecs) as first:
            state = first.providers['source_state']
            bound_codecs = journal.payload_codecs
            stream_id = first.journal.stream_id
            with first.run(one()) as result:
                reference = result.accepted_use()
            SourceStateIndex(state).advance(journal.journal, evidence=journal.evidence,
                reconcile_capacity=journal.capacity.reconcile_projection_capacity)
        cut = journal.journal.checkpoint().tail
        journal.journal.archive(cut)
        journal.journal.prune(cut)
        with ExecutionService(store=journal, payload_codecs=codecs) as second:
            assert second.journal.stream_id == stream_id
            assert second.providers['source_state'] is state
            assert journal.payload_codecs is bound_codecs
            assert bound_codecs.descriptors == codecs.descriptors
            assert state.checkpoint(stream_id).applied_through == cut
            assert journal.evidence.value(reference) == 1
            with second.run(one(value=2)) as result:
                assert result.outcome == 'succeeded'
            no_work_reservations(journal)


@pytest.mark.parametrize('declared', (False, True))
def test_settlement_capability_is_bound_and_cannot_be_changed_by_resealing(declared):
    from stratbox.actions.catalog import ActionCatalog, DomainCatalog, catalog_snapshot
    from stratbox.actions.model import CommandDefinition
    from stratbox.actions.preparation import prepare
    from stratbox.actions.preparation.verification import validate_catalog_binding
    from stratbox.actions.plan.seal import seal_plan
    definition = CommandDefinition('command.fixture.settlement-policy',
        outputs={'value': PortContract('value')}, method=MethodRef(__name__ + ':echo'),
        effects=frozenset({'test.write'}), settlement_only=declared,
        reuse=ReuseContract(shareable=False, completed=False))
    snapshot = catalog_snapshot(ActionCatalog({definition.id: definition}), DomainCatalog({}))
    prepared = prepare(definition.id, snapshot=snapshot, build_identity='fixture')
    assert prepared.tasks[0].command.settlement_only is declared
    validate_catalog_binding(prepared, snapshot)
    task = prepared.tasks[0]
    forged = seal_plan(replace(prepared, tasks=(replace(task,
        command=replace(task.command, settlement_only=not declared)),)))
    assert forged.fingerprint != prepared.fingerprint
    with pytest.raises(ValueError, match='plan.catalog_mismatch'):
        validate_catalog_binding(forged, snapshot)


def test_declared_settlement_command_cannot_create_a_claim_even_with_capacity():
    journal = StateEvidenceStore.memory()
    with ExecutionService(store=journal) as service:
        receipt = retained_unknown(service)
        work = replace(command('settle', effects=('test.write',),
            inputs={'receipt': PortContract('receipt')}, settings={'new_claim': True}),
            settlement_only=True)
        with service.run(plan(CommandTask('settle', work, {'receipt': receipt}))) as result:
            assert result.outcome == 'failed'
            assert 'evidence.capacity_exhausted' in result.diagnostic_codes
        assert service.lookup_effect(receipt.effect_id).status == 'confirmed'
        assert service.lookup_effect('unreserved-new-effect') is None
        no_work_reservations(journal)
