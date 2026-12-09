"""Compact workload accounting through ordinary SDK execution."""

from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from dataclasses import FrozenInstanceError
from json import dumps, loads
from threading import Event
from time import monotonic, sleep

import pytest

from stratbox.actions.catalog import ActionCatalog, DomainCatalog
from stratbox.actions.model import (
    Call, CollectCall, CommandDefinition, Condition, DispatchCall, GraphBody, InputRef,
    MapCall, MethodRef, OperationDefinition, OutputRef, PortContract, RepeatUntil,
    ReuseContract, SemanticPredicate,
)
from stratbox.actions.plan.models import MapTask, PreparedPlan
from stratbox.core.execution.admission.binding import AdmissionDecision, assess_constraints
from stratbox.core.execution.contracts import ExecutionSettings
from stratbox.core.execution.graph.engine import GraphEngine
from stratbox.core.execution.state.run import RunState
from stratbox.core.execution.state.task import TaskState
from stratbox.core.execution.state.workload import TemplateShape
from stratbox.core.storage.evidence.store import StateEvidenceStore
from stratbox.sdk import StrategyBox


VALUE = PortContract('value')
ITEMS = PortContract('result_collection', tuple)
OUTCOMES = PortContract('unit_outcomes', tuple, role='diagnostic')
OUTCOME_NAMES = {'succeeded', 'partial', 'failed', 'skipped', 'blocked', 'cancelled', 'unknown'}
ACTIVE_STAGES = {'preparing_inputs', 'running', 'waiting_shared', 'awaiting_acceptance',
                 'accepting', 'committing'}
WAIT = 10
WORK_ENTERED, WORK_RELEASE = Event(), Event()


def echo(inputs, settings, context):
    return {'value': inputs['value']}


def increment(inputs, settings, context):
    return {'value': inputs['value'] + 1}


def held_echo(inputs, settings, context):
    WORK_ENTERED.set()
    assert WORK_RELEASE.wait(WAIT)
    return echo(inputs, settings, context)


def unavailable(inputs, settings, context):
    raise ValueError('The fixture has no collection to return')


def command(method='echo'):
    return CommandDefinition(f'command.fixture.workload_{method}', inputs={'value': VALUE},
        outputs={'value': VALUE}, method=MethodRef(f'{__name__}:{method}'),
        reuse=ReuseContract(shareable=False, completed=False))


def operation(name, steps, outputs, *, inputs=None, ports=None, obligations=()):
    return OperationDefinition(f'operation.fixture.workload_{name}', inputs=inputs or {},
        outputs=ports or {'value': VALUE}, body=GraphBody(steps, outputs, required_completions=obligations))


def chain(work):
    return operation('chain', (Call('first', work.id, {'value': InputRef('value')}),
        Call('second', work.id, {'value': OutputRef('first')})), {'value': OutputRef('second')},
        inputs={'value': VALUE})


def mapped(member, items, *, window=1, preceding=()):
    return operation('map', (*preceding, MapCall('members', member.id, items, item_input='value',
        output_port='value', window=window)),
        {'items': OutputRef('members', 'items'), 'outcomes': OutputRef('members', 'outcomes')},
        ports={'items': ITEMS, 'outcomes': OUTCOMES})


def box_for(*definitions, **kwargs):
    return StrategyBox(catalog=ActionCatalog({definition.id: definition for definition in definitions}),
        domains=DomainCatalog({}), settings=ExecutionSettings(max_workers=1), **kwargs)


class Gate:
    def __init__(self):
        self.entered, self.release = Event(), Event()

    def pause(self):
        self.entered.set()
        assert self.release.wait(WAIT), 'Execution gate was not released'


def gate_publication(monkeypatch, store, kind, gate, *, occurrence=1):
    append = store._backend.append
    seen = 0

    def append_gated(**record):
        nonlocal seen
        if record['kind'] == kind:
            seen += 1
            if seen == occurrence:
                gate.pause()
        return append(**record)

    monkeypatch.setattr(store._backend, 'append', append_gated)


