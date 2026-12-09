"""The state aggregate validates and publishes coherent lifecycle changes."""
from collections import Counter
from collections.abc import ItemsView, KeysView, ValuesView
from concurrent.futures import Future
from dataclasses import FrozenInstanceError, replace
from types import MappingProxyType, SimpleNamespace

import pytest

from stratbox.actions.model import MethodRef, PortContract
from stratbox.actions.plan.models import (
    BoundCommand, CollectTask, CommandTask, DispatchTask, MapTask, PreparedPlan, RepeatTask,
)
from stratbox.core.execution.state.run import RunState
from stratbox.core.execution.state.transitions import Outcome, StateProtocolError
from stratbox.core.execution.state.task import command_classification
from stratbox.core.execution.state.workload import ExpansionStep, TemplateShape


def registered_run(kind='command', *, additional_tasks=(), template_tasks=()):
    template = PreparedPlan('fixture.template', template_tasks, (), {}, 'template', 'build')
    command = BoundCommand('command.fixture.state', MethodRef(__name__ + ':unused'), {},
                           {}, {'value': PortContract('value')})
    spec = {
        'command': CommandTask('step', command, {}, scope_id='scope'),
        'collect': CollectTask('step', (), scope_id='scope'),
        'map': MapTask('step', template, (0,), scope_id='scope'),
        'repeat': RepeatTask('step', template, 0, scope_id='scope'),
        'dispatch': DispatchTask('step', 'fixture.dat', {'file': template}, scope_id='scope'),
    }[kind]
    plan = PreparedPlan('fixture.state', (spec, *additional_tasks), (), {}, 'state', 'build')
    run = RunState('run-test', plan)
    run.register_initial(plan.tasks)
    return run


def assert_command_tally(run):
    snapshot = run.workload_snapshot()
    tally = snapshot.workload
    stages = Counter(task.state for task in run.tasks.values() if task.descriptor.kind == 'command')
    expected_outcomes = {outcome.value: stages.pop(outcome.value, 0) for outcome in Outcome}
    assert snapshot.revision == run.snapshot().revision
    assert tally.pending == stages.pop('pending', 0)
    assert tally.active == sum(stages.values())
    assert tally.settled == sum(expected_outcomes.values())
    assert tally.registered_commands == tally.pending + tally.active + tally.settled
    assert snapshot.as_dict()['workload']['outcomes'] == expected_outcomes
    return snapshot


@pytest.mark.parametrize(('kind', 'reason', 'outcome', 'allowed'), [
    ('command', 'readiness', 'skipped', True),
    ('command', 'readiness', 'blocked', True),
    ('command', 'graph', 'succeeded', False),
    ('command', 'validated_empty', 'succeeded', False),
    ('command', 'confirmed', 'succeeded', False),
    ('collect', 'graph', 'succeeded', True),
    ('map', 'graph', 'cancelled', True),
    ('repeat', 'graph', 'failed', True),
    ('dispatch', 'graph', 'unknown', True),
    ('dispatch', 'validated_empty', 'partial', False),
])
def test_task_transition_authority_is_specific_to_phase_and_kind(kind, reason, outcome, allowed):
    run = registered_run(kind)
    before = run.snapshot()
    counts_before = assert_command_tally(run)
    if not allowed:
        with pytest.raises(StateProtocolError):
            run.finish_task('step', outcome, reason=reason)
        assert run.snapshot() == before
        assert run.workload_snapshot() == counts_before
        return

    run.finish_task('step', outcome, reason=reason)
    after = run.snapshot()
    assert after.revision == before.revision + 1
    assert after.as_dict()['tasks'] == {'step': outcome}
    counts_after = assert_command_tally(run)
    with pytest.raises(StateProtocolError):
        run.finish_task('step', 'failed', reason='drain')
    assert run.snapshot() == after
    assert run.workload_snapshot() == counts_after


