"""Deterministic journal races and exact custom physical-work identities."""
from dataclasses import replace
from threading import Event

import pytest

from plan_helpers import authored_plan
from stratbox.actions.model import LogicalOutputPolicy, MethodRef, PortContract, ReuseContract, SemanticPredicate
from stratbox.actions.plan.models import (
    BoundCommand, CollectTask, CommandTask, DispatchTask, MapTask, PreparedPlan, RepeatTask, TemplateInput, ValueRef,
)
from stratbox.core.execution.contracts import CommandCompletion, ExecutionSettings
from stratbox.core.execution.service import ExecutionService
from stratbox.core.storage.evidence.store import StateEvidenceStore
from stratbox.core.storage.evidence.sqlite import SQLiteStateEvidence
from stratbox.shared.data.materials.acquisition import RequestSpec
from stratbox.shared.data.materials.carriers import Material
from stratbox.shared.data.physical import JsonEvidence
from stratbox.shared.errors.failures import ExecutionFailure


class GateJournal(SQLiteStateEvidence):
    def __init__(self, kind, *, refusal=None, command_id=None):
        super().__init__(None, capacity=10000, minimum_free_bytes=0)
        self.kind, self.entered, self.release = kind, Event(), Event()
        self.armed, self.once = True, False
        self.refusal, self.command_id = refusal, command_id

    def append(self, **record):
        if (self.armed and record['kind'] == self.kind and not self.once
                and (self.command_id is None or record['command_id'] == self.command_id)):
            self.once = True
            self.entered.set()
            assert self.release.wait(5), 'Controlled journal append was not released'
            if self.refusal is not None:
                raise self.refusal
        return super().append(**record)


def echo(inputs, settings, context):
    return {'value': inputs['value']}


def scalar_plan(value, task='work', *, scope_id=''):
    command = BoundCommand('command.fixture.adversarial_echo', MethodRef(__name__ + ':echo'), {},
        {'value': PortContract('integer', int)}, {'value': PortContract('integer', int)},
        reuse=ReuseContract(shareable=False))
    step = CommandTask(task, command, {'value': value}, scope_id=scope_id)
    return authored_plan(PreparedPlan('adversarial', (step,), (),
        {'value': ValueRef(task)}, 'adversarial', 'test'))


def test_concurrent_submit_during_settlement_keeps_coordinator_running():
    journal = StateEvidenceStore(GateJournal('work.finished'))
    with ExecutionService(store=journal) as service:
        first = service.submit(scalar_plan(1, 'first'))
        try:
            assert journal._backend.entered.wait(3)
            second = service.submit(scalar_plan(2, 'second'))
        finally:
            journal._backend.release.set()
        with first.result(3) as left, second.result(3) as right:
            assert left.outcome == right.outcome == 'succeeded'
            assert (left.output(), right.output()) == (1, 2)
            assert service.state == 'running'


def test_result_close_during_another_runs_settlement_does_not_invalidate_iteration():
    journal = StateEvidenceStore(GateJournal('work.finished'))
    journal._backend.armed = False
    with ExecutionService(store=journal) as service:
        retained = service.run(scalar_plan(1, 'retained'))
        journal._backend.armed = True
        current = service.submit(scalar_plan(2, 'current'))
        try:
            assert journal._backend.entered.wait(3)
            retained_counts = service.workload_snapshot(retained.run_id)
            current_counts = service.workload_snapshot(current.run_id)
            assert retained_counts.run_id != current_counts.run_id
            assert retained_counts.phase == 'finished' and current_counts.phase == 'active'
            retained.close()
            with pytest.raises(KeyError):
                service.workload_snapshot(retained.run_id)
            assert current.workload_snapshot() == current_counts
        finally:
            journal._backend.release.set()
        with current.result(3) as result:
            assert result.outcome == 'succeeded', result.diagnostics
            assert result.output() == 2 and service.state == 'running'