def check_identities(snapshot):
    workload, expansion = snapshot.workload, snapshot.expansion
    outcomes = snapshot.as_dict()['workload']['outcomes']
    assert set(outcomes) == OUTCOME_NAMES
    assert all(type(count) is int and count >= 0 for count in outcomes.values())
    assert workload.registered_commands == workload.pending + workload.active + workload.settled
    assert workload.settled == sum(outcomes.values())
    assert workload.known_commands == (workload.registered_commands + workload.known_unregistered_commands
        + workload.closed_unregistered_commands)
    assert 0 <= expansion.unresolved_structures <= expansion.open_structures
    assert 0 <= (expansion.registered_map_members + expansion.closed_unregistered_map_members) <= expansion.known_map_members
    if expansion.unresolved_structures:
        assert workload.total_status == 'open'
    elif expansion.closed_unresolved_structures:
        assert workload.total_status == 'incomplete'
    else:
        assert workload.total_status == 'exact'
    if workload.total_status == 'exact':
        assert workload.total_commands == workload.known_commands
    else:
        assert workload.total_commands is None
    if snapshot.phase in {'finishing', 'finished'}:
        assert workload.pending == workload.active == workload.known_unregistered_commands == 0
        assert expansion.open_structures == 0
    if snapshot.phase == 'finished':
        assert snapshot.run_outcome is not None


def check_registry(box, handle, run=None):
    coordinator = box.session._coordinator
    with coordinator._condition:
        run = coordinator._runs[handle.run_id] if run is None else run
        snapshot = handle.workload_snapshot()
        stages = Counter(task.state for task in run.tasks.values() if task.descriptor.kind == 'command')
        workload = snapshot.workload
        assert workload.registered_commands == sum(stages.values())
        assert workload.pending == stages['pending']
        assert workload.active == sum(stages[stage] for stage in ACTIVE_STAGES)
        assert snapshot.as_dict()['workload']['outcomes'] == {name: stages[name] for name in OUTCOME_NAMES}
        check_identities(snapshot)
        return snapshot


def test_shared_generation_accounts_for_each_logical_command_in_the_same_run():
    WORK_ENTERED.clear()
    WORK_RELEASE.clear()
    work = CommandDefinition('command.fixture.workload_shared', inputs={'value': VALUE},
        outputs={'value': VALUE}, method=MethodRef(f'{__name__}:held_echo', work_dependencies=()),
        reuse=ReuseContract.deterministic_work())
    composite = operation('shared', (Call('first', work.id, {'value': 3}),
        Call('second', work.id, {'value': 3}), CollectCall('collect', (OutputRef('first'), OutputRef('second')))),
        {'items': OutputRef('collect', 'items')}, ports={'items': ITEMS})

    with box_for(work, composite) as box:
        handle = box.submit(composite.id)
        try:
            assert WORK_ENTERED.wait(WAIT)
            deadline = monotonic() + WAIT
            while 'waiting_shared' not in handle.snapshot()['tasks'].values():
                assert monotonic() < deadline, 'The second logical command did not join the common generation'
                sleep(.002)
            waiting = check_registry(box, handle)
            assert waiting.workload.registered_commands == waiting.workload.active == 2
            joined_progress = handle.progress(group_by='command', key=work.id)
            assert joined_progress.rows[0].counts == joined_progress.total
            assert joined_progress.total.workload == waiting.workload
            live = handle.work_accounting(group_by='scope')
            live_rows = {row.key: row for row in live.rows}
            producer, follower = live_rows['root/first'], live_rows['root/second']
            assert live.total.counts.logical_commands_registered == 2
            assert producer.counts.producer_handoffs == producer.phases.invocation.active == 1
            assert follower.counts.joined_consumers == 1
            assert follower.counts.joined_with_invocation == follower.counts.invocations_started == 0
            shared, = (detail.totals for detail in follower.details if detail.kind == 'shared_completion')
            assert shared.active == 1 and shared.samples == 0
        finally:
            WORK_RELEASE.set()
        with handle.result(WAIT) as result:
            assert result.outcome == 'succeeded', result.diagnostics
            assert result.output('items') == (3, 3)
            finished = check_registry(box, handle)
            assert finished.workload.settled == finished.workload.outcomes.succeeded == 2
            final_progress = handle.progress(group_by='command', key=work.id)
            assert final_progress.rows[0].counts == final_progress.total
            assert final_progress.total.succeeded_fraction == 1
            final = handle.work_accounting(group_by='scope')
            final_rows = {row.key: row for row in final.rows}
            producer, follower = final_rows['root/first'], final_rows['root/second']
            assert final.total.counts.invocations_started == final.total.counts.invocations_finished == 1
            assert final.total.counts.joined_with_invocation == final.total.counts.invocations_avoided == 1
            assert final.total.counts.avoided_fraction == 0.5
            assert producer.phases.invocation.samples == 1
            assert follower.phases.invocation.samples == 0
            assert follower.counts.joined_with_invocation == 1
            for row in (producer, follower):
                assert row.phases.acceptance.samples > 0
                assert row.phases.commitment.samples == 1
            shared, = (detail.totals for detail in follower.details if detail.kind == 'shared_completion')
            assert shared.samples == 1 and shared.active == 0
            acceptance_queue, = (detail.totals for detail in follower.details
                if detail.kind == 'acceptance_worker')
            assert acceptance_queue.samples == 1 and acceptance_queue.active == 0
            facts = box.session.journal.read(run_id=result.run_id)
            started, = (fact for fact in facts if fact.kind == 'work.started')
            joined, = (fact for fact in facts if fact.kind == 'work.joined')
            assert started.physical_work_id == joined.physical_work_id