def test_input_preparation_returns_to_pending_after_its_own_completed_future():
    run = registered_run()
    run.start_run()
    task = run.tasks['step']
    future = Future()
    task.runtime.claims = {'worker': 1}
    run.begin_input_preparation('step', future)
    preparing = run.snapshot()
    assert preparing.as_dict()['tasks'] == {'step': 'preparing_inputs'}
    preparing_counts = assert_command_tally(run)
    assert (preparing_counts.workload.pending, preparing_counts.workload.active) == (0, 1)
    assert task.future is future
    with pytest.raises(AttributeError):
        task.future = None
    with pytest.raises(StateProtocolError):
        run.release_task_future('step')
    prepared = ({'value': 8}, {'parameter': 1}, {}, {}, None)
    with pytest.raises(StateProtocolError):
        run.inputs_prepared('step', future, prepared)
    stranger = Future()
    stranger.set_result(prepared)
    assert run.inputs_prepared('step', stranger, prepared) is False
    assert run.snapshot() == preparing
    assert run.workload_snapshot() == preparing_counts
    future.set_result(prepared)
    with pytest.raises(StateProtocolError):
        run.release_task_future('step')
    run.inputs_prepared('step', future, prepared)
    assert task.future is None
    assert run.snapshot().as_dict()['tasks'] == {'step': 'pending'}
    assert run.snapshot().revision == preparing.revision + 1
    tally = assert_command_tally(run).workload
    assert (tally.pending, tally.active) == (1, 0)


@pytest.mark.parametrize(('mode', 'physical_stage'), [
    ('producer', 'running'), ('shared', 'waiting_shared'), ('reused', 'awaiting_acceptance'),
])
def test_physical_completion_and_acceptance_require_the_current_operation(mode, physical_stage):
    run = registered_run()
    run.start_run()
    task = run.tasks['step']
    run.set_wait_ticket('step', 1)
    pending = run.snapshot()
    pending_counts = assert_command_tally(run)
    with pytest.raises(StateProtocolError):
        run.reserve_work_start('step', 'physical', 'generation', 'key')
    assert run.snapshot() == pending
    assert run.workload_snapshot() == pending_counts

    task.runtime.capacity_reserved = True
    claims = MappingProxyType({'worker': 1})
    physical = Future()
    if mode == 'producer':
        reservation = run.reserve_work_start('step', 'physical', 'generation', 'key')
        reserved = run.snapshot()
        reserved_counts = assert_command_tally(run)
        assert reserved.tasks[0].stage == 'pending'
        assert run.start_work('step', replace(reservation), physical, worker_claims=claims) is False
        assert run.snapshot() == reserved
        assert run.workload_snapshot() == reserved_counts
        with pytest.raises(StateProtocolError, match='eligible worker handoff'):
            run.start_work('step', reservation, physical, worker_claims={})
        assert run.snapshot() == reserved
        assert run.start_work('step', reservation, physical, worker_claims=claims) is True
    elif mode == 'shared':
        assert run.join_work('step', 'physical', 'generation', 'key', physical) is True
    else:
        physical.set_result(object())
        run.reuse_work('step', 'physical', 'key', physical, 'succeeded')

    executing = run.snapshot().tasks[0]
    assert task.future is physical
    assert (executing.stage, executing.execution_mode, executing.wait_ticket, executing.outcome) == (
        physical_stage, mode, None, None,
    )
    executing_counts = assert_command_tally(run)
    assert executing_counts.workload.active == 1
    if mode != 'reused':
        assert executing.physical_outcome is None
        assert run.observe_physical_completion('step', Future(), 'succeeded') is False
        assert run.workload_snapshot() == executing_counts
        physical.set_result(object())
        assert run.observe_physical_completion('step', physical, 'succeeded') is True
    observed = run.snapshot().tasks[0]
    assert (observed.stage, observed.physical_outcome, observed.outcome) == ('awaiting_acceptance', 'succeeded', None)
    assert assert_command_tally(run).workload.active == 1

    acceptance = Future()
    task.runtime.claims = {'worker': 1}
    run.begin_acceptance('step', acceptance)
    assert task.future is acceptance
    accepting = run.snapshot()
    accepting_counts = assert_command_tally(run)
    with pytest.raises(StateProtocolError):
        run.reserve_commit('step', 'commit')
    assert run.snapshot() == accepting
    assert run.workload_snapshot() == accepting_counts
    acceptance.set_result(object())
    commit = run.reserve_commit('step', 'commit')
    committing = run.snapshot()
    committing_counts = assert_command_tally(run)
    assert (committing_counts.workload.active, committing_counts.workload.settled) == (1, 0)
    assert committing.tasks[0].stage == 'committing' and committing.tasks[0].outcome is None
    assert run.finish_task('step', 'succeeded', reason='confirmed', token=replace(commit)) is False
    assert run.snapshot() == committing
    assert run.workload_snapshot() == committing_counts
    run.finish_task('step', 'succeeded', reason='confirmed', token=commit,
                    outputs={'value': 1}, output_uses={'value': object()})
    finished = run.snapshot()
    assert finished.tasks[0].outcome == 'succeeded'
    finished_counts = assert_command_tally(run)
    assert finished_counts.workload.outcomes.succeeded == 1
    assert task.future is acceptance
    run.release_task_future('step')
    run.release_task_future('step')
    assert task.future is None
    assert run.snapshot() == finished
    assert run.workload_snapshot() == finished_counts