def test_terminal_fact_reservation_refuses_a_cancellation_it_cannot_apply():
    journal = StateEvidenceStore(GateJournal('run.finished'))
    with ExecutionService(store=journal) as service:
        handle = service.submit(scalar_plan(3))
        try:
            assert journal._backend.entered.wait(3)
            during_publication = handle.snapshot()
            assert during_publication['tasks'] == {'work': 'succeeded'}
            assert not during_publication['done'] and not handle.done()
            during_workload = handle.workload_snapshot()
            assert during_workload == service.workload_snapshot(handle.run_id)
            assert during_workload.phase == 'finishing' and during_workload.finalization_status == 'in_progress'
            assert during_workload.run_outcome is None
            assert during_workload.workload.settled == during_workload.workload.registered_commands == 1
            assert during_workload.workload.pending == during_workload.workload.active == 0
            accepted, = (fact for fact in journal.journal.read(run_id=handle.run_id)
                if fact.kind == 'acceptance.committed')
            member, = journal.evidence.acceptance_records(accepted)
            reference = member['accepted_use_ref']
            assert service.protected_accepted_uses((reference,)) == (reference,)
            assert handle.cancel() is False
        finally:
            journal._backend.release.set()
        with handle.result(3) as result:
            assert result.outcome == 'succeeded' and result.output() == 3
            finished = handle.snapshot()
            assert finished['done'] and service.status(result.run_id) == finished
            finished_workload = handle.workload_snapshot()
            assert finished_workload == service.workload_snapshot(result.run_id)
            assert finished_workload.phase == 'finished' and finished_workload.finalization_status == 'finished'
            assert finished_workload.run_outcome == result.outcome
            assert finished_workload.revision > during_workload.revision
            assert finished_workload.workload == during_workload.workload
            terminal = [fact for fact in journal.journal.read(run_id=result.run_id) if fact.kind == 'run.finished']
            assert len(terminal) == 1 and terminal[0].data['outcome'] == result.outcome
        assert handle.snapshot() == finished
        assert handle.workload_snapshot() == finished_workload
        assert during_workload.phase == 'finishing'
        assert not during_publication['done']
        with pytest.raises(KeyError):
            service.status(handle.run_id)
        with pytest.raises(KeyError):
            service.workload_snapshot(handle.run_id)


@pytest.mark.parametrize(('scope_id', 'run_outcome'), ((None, 'cancelled'), ('leaf', 'failed')))
def test_cancel_during_start_publication_closes_attempt_without_dispatching(scope_id, run_outcome):
    journal = StateEvidenceStore(GateJournal('work.started'))
    with ExecutionService(store=journal) as service:
        handle = service.submit(scalar_plan(3, scope_id='leaf'))
        try:
            assert journal._backend.entered.wait(3)
            assert handle.snapshot()['tasks'] == {'work': 'pending'}
            completed_before = service.statistics()['parallelism']['completed_work_by_phase']
            assert handle.cancel(scope_id) is True
            assert handle.snapshot()['tasks'] == {'work': 'pending'}
        finally:
            journal._backend.release.set()
        with handle.result(3) as result:
            assert result.outcome == run_outcome and not result.outputs
            assert handle.snapshot()['tasks'] == {'work': 'cancelled'}
            assert 'execution.deadline' not in result.diagnostic_codes
            assert 'diagnostic.contract_violation' not in result.diagnostic_codes
            facts = journal.journal.read(run_id=handle.run_id)
            start, = (fact for fact in facts if fact.kind == 'work.started')
            finish, = (fact for fact in facts if fact.kind == 'work.finished')
            assert finish.physical_work_id == start.physical_work_id
            assert finish.attempt_id == start.attempt_id
            assert finish.data['outcome'] == 'cancelled' and finish.data['physical_outcome'] is None
            assert not any(fact.kind == 'acceptance.committed' for fact in facts)
        statistics = service.statistics()
        assert statistics['parallelism']['completed_work_by_phase'] == completed_before
        assert statistics['active_physical_work'] == 0
        assert not any(statistics['resource_claims'].values())
        values = service.value_statistics()
        assert values['working_bytes'] == values['resident_bytes'] == 0
        for field in ('reserved_bytes', 'reserved_objects', 'reserved_accepted_uses'):
            assert journal.usage()[field] == 0