def test_snapshot_is_immutable_serializable_and_does_not_read_run_details(monkeypatch):
    work = command()
    collect = operation('collect', (Call('first', work.id, {'value': 1}),
        Call('second', work.id, {'value': 2}), CollectCall('collect', (OutputRef('first'), OutputRef('second')))),
        {'items': OutputRef('collect', 'items')}, ports={'items': ITEMS})

    class UnavailableRegistry:
        def __getattribute__(self, name):
            pytest.fail(f'Compact snapshot accessed the registry or meter through {name}')

        def __iter__(self):
            pytest.fail('Compact snapshot iterated the task registry')

        def __len__(self):
            pytest.fail('Compact snapshot inspected the task registry size')

    def forbidden(*args, **kwargs):
        pytest.fail('Compact snapshot walked the execution details')

    with box_for(work, collect) as box:
        direct = box.submit(work.id, inputs={'value': 3})
        handle = box.submit(collect.id)
        assert direct.run_id != handle.run_id
        with direct.result(WAIT) as direct_result, handle.result(WAIT) as result:
            assert direct_result.output() == 3 and result.output('items') == (1, 2)
            assert check_registry(box, direct).workload.total_commands == 1
            expected = check_registry(box, handle)
            assert expected.workload.total_commands == expected.workload.outcomes.succeeded == 2
            coordinator = box.session._coordinator
            run = coordinator._runs[handle.run_id]
            with monkeypatch.context() as patch:
                patch.setattr(RunState, 'snapshot', forbidden)
                patch.setattr(TaskState, '_snapshot', forbidden)
                patch.setattr(run, '_tasks', UnavailableRegistry())
                patch.setattr(run, '_tasks_view', UnavailableRegistry())
                patch.setattr(run.runtime, 'meter', UnavailableRegistry())
                patch.setattr(box.session.store._backend, 'read', forbidden)
                assert handle.workload_snapshot() == box.session.workload_snapshot(handle.run_id) == expected

            payload = expected.as_dict()
            assert loads(dumps(payload)) == payload
            assert set(payload) == {'run_id', 'revision', 'phase', 'run_outcome', 'cancel_requested',
                                    'finalization_status', 'workload', 'expansion'}
            assert set(payload['workload']) == {'total_status', 'total_commands', 'known_commands',
                'registered_commands', 'known_unregistered_commands', 'closed_unregistered_commands',
                'pending', 'active', 'settled', 'outcomes'}
            assert set(payload['expansion']) == {'open_structures', 'unresolved_structures',
                'closed_unresolved_structures', 'known_map_members', 'registered_map_members',
                'closed_unregistered_map_members', 'registered_repeat_passes', 'registered_dispatch_branches'}
            payload['workload']['outcomes']['succeeded'] = 999
            payload['expansion']['registered_map_members'] = 999
            assert expected.workload.outcomes.succeeded == 2 and expected.expansion.registered_map_members == 0
            with pytest.raises(FrozenInstanceError):
                expected.workload.outcomes.succeeded = 999
        assert check_registry(box, handle, run) == expected
        with pytest.raises(KeyError):
            box.session.workload_snapshot(handle.run_id)