def test_workload_keeps_distinct_outcomes_for_all_seven_terminal_stages():
    command = registered_run().tasks['step'].spec
    commands = tuple(replace(command, task_id=outcome.value) for outcome in Outcome)
    run = registered_run('collect', additional_tasks=commands)
    first = assert_command_tally(run)
    assert first.workload.total_commands == first.workload.pending == 7
    run.start_run()

    for outcome in ('succeeded', 'partial'):
        run.tasks[outcome].runtime.capacity_reserved = True
        run.tasks[outcome].runtime.claims = {'worker': 1}
        physical, acceptance = Future(), Future()
        physical.set_result(object())
        acceptance.set_result(object())
        run.reuse_work(outcome, 'physical', 'key', physical, 'succeeded')
        run.begin_acceptance(outcome, acceptance)
        commit = run.reserve_commit(outcome, f'commit-{outcome}')
        run.finish_task(outcome, outcome, reason='confirmed', token=commit)
    for outcome in ('skipped', 'blocked'):
        run.finish_task(outcome, outcome, reason='readiness')
    for outcome in ('failed', 'unknown'):
        run.finish_task(outcome, outcome, reason='operation_failure')
    run.request_task_cancel('cancelled')
    run.finish_task('step', 'succeeded', reason='graph')

    terminal = assert_command_tally(run).workload
    assert terminal.pending == terminal.active == 0
    assert terminal.settled == terminal.registered_commands == terminal.total_commands == 7
    assert (terminal.outcomes.succeeded, terminal.outcomes.partial, terminal.outcomes.unknown) == (1, 1, 1)
    for task_id in run.tasks:
        run.compact_task(task_id, final=True)
    assert assert_command_tally(run).workload == terminal


def test_releasing_a_logical_operation_keeps_the_shared_future_for_other_consumers():
    consumer_spec = replace(registered_run().tasks['step'].spec, task_id='other')
    run = registered_run(additional_tasks=(consumer_spec,))
    run.start_run()
    producer, consumer = run.tasks.values()
    for task in (producer, consumer):
        task.runtime.capacity_reserved = True
    claims = MappingProxyType({'worker': 1})
    physical = Future()
    start = run.reserve_work_start('step', 'physical', 'generation', 'key')
    run.start_work('step', start, physical, worker_claims=claims)
    run.join_work('other', 'physical', 'generation', 'key', physical)
    physical.set_result(object())
    run.observe_physical_completion('step', physical, 'failed')
    run.finish_task('step', 'failed', reason='operation_failure')
    run.release_task_future('step')

    assert producer.future is None
    assert consumer.future is physical
    assert run.snapshot().as_dict()['tasks'] == {'step': 'failed', 'other': 'waiting_shared'}
    assert run.observe_physical_completion('other', physical, 'failed') is True