CALLS = []


def custom_decode(inputs, settings, context):
    selected = inputs['selector'] + (context.target or '') + context.parameters.get('source_id', '')
    CALLS.append(selected)
    return {'physical': JsonEvidence(inputs['material'], {'selected': selected})}


def custom_acquire(inputs, settings, context):
    selected = inputs['selector'] + settings.get('suffix', '') + (context.target or '') + context.parameters.get('source_id', '')
    CALLS.append(selected)
    return {'material': Material(selected.encode())}


def physical_plan(kind, selector, *, settings=None, target=None, parameters=None):
    if kind == 'material_binding':
        input_name, output_name, method = 'material', 'physical', 'custom_decode'
        inputs = {'material': Material(b'{"a":1,"b":2}'), 'selector': selector}
        ports = {'material': PortContract('material', Material), 'selector': PortContract('selector', str)}
    else:
        input_name, output_name, method = 'request', 'material', 'custom_acquire'
        inputs = {'request': RequestSpec('https://fixture.example/data', observation_id='one'), 'selector': selector}
        ports = {'request': PortContract('request', RequestSpec), 'selector': PortContract('selector', str)}
    work = BoundCommand('command.fixture.' + method, MethodRef(__name__ + ':' + method), settings or {},
        ports, {output_name: PortContract(output_name)},
        target=target, parameters=parameters or {},
        logical_output=LogicalOutputPolicy(kind, input_name, (output_name,)))
    return authored_plan(PreparedPlan('custom.physical', (CommandTask('work', work, inputs),), (),
        {'value': ValueRef('work', output_name)}, 'custom.physical', 'test'))


@pytest.mark.parametrize('kind', ('material_binding', 'acquisition'))
def test_custom_physical_policy_keeps_every_other_input_in_the_work_identity(kind):
    CALLS.clear()
    with ExecutionService() as service:
        with service.run(physical_plan(kind, 'left')) as left, service.run(physical_plan(kind, 'right')) as right:
            assert left.outcome == right.outcome == 'succeeded'
            if kind == 'material_binding':
                assert left.output().value['selected'] == 'left'
                assert right.output().value['selected'] == 'right'
            else:
                assert left.output().data == b'left'
                assert right.output().data == b'right'
        assert CALLS == ['left', 'right']


def test_custom_acquisition_settings_remain_in_the_work_identity():
    CALLS.clear()
    with ExecutionService() as service:
        with service.run(physical_plan('acquisition', 'value', settings={'suffix': '-a'})) as first, \
                service.run(physical_plan('acquisition', 'value', settings={'suffix': '-b'})) as second:
            assert first.output().data == b'value-a'
            assert second.output().data == b'value-b'
        assert CALLS == ['value-a', 'value-b']


def collection_plan():
    base = scalar_plan(7, 'member')
    collection = CollectTask('collection', (ValueRef('member'),), min_items=1)
    dependant_command = replace(base.tasks[0].command, id='command.fixture.collection_dependant')
    dependant = CommandTask('dependant', dependant_command,
                            {'value': ValueRef('collection', 'items', path='0')})
    return authored_plan(replace(base, tasks=(*base.tasks, collection, dependant),
                                 outputs={'value': ValueRef('member')}))