@pytest.mark.parametrize(('members', 'window_size', 'cancel_window'), [(120, 20, True), (3, 2, False)])
def test_map_declares_all_equal_members_before_registering_a_window(monkeypatch, members, window_size, cancel_window):
    first, window = Gate(), Gate()
    work = command()
    per_member = chain(work)
    batch = mapped(per_member, (7,) * members, window=window_size)
    seen = False

    def guard(context):
        nonlocal seen
        if context.phase == 'instance' and not seen:
            seen = True
            first.pause()
        return assess_constraints(context)

    with StateEvidenceStore.memory() as store, box_for(work, per_member, batch, store=store,
            admission_guard=guard) as box, ThreadPoolExecutor(1) as reader:
        gate_publication(monkeypatch, store, 'instance.admitted', window, occurrence=window_size)
        handle = box.submit(batch.id)
        sampled, stop = Event(), Event()

        def read_during_execution():
            previous = check_registry(box, handle)
            sampled.set()
            while not stop.wait(.005):
                current = check_registry(box, handle)
                assert current.revision >= previous.revision
                assert current.workload.known_commands >= previous.workload.known_commands
                if current.revision == previous.revision:
                    assert current == previous
                if current.phase == 'finished':
                    return
                previous = current

        try:
            assert first.entered.wait(WAIT)
            before = check_registry(box, handle)
            assert before.expansion.known_map_members == members
            assert before.expansion.registered_map_members == before.workload.registered_commands == 0
            assert before.workload.known_unregistered_commands == before.workload.total_commands == 2 * members
            assert before.expansion.open_structures == 1 and before.expansion.unresolved_structures == 0
            probe = reader.submit(read_during_execution)
            assert sampled.wait(WAIT)
            first.release.set()
            assert window.entered.wait(WAIT)
            filled = check_registry(box, handle)
            assert filled.expansion.known_map_members == members
            assert filled.expansion.registered_map_members == window_size
            assert filled.workload.registered_commands == filled.workload.pending == 2 * window_size
            assert filled.workload.known_unregistered_commands == 2 * (members - window_size)
            assert filled.workload.total_commands == 2 * members
            if cancel_window:
                assert handle.cancel()
            window.release.set()
            with handle.result(WAIT) as result:
                terminal = check_registry(box, handle)
                assert terminal.finalization_status == 'finished' and terminal.run_outcome == result.outcome
                assert terminal.workload.total_commands == 2 * members
                assert terminal.workload.known_unregistered_commands == 0
                if cancel_window:
                    assert result.outcome == 'cancelled'
                    assert terminal.workload.outcomes.cancelled == terminal.workload.settled == 2 * window_size
                    assert terminal.workload.closed_unregistered_commands == 2 * (members - window_size)
                    assert terminal.expansion.closed_unregistered_map_members == members - window_size
                else:
                    assert result.outcome == 'succeeded', result.diagnostics
                    assert terminal.workload.outcomes.succeeded == terminal.workload.settled == 2 * members
                    assert terminal.expansion.registered_map_members == members
                    assert result.output('items') == (7,) * members
                    assert tuple(member.ordinal for member in result.output('outcomes')) == tuple(range(members))
                probe.result(WAIT)
            assert before.workload.registered_commands == 0 and filled.workload.registered_commands == 2 * window_size
        finally:
            stop.set()
            first.release.set()
            window.release.set()