def test_registration_publishes_all_children_and_metadata_in_one_revision():
    command = registered_run().tasks['step'].spec
    run = registered_run('map', template_tasks=(command,))
    run.start_run()
    shape = TemplateShape({command_classification(command): 1}, False)
    run.declare_map_membership('step', count=1, template_shape=shape)
    child = replace(command, task_id='step/item0/work', scope_id='step/item0/scope')
    scope = SimpleNamespace(scope_id=child.scope_id)
    before = run.snapshot()
    known = assert_command_tally(run)
    assert (known.workload.known_unregistered_commands, known.expansion.known_map_members) == (1, 1)
    run.declare_map_membership('step', count=1, template_shape=shape)
    assert run.workload_snapshot() == known
    with pytest.raises(StateProtocolError):
        run.declare_map_membership('step', count=2, template_shape=shape)
    with pytest.raises(StateProtocolError):
        run.register_expansion('step', ExpansionStep('map', 1), (child,), (scope,), binding=None, expansion={})
    with pytest.raises(StateProtocolError):
        run.register_expansion('step', ExpansionStep('map', 0), (), (scope,), binding=None, expansion={})
    step = ExpansionStep('map', 0)
    with pytest.raises(StateProtocolError):
        run.register_expansion('step', step, (child, child), (scope,), binding=None, expansion={'ordinal': 1})
    assert run.snapshot() == before
    assert run.workload_snapshot() == known
    assert run.tasks['step'].runtime.expansion is None
    run.register_expansion('step', step, (child,), (scope,), binding=None, expansion={'ordinal': 1})
    after = run.snapshot()
    assert (after.revision, after.root_ids, after.scope_ids) == (before.revision + 1, ('step',), (child.scope_id,))
    parent, member = after.tasks
    assert (parent.stage, member.stage) == ('expanding', 'pending')
    assert (member.task_id, member.parent_task_id, member.scope_id) == (child.task_id, 'step', child.scope_id)
    assert run.tasks['step'].runtime.expansion == {'ordinal': 1}
    assert before.as_dict()['tasks'] == {'step': 'pending'}
    registered = assert_command_tally(run)
    assert registered.revision == known.revision + 1
    assert registered.workload.known_unregistered_commands == registered.expansion.open_structures == 0
    assert registered.workload.known_commands == registered.workload.registered_commands == 1
    assert registered.expansion.registered_map_members == 1
    with pytest.raises(StateProtocolError):
        run.register_expansion('step', step, (child,), (scope,), binding=None, expansion={})
    assert run.workload_snapshot() == registered


def test_registering_one_slice_uses_only_its_parent_and_new_children(monkeypatch):
    class LookupRegistry(dict):
        def __iter__(self):
            pytest.fail('A single expansion must not scan existing registry entries')

        def keys(self):
            return KeysView(self)

        def values(self):
            return ValuesView(self)

        def items(self):
            return ItemsView(self)

    unrelated = replace(registered_run('repeat').tasks['step'].spec, task_id='unrelated')
    child = replace(registered_run().tasks['step'].spec, task_id='step/item0/work')
    run = registered_run('map', additional_tasks=(unrelated,), template_tasks=(child,))
    run.start_run()
    run.declare_map_membership('step', count=1, template_shape=TemplateShape({command_classification(child): 1}, False))
    tasks = LookupRegistry(run.tasks)
    monkeypatch.setattr(run, '_tasks', tasks)
    monkeypatch.setattr(run, '_tasks_view', MappingProxyType(tasks))
    monkeypatch.setattr(run._workload, '_structures', LookupRegistry(run._workload._structures))

    run.register_expansion('step', ExpansionStep('map', 0), (child,), (), binding=None, expansion={})

    assert run.tasks[child.task_id].descriptor.parent_task_id == 'step'
    snapshot = run.workload_snapshot()
    assert snapshot.workload.registered_commands == snapshot.expansion.registered_map_members == 1
    assert snapshot.expansion.open_structures == snapshot.expansion.unresolved_structures == 1