def assert_collection_failure(handle, service, journal):
    with handle.result(3) as result:
        assert result.outcome == 'failed', result.diagnostics
        assert handle.snapshot()['tasks'] == {
            'member': 'succeeded', 'collection': 'failed', 'dependant': 'blocked',
        }
        facts = journal.journal.read(run_id=handle.run_id)
        assert [fact.command_id for fact in facts if fact.kind == 'work.started'] == ['command.fixture.adversarial_echo']
        records = [record for fact in facts if fact.kind == 'acceptance.committed'
                   for record in journal.evidence.acceptance_records(fact)]
        assert len(records) == 1
        assert journal.evidence.value(records[0]['accepted_use_ref'], max_bytes=1024) == 7
        assert journal.usage()['work_reservations'] == 0
        assert service.statistics()['active_physical_work'] == 0


def test_collection_outcome_waits_for_required_publication(monkeypatch):
    entered, release = Event(), Event()
    with StateEvidenceStore.memory() as journal, ExecutionService(store=journal) as service:
        append = journal._backend.append

        def guarded_append(**record):
            if record['kind'] == 'collection.completed':
                entered.set()
                assert release.wait(5), 'Controlled collection append was not released'
                raise OSError('fixture refused collection completion')
            return append(**record)

        monkeypatch.setattr(journal._backend, 'append', guarded_append)
        handle = service.submit(collection_plan())
        try:
            assert entered.wait(3)
            snapshot = handle.snapshot()
            assert snapshot['tasks'] == {'member': 'succeeded', 'collection': 'pending', 'dependant': 'pending'}
            assert snapshot['done'] is False
        finally:
            release.set()
        assert_collection_failure(handle, service, journal)
        assert not any(fact.kind == 'collection.completed' for fact in journal.journal.read(run_id=handle.run_id))


def journal_member(inputs, settings, context):
    if settings['unknown']:
        return CommandCompletion({}, 'unknown')
    return {'value': inputs['value']}


def journal_member_task(task_id, *, unknown, required=True):
    command = BoundCommand(f'command.fixture.journal_{task_id}', MethodRef(__name__ + ':journal_member'),
        {'unknown': unknown}, {'value': PortContract('value')}, {'value': PortContract('value')},
        reuse=ReuseContract(shareable=False, completed=False))
    return CommandTask(task_id, command, {'value': TemplateInput('item')}, required=required)


def journal_member_plan(tasks, output):
    return authored_plan(PreparedPlan('journal.members', tasks, (), {'value': output}, 'journal', 'test'))


def journal_structure_plan(kind, template):
    if kind == 'map':
        task = MapTask('parent', template, (1, 2), item_output='value', window=1)
        output = ValueRef('parent', 'items')
    elif kind == 'repeat':
        task = RepeatTask('parent', template, 1, state_input='item', state_output='value',
                          stop=SemanticPredicate('', 'minimum', 2), max_passes=2)
        output = ValueRef('parent', 'state')
    else:
        task = DispatchTask('parent', 'fixture.dat', {'file': template}, input_name='item',
                            output_port='value', selector_kind='acquisition_kind')
        output = ValueRef('parent', 'value')
    return journal_member_plan((task,), output)


def assert_journal_structure_cleanup(service, journal):
    statistics = service.statistics()
    assert statistics['admitted_nodes'] == statistics['active_physical_work'] == 0
    assert not any(statistics['resource_claims'].values())
    assert journal.usage()['work_reservations'] == 0