def test_nested_dispatch_opens_in_the_same_revision_as_the_final_map_slice(monkeypatch):
    map_registered, branch_known = Gate(), Gate()
    work = command()
    unselected = chain(work)
    per_member = operation('dispatch', (Call('selector', work.id, {'value': InputRef('value')}),
        DispatchCall('choose', OutputRef('selector'), {'file': work.id, 'http': unselected.id},
            input_name='value', output_port='value', selector_kind='acquisition_kind')),
        {'value': OutputRef('choose')}, inputs={'value': VALUE})
    batch = mapped(per_member, ('fixture.dat',))

    def guard(context):
        if context.phase == 'instance' and context.task_id.endswith('/choose'):
            branch_known.pause()
        return assess_constraints(context)

    with StateEvidenceStore.memory() as store, box_for(work, unselected, per_member, batch, store=store,
            admission_guard=guard) as box:
        gate_publication(monkeypatch, store, 'instance.admitted', map_registered)
        handle = box.submit(batch.id)
        try:
            assert map_registered.entered.wait(WAIT)
            registered = check_registry(box, handle)
            assert registered.expansion.known_map_members == registered.expansion.registered_map_members == 1
            assert registered.expansion.open_structures == registered.expansion.unresolved_structures == 1
            assert registered.workload.registered_commands == registered.workload.known_commands == 1
            assert registered.workload.total_status == 'open'
            map_registered.release.set()
            assert branch_known.entered.wait(WAIT)
            selected = check_registry(box, handle)
            assert selected.workload.total_commands == 2 and selected.workload.known_unregistered_commands == 1
            assert selected.expansion.registered_dispatch_branches == 0
            assert selected.expansion.open_structures == 1 and selected.expansion.unresolved_structures == 0
        finally:
            map_registered.release.set()
            branch_known.release.set()
        with handle.result(WAIT) as result:
            assert result.outcome == 'succeeded', result.diagnostics
            assert result.output('items') == ('fixture.dat',)
            terminal = check_registry(box, handle)
            assert terminal.expansion.registered_dispatch_branches == 1
            assert terminal.workload.total_commands == terminal.workload.registered_commands == 2


@pytest.mark.parametrize(('max_passes', 'minimum', 'interruption', 'outcome', 'total_status'), [
    (4, 2, None, 'succeeded', 'exact'),
    (2, 3, None, 'failed', 'exact'),
    (2, 3, 'deny', 'failed', 'exact'),
    (4, 3, 'cancel', 'cancelled', 'incomplete'),
])
def test_repeat_only_counts_the_established_passes(monkeypatch, max_passes, minimum, interruption, outcome, total_status):
    evaluated, next_pass = Gate(), Gate()
    work = command('increment')
    body = GraphBody((Call('next', work.id, {'value': InputRef('state')}),), {'state': OutputRef('next')})
    loop = RepeatUntil('loop', body, 0, stop=SemanticPredicate('', 'minimum', minimum), max_passes=max_passes)
    plan = operation('repeat', (loop,), {'value': OutputRef('loop', 'state')})
    admissions = 0

    def guard(context):
        nonlocal admissions
        if context.phase == 'instance':
            admissions += 1
            if admissions == 2:
                next_pass.pause()
                if interruption == 'deny':
                    return AdmissionDecision.reject(context, 'admission.instance_rejected')
        return assess_constraints(context)

    with StateEvidenceStore.memory() as store, box_for(work, plan, store=store, admission_guard=guard) as box:
        gate_publication(monkeypatch, store, 'iteration.assessed', evaluated)
        handle = box.submit(plan.id)
        try:
            assert evaluated.entered.wait(WAIT)
            after_first = check_registry(box, handle)
            assert after_first.expansion.registered_repeat_passes == 1
            assert after_first.workload.registered_commands == after_first.workload.known_commands == 1
            assert after_first.workload.total_status == 'open'
            evaluated.release.set()
            assert next_pass.entered.wait(WAIT)
            declared = check_registry(box, handle)
            assert declared.expansion.registered_repeat_passes == 1
            assert declared.workload.known_commands == 2 and declared.workload.known_unregistered_commands == 1
            assert declared.workload.total_status == ('exact' if max_passes == 2 else 'open')
            if interruption == 'cancel':
                assert handle.cancel()
        finally:
            evaluated.release.set()
            next_pass.release.set()
        with handle.result(WAIT) as result:
            assert result.outcome == outcome, result.diagnostics
            terminal = check_registry(box, handle)
            registered = 1 if interruption else 2
            assert terminal.expansion.registered_repeat_passes == terminal.workload.registered_commands == registered
            assert terminal.workload.closed_unregistered_commands == 2 - registered
            assert terminal.workload.known_commands == 2 and terminal.workload.total_status == total_status