def test_group_cancellation_publishes_one_revision_and_keeps_registered_reservations():
    command = registered_run().tasks['step'].spec
    pending = replace(command, task_id='pending', scope_id='pending')
    starting = replace(command, task_id='starting', scope_id='starting')
    finished = replace(command, task_id='finished', scope_id='finished')
    repeat_spec = registered_run('repeat', template_tasks=(pending, starting, finished)).tasks['step'].spec
    repeat = replace(repeat_spec, task_id='repeat', scope_id='repeat')
    reserved = replace(registered_run('dispatch').tasks['step'].spec, task_id='reserved', scope_id='reserved')
    run = registered_run('dispatch', template_tasks=(repeat, reserved))
    run.start_run()
    run.declare_dispatch_branch('step', key='file', template_shape=TemplateShape({}, True))
    run.register_expansion('step', ExpansionStep('dispatch', 'file'), (repeat, reserved), (), binding=None, expansion={})
    run.declare_repeat_pass('repeat', pass_number=1, template_shape=TemplateShape({command_classification(command): 3}, False))
    run.register_expansion('repeat', ExpansionStep('repeat', 1), (pending, starting, finished), (), binding=None, expansion={})
    run.finish_task('finished', 'skipped', reason='readiness')
    run.set_wait_ticket('pending', 1)
    run.set_wait_ticket('starting', 2)
    run.tasks['starting'].runtime.capacity_reserved = True
    start = run.reserve_work_start('starting', 'physical', 'generation', 'key')
    completion = run.reserve_structural_completion('reserved')
    before = run.snapshot()
    before_counts = assert_command_tally(run)

    assert run.request_cancel('scope') is True
    cancelled = run.snapshot()
    assert cancelled.revision == before.revision + 1
    assert cancelled.as_dict()['waiting_tickets'] == {'starting': 2}
    assert {task.task_id: (task.stage, task.cancel_requested) for task in cancelled.tasks} == {
        'step': ('expanding', True),
        'repeat': ('expanding', True),
        'reserved': ('pending', True),
        'pending': ('cancelled', True),
        'starting': ('pending', True),
        'finished': ('skipped', False),
    }
    assert run.work_start_current('starting', start)
    cancelled_counts = assert_command_tally(run)
    assert cancelled_counts.revision == before_counts.revision + 1
    assert (cancelled_counts.workload.pending, cancelled_counts.workload.outcomes.cancelled) == (1, 1)
    assert cancelled_counts.cancel_requested is False
    with pytest.raises(StateProtocolError):
        run.finish_task('step', 'cancelled', reason='cancelled')
    assert run.finish_task('reserved', 'succeeded', reason='graph', token=replace(completion)) is False
    assert run.request_cancel('scope') is True
    assert run.snapshot() == cancelled
    assert run.workload_snapshot() == cancelled_counts
    assert run.finish_task('reserved', 'succeeded', reason='graph', token=completion) is True
    assert next(task for task in run.snapshot().tasks if task.task_id == 'reserved').cancel_requested