@pytest.mark.parametrize(('child_state', 'refusal', 'parent_state'), [
    ('unknown', OSError('fixture refused map completion'), 'unknown'),
    ('succeeded', OSError('fixture refused map completion'), 'failed'),
    ('succeeded', ExecutionFailure('journal.publication_failed', outcome='unknown'), 'unknown'),
], ids=['unknown-candidate', 'known-refusal', 'unknown-publication'])
def test_map_retains_established_outcome_if_required_publication_is_refused(child_state, refusal, parent_state):
    member = journal_member_task('member', unknown=child_state == 'unknown')
    template = journal_member_plan((member,), ValueRef('member'))
    children = {'parent/item0/member': child_state, 'parent/item1/member': child_state}
    with StateEvidenceStore(GateJournal('map.completed', refusal=refusal)) as journal, ExecutionService(store=journal) as service:
        handle = service.submit(journal_structure_plan('map', template))
        try:
            assert journal._backend.entered.wait(3)
            snapshot = handle.snapshot()
            assert snapshot['tasks'] == {'parent': 'expanding', **children}
            assert not snapshot['done']
        finally:
            journal._backend.release.set()
        with handle.result(3) as result:
            assert result.outcome == parent_state, result.diagnostics
            assert handle.snapshot()['tasks'] == {'parent': parent_state, **children}
            assert not result.outputs
            assert 'journal.publication_failed' in result.diagnostic_codes
            facts = journal.journal.read(run_id=handle.run_id)
            assert not any(fact.kind == 'map.completed' for fact in facts)
            assert [fact.data['outcome'] for fact in facts if fact.kind == 'work.finished'] == [child_state] * 2
            if child_state == 'succeeded':
                records = [record for fact in facts if fact.kind == 'acceptance.committed'
                           for record in journal.evidence.acceptance_records(fact)]
                assert [journal.evidence.value(record['accepted_use_ref'], max_bytes=1024)
                        for record in records] == [1, 2]
        assert_journal_structure_cleanup(service, journal)


@pytest.mark.parametrize(('kind', 'child_id'), [
    ('map', 'parent/item0/member'), ('repeat', 'parent/pass1/member'), ('dispatch', 'parent/file/member'),
])
@pytest.mark.parametrize(('child_state', 'parent_state', 'run_outcome'), [
    ('unknown', 'unknown', 'unknown'), ('succeeded', 'blocked', 'failed'),
])
def test_structure_assesses_registered_member_if_work_finish_is_refused(
        kind, child_id, child_state, parent_state, run_outcome):
    # The selected output makes this optional task relevant even with no admitted value.
    member = journal_member_task('member', unknown=child_state == 'unknown', required=False)
    template = journal_member_plan((member,), ValueRef('member'))
    journal = StateEvidenceStore(GateJournal('work.finished', refusal=OSError('fixture refused work completion')))
    with journal, ExecutionService(store=journal) as service:
        handle = service.submit(journal_structure_plan(kind, template))
        try:
            assert journal._backend.entered.wait(3)
            snapshot = handle.snapshot()
            assert snapshot['tasks'] == {'parent': 'expanding', child_id: child_state}
            assert not snapshot['done']
        finally:
            journal._backend.release.set()
        with handle.result(3) as result:
            assert result.outcome == run_outcome, result.diagnostics
            assert handle.snapshot()['tasks'] == {'parent': parent_state, child_id: child_state}
            assert not result.outputs
            assert 'journal.publication_failed' in result.diagnostic_codes
            facts = journal.journal.read(run_id=handle.run_id)
            assert sum(fact.kind == 'instance.admitted' for fact in facts) == 1
            assert sum(fact.kind == 'work.started' for fact in facts) == 1
            assert not any(fact.kind in {'work.finished', 'map.completed', 'iteration.assessed'} for fact in facts)
        assert_journal_structure_cleanup(service, journal)