def test_empty_map_and_conditionally_skipped_map_have_exact_zero_descendants():
    work = command()
    empty = mapped(work, ())
    skip = operation('skip', (MapCall('skipped', work.id, (1, 2), item_input='value',
            output_port='value', required=False, condition=Condition(False)),
        Call('fallback', work.id, {'value': 3})), {'value': OutputRef('fallback')}, obligations=('skipped',))
    with box_for(work, empty, skip) as box:
        for definition, commands in ((empty, 0), (skip, 1)):
            handle = box.submit(definition.id)
            with handle.result(WAIT) as result:
                snapshot = check_registry(box, handle)
                assert snapshot.workload.total_commands == snapshot.workload.registered_commands == commands
                assert snapshot.expansion.known_map_members == snapshot.expansion.registered_map_members == 0
                if definition is skip:
                    assert 'skipped' in handle.snapshot()['tasks'].values()
                else:
                    assert result.outcome == 'succeeded' and result.output('items') == ()


def test_map_blocked_by_an_unavailable_collection_finishes_with_incomplete_volume(monkeypatch):
    source_start = Gate()
    work, source = command(), command('unavailable')
    batch = mapped(work, OutputRef('source'), preceding=(Call('source', source.id, {'value': 0}),))
    with StateEvidenceStore.memory() as store, box_for(work, source, batch, store=store) as box:
        gate_publication(monkeypatch, store, 'work.started', source_start)
        handle = box.submit(batch.id)
        try:
            assert source_start.entered.wait(WAIT)
            before = check_registry(box, handle)
            assert before.workload.total_status == 'open' and before.expansion.unresolved_structures == 1
            assert before.workload.registered_commands == before.workload.pending == 1
            assert before.expansion.known_map_members == 0
        finally:
            source_start.release.set()
        with handle.result(WAIT) as result:
            assert result.outcome == 'failed', result.diagnostics
            terminal = check_registry(box, handle)
            assert terminal.workload.total_status == 'incomplete' and terminal.workload.known_commands == 1
            assert terminal.expansion.closed_unresolved_structures == 1
            assert terminal.workload.outcomes.failed == 1 and terminal.expansion.known_map_members == 0


def test_map_preserves_established_volume_when_pinning_fails_before_registration(monkeypatch):
    def fail_pin(self, run, task, value):
        assert task.descriptor.kind == 'map' and value == (1, 2)
        raise ValueError('The fixture cannot pin the discovered members')

    monkeypatch.setattr(GraphEngine, '_pin_value', fail_pin)
    work = command()
    batch = mapped(work, (1, 2))
    with box_for(work, batch) as box:
        handle = box.submit(batch.id)
        with handle.result(WAIT) as result:
            assert result.outcome == 'failed', result.diagnostics
            progress = handle.progress(group_by='command', key=work.id)
            assert progress.total == progress.rows[0].counts
            totals = progress.total.workload
            assert totals.total_commands == totals.closed_unregistered_commands == 2
            assert totals.registered_commands == progress.total.remaining_known_commands == 0


def test_unregistered_nested_work_stays_unresolved_after_its_known_parent_member_closes():
    empty = PreparedPlan('fixture.empty', (), (), {}, 'empty', 'build')
    nested = PreparedPlan('fixture.nested', (MapTask('inner', empty, (1,)),), (), {}, 'nested', 'build')
    plan = PreparedPlan('fixture.maps', (MapTask('outer', nested, (1,)), MapTask('other', empty, ())),
        (), {}, 'maps', 'build')
    run = RunState('run-workload', plan)
    run.register_initial()
    run.start_run()
    run.declare_map_membership('outer', count=1, template_shape=TemplateShape({}, True))
    run.finish_task('outer', 'failed', reason='operation_failure')

    mixed = run.workload_snapshot()
    check_identities(mixed)
    assert mixed.workload.total_status == 'open'
    assert mixed.expansion.open_structures == mixed.expansion.unresolved_structures == 1
    assert mixed.expansion.closed_unresolved_structures == mixed.expansion.closed_unregistered_map_members == 1

    run.declare_map_membership('other', count=0, template_shape=TemplateShape({}, False))
    closed = run.workload_snapshot()
    check_identities(closed)
    assert closed.workload.total_status == 'incomplete'
    assert closed.expansion.open_structures == closed.expansion.unresolved_structures == 0
    assert closed.expansion.closed_unresolved_structures == 1