def test_explicit_run_phases_keep_future_and_snapshot_in_agreement():
    run = registered_run()
    first = run.snapshot()
    assert first.phase == 'admitted' and not run.future.done()
    with pytest.raises(StateProtocolError):
        run.finish(SimpleNamespace(outcome='succeeded'))
    with pytest.raises(StateProtocolError):
        run.begin_finish()
    assert run.snapshot() == first
    run.start_run()
    active = run.snapshot()
    assert active.phase == 'active' and active.revision == first.revision + 1
    with pytest.raises(StateProtocolError):
        run.start_run()
    assert run.snapshot() == active
    run.finish_task('step', 'skipped', reason='readiness')
    run.begin_finish()
    finishing = run.snapshot()
    assert finishing.phase == 'finishing' and not run.future.done()
    assert run.request_cancel() is False
    assert run.snapshot() == finishing
    result = SimpleNamespace(outcome='succeeded')
    run.finish(result)
    finished = run.snapshot()
    assert run.future.result(timeout=0) is result
    assert finished.phase == 'finished' and finished.outcome == 'succeeded'
    assert finished.as_dict()['done'] is True
    with pytest.raises(StateProtocolError):
        run.finish(SimpleNamespace(outcome='failed'))
    assert run.snapshot() == finished


def test_snapshot_payload_is_frozen_and_stable_across_task_compaction():
    run = registered_run('collect')
    tasks = run.tasks
    before = run.snapshot()
    with pytest.raises(TypeError):
        tasks['new'] = tasks['step']
    with pytest.raises(AttributeError):
        tasks['step'].state = 'failed'
    with pytest.raises(FrozenInstanceError):
        before.revision = 0
    with pytest.raises(FrozenInstanceError):
        before.tasks[0].scope_id = 'changed'

    with pytest.raises(StateProtocolError):
        run.finish_task('step', 'succeeded', reason='graph', outputs={'items': (1,)})
    assert run.snapshot() == before
    run.finish_task('step', 'succeeded', reason='graph')
    complete = run.snapshot()
    run.compact_task('step')
    compact = run.snapshot()
    assert complete.tasks == compact.tasks
    assert compact.as_dict()['tasks'] == {'step': 'succeeded'}
    snapshot_dict = compact.as_dict()
    snapshot_dict['tasks']['step'] = 'failed'
    assert compact.as_dict()['tasks'] == {'step': 'succeeded'}
    assert before.as_dict()['tasks'] == {'step': 'pending'}


@pytest.mark.parametrize('scope_id', [None, 'scope'])
def test_snapshot_records_cancellation_at_terminal_transition(scope_id):
    early = CollectTask('early', (), scope_id='scope')
    run = registered_run(additional_tasks=(early,))
    run.start_run()
    run.finish_task('early', 'succeeded', reason='graph')
    with pytest.raises(StateProtocolError, match='cancellation was not requested'):
        run.finish_task('step', 'cancelled', reason='cancelled')
    task = run.tasks['step']
    task.runtime.capacity_reserved = True
    physical = Future()
    physical.set_result(object())
    run.reuse_work('step', 'physical', 'key', physical, 'succeeded')
    acceptance = Future()
    acceptance.set_result(object())
    task.runtime.claims = {'worker': 1}
    run.begin_acceptance('step', acceptance)
    commit = run.reserve_commit('step', 'commit')

    run.request_cancel(scope_id)
    late_status, early_status = run.snapshot().tasks
    assert (late_status.stage, late_status.cancel_requested) == ('committing', True)
    assert (early_status.outcome, early_status.cancel_requested) == ('succeeded', False)
    run.finish_task('step', 'succeeded', reason='confirmed', token=commit)
    terminal = run.snapshot()
    assert (terminal.tasks[0].outcome, terminal.tasks[0].cancel_requested) == ('succeeded', True)
    assert terminal.tasks[1] == early_status
    for task_id in run.tasks:
        run.release_task_future(task_id)
        run.compact_task(task_id, final=True)
    run.begin_finish()
    run.finish(SimpleNamespace(outcome='succeeded'))
    run.release_result_metadata()
    assert run.snapshot().tasks == terminal.tasks