@pytest.mark.parametrize(('required', 'structure_state', 'run_outcome'), [
    (True, 'unknown', 'unknown'), (False, 'blocked', 'failed'),
])
def test_nested_structure_respects_member_obligations_if_work_finish_is_refused(
        monkeypatch, required, structure_state, run_outcome):
    side_started, side_release = Event(), Event()
    complete = journal_member

    def gated_member(inputs, settings, context):
        if settings['unknown']:
            side_started.set()
            assert side_release.wait(5), 'Controlled side member was not released'
        else:
            assert side_started.wait(5), 'Controlled side member did not start'
        return complete(inputs, settings, context)

    monkeypatch.setattr(f'{__name__}.journal_member', gated_member)
    selected = journal_member_task('selected', unknown=False)
    side = journal_member_task('side', unknown=True, required=required)
    branch = journal_member_plan((selected, side), ValueRef('selected'))
    inner = DispatchTask('inner', 'fixture.dat', {'file': branch}, input_name='item',
                         output_port='value', selector_kind='acquisition_kind')
    template = journal_member_plan((inner,), ValueRef('inner'))
    journal = StateEvidenceStore(GateJournal('work.finished', refusal=OSError('fixture refused work completion'),
                          command_id=selected.command.id))
    with journal, ExecutionService(store=journal, settings=ExecutionSettings(max_workers=2)) as service:
        handle = service.submit(journal_structure_plan('map', template))
        try:
            assert journal._backend.entered.wait(3)
            assert handle.snapshot()['tasks'] == {
                'parent': 'expanding', 'parent/item0/inner': 'expanding',
                'parent/item0/inner/file/selected': 'succeeded', 'parent/item0/inner/file/side': 'running',
            }
        finally:
            journal._backend.release.set()
            side_release.set()
        with handle.result(3) as result:
            assert result.outcome == run_outcome, result.diagnostics
            assert handle.snapshot()['tasks'] == {
                'parent': structure_state, 'parent/item0/inner': structure_state,
                'parent/item0/inner/file/selected': 'succeeded', 'parent/item0/inner/file/side': 'unknown',
            }
            assert not result.outputs
            assert 'journal.publication_failed' in result.diagnostic_codes
            facts = journal.journal.read(run_id=handle.run_id)
            assert sum(fact.kind == 'instance.admitted' for fact in facts) == 2
            confirmed, = (fact for fact in facts if fact.kind == 'work.finished')
            assert confirmed.command_id == side.command.id and confirmed.data['outcome'] == 'unknown'
            accepted, = (fact for fact in facts if fact.kind == 'acceptance.committed')
            member, = journal.evidence.acceptance_records(accepted)
            assert journal.evidence.value(member['accepted_use_ref'], max_bytes=1024) == 'fixture.dat'
        assert_journal_structure_cleanup(service, journal)


def test_collection_output_pin_failure_preserves_accepted_members(monkeypatch):
    with StateEvidenceStore.memory() as journal, ExecutionService(store=journal) as service:
        owner = service._coordinator._values
        pin = owner.pin_graph

        def pin_outputs(value, identity):
            if identity.startswith('output:') and identity.endswith(':collection'):
                raise ExecutionFailure('value.retention_capacity_exhausted')
            return pin(value, identity)

        monkeypatch.setattr(owner, 'pin_graph', pin_outputs)
        handle = service.submit(collection_plan())
        assert_collection_failure(handle, service, journal)
        assert not any(fact.kind == 'collection.completed' for fact in journal.journal.read(run_id=handle.run_id))


@pytest.mark.parametrize('kind', ('material_binding', 'acquisition'))
@pytest.mark.parametrize('dimension', ('target', 'source_id'))
def test_custom_physical_policy_keeps_actual_target_and_logically_named_parameters(kind, dimension):
    CALLS.clear()
    variants = ({'target': '-a'}, {'target': '-b'}) if dimension == 'target' else (
        {'parameters': {'source_id': '-a'}}, {'parameters': {'source_id': '-b'}})
    with ExecutionService() as service:
        with service.run(physical_plan(kind, 'value', **variants[0])) as first, \
                service.run(physical_plan(kind, 'value', **variants[1])) as second:
            assert first.outcome == second.outcome == 'succeeded'
            if kind == 'material_binding':
                assert first.output().value['selected'] == 'value-a'
                assert second.output().value['selected'] == 'value-b'
            else:
                assert first.output().data == b'value-a'
                assert second.output().data == b'value-b'
        assert CALLS == ['value-a', 'value-b']
