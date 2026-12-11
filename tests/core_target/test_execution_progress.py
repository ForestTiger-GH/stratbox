"""Classified logical work through graph expansion and bounded progress reads."""

from concurrent.futures import ThreadPoolExecutor
from dataclasses import asdict, replace
from threading import Event

import pytest

from stratbox.actions.model import (
    Call, Condition, DispatchCall, GraphBody, InputRef, OutputRef, RepeatUntil, SemanticPredicate,
)
from stratbox.actions.plan.models import CommandTask, MapTask, PreparedPlan, PreparedScope, RepeatTask, ValueRef
from stratbox.actions.plan.validation import validate_plan
from stratbox.core.execution.admission.binding import assess_constraints
from stratbox.core.execution.coordinator import engine as coordinator_engine
from stratbox.core.execution.progress import project_progress
from stratbox.core.execution.state.run import RunState
from stratbox.core.execution.state.task import TaskState
from stratbox.core.execution.state.transitions import StateProtocolError
from stratbox.core.execution.state.workload import ExpansionStep, TemplateShape, _Counter
from stratbox.core.storage.evidence.store import StateEvidenceStore
from stratbox.shared.errors import StratboxValueError

from test_execution_state import registered_run
from test_execution_workload import (
    VALUE, WAIT, Gate, box_for, command, gate_publication, mapped, operation,
)


CLASSIFICATIONS = ('stage', 'family', 'command')
WORKLOAD_COUNTS = (
    'registered_commands', 'known_unregistered_commands', 'closed_unregistered_commands',
    'known_commands', 'pending', 'active', 'settled',
)


def _rows(snapshot):
    return {row.key: row.counts for row in snapshot.rows}


def _check_counts(counts):
    work = counts.workload
    outcomes = asdict(work.outcomes)
    assert all(getattr(work, name) >= 0 for name in WORKLOAD_COUNTS)
    assert all(count >= 0 for count in outcomes.values())
    assert work.pending + work.active + work.settled == work.registered_commands
    assert work.settled == sum(outcomes.values())
    assert work.known_commands == (work.registered_commands + work.known_unregistered_commands
                                   + work.closed_unregistered_commands)
    assert counts.remaining_known_commands == work.pending + work.active + work.known_unregistered_commands
    if work.total_status == 'exact':
        assert work.total_commands == work.known_commands
    else:
        assert work.total_commands is None
    if work.total_commands:
        assert counts.settled_fraction == work.settled / work.total_commands
        assert counts.succeeded_fraction == work.outcomes.succeeded / work.total_commands
    else:
        assert counts.settled_fraction is counts.succeeded_fraction is None


def _check_partition(read):
    for dimension in CLASSIFICATIONS:
        snapshot = read(group_by=dimension)
        total = snapshot.total.workload
        assert snapshot.group_count == len(snapshot.rows) and snapshot.next_offset is None
        assert len(_rows(snapshot)) == len(snapshot.rows)
        _check_counts(snapshot.total)
        for row in snapshot.rows:
            _check_counts(row.counts)
            assert row.counts.workload.total_status == total.total_status
        for name in WORKLOAD_COUNTS:
            assert sum(getattr(row.counts.workload, name) for row in snapshot.rows) == getattr(total, name)
        for name, count in asdict(total.outcomes).items():
            assert sum(getattr(row.counts.workload.outcomes, name) for row in snapshot.rows) == count


def _progress(run, *, group_by='stage', key=None, offset=0, limit=100):
    return project_progress(run.capture_progress(group_by, key, offset, limit))


def _bound_task(task_id, command_id, stage, scope_id):
    bound = registered_run().tasks['step'].spec.command
    return CommandTask(task_id, replace(bound, id=command_id, action_stage=stage), {}, scope_id=scope_id)


def _classifiable_commands():
    read = replace(command(), id='command.source.state.read', action_stage='decode')
    extract = replace(command(), id='command.table.interpret', action_stage='extract')
    return read, extract


def test_static_progress_classifies_users_commands_and_preserves_a_null_key():
    read, extract = _classifiable_commands()
    unclassified = replace(command(), id='command.foo')
    steps = (Call('first', read.id, {'value': 1}),
             Call('second', extract.id, {'value': OutputRef('first')}),
             Call('third', unclassified.id, {'value': OutputRef('second')}),
             Call('fourth', read.id, {'value': OutputRef('third')}))
    composite = operation('static_progress', steps, {'value': OutputRef('fourth')})

    with box_for(read, extract, unclassified, composite) as box:
        handle = box.submit(composite.id)
        with handle.result(WAIT) as result:
            assert result.outcome == 'succeeded', result.diagnostics
            summary = handle.progress(group_by=None)
            assert summary.unit == 'logical_commands'
            assert summary.group_by is None and summary.rows == () and summary.group_count == 0
            assert summary.total.workload.outcomes.succeeded == 4
            stage = handle.progress()
            assert tuple(_rows(stage)) == ('decode', 'extract', None)
            assert _rows(stage)['decode'].workload.total_commands == 2
            family = _rows(handle.progress(group_by='family'))
            assert {key: counts.workload.total_commands for key, counts in family.items()} == {
                'source.state': 2, 'table': 1, None: 1,
            }
            commands = handle.progress(group_by='command', key=read.id)
            assert tuple(_rows(commands)) == (read.id,)
            assert commands.group_count == 1 and commands.next_offset is None
            assert commands == box.session.progress(handle.run_id, group_by='command', key=read.id)
            assert _rows(commands)[read.id].succeeded_fraction == 1
            _check_partition(handle.progress)


@pytest.mark.parametrize('bad_query', [
    {'group_by': 'output'}, {'key': 1}, {'group_by': None, 'key': 'decode'},
    {'group_by': None, 'offset': 1}, {'key': 'decode', 'offset': 1},
    {'offset': True}, {'offset': -1}, {'offset': 1.0},
    {'limit': False}, {'limit': 0}, {'limit': 201}, {'limit': 2.0},
])
def test_progress_validates_query_before_acquiring_execution_condition(monkeypatch, bad_query):
    work = command()

    class ForbiddenCondition:
        def __enter__(self):
            pytest.fail('A malformed progress query acquired the execution condition')

    with box_for(work) as box:
        handle = box.submit(work.id, inputs={'value': 5})
        with handle.result(WAIT) as result:
            assert result.outcome == 'succeeded', result.diagnostics
            with monkeypatch.context() as patch:
                patch.setattr(box.session._coordinator, '_condition', ForbiddenCondition())
                for read in (handle.progress, lambda **query: box.session.progress(handle.run_id, **query)):
                    with pytest.raises(ValueError) as error:
                        read(**bad_query)
                    if {'offset', 'limit'} & bad_query.keys():
                        assert isinstance(error.value, StratboxValueError)
                        assert error.value.code == 'sdk.page_invalid'


def test_known_map_members_transfer_to_pending_and_then_close_after_cancellation(monkeypatch):
    before_registration, during_publication = Gate(), Gate()
    read, extract = _classifiable_commands()
    member = operation('progress_member', (
        Call('decode', read.id, {'value': InputRef('value')}),
        Call('extract', extract.id, {'value': OutputRef('decode')}),
    ), {'value': OutputRef('extract')}, inputs={'value': VALUE})
    batch = mapped(member, (7,) * 120, window=20)
    seen_instance = False

    def guard(context):
        nonlocal seen_instance
        if context.phase == 'instance' and not seen_instance:
            seen_instance = True
            before_registration.pause()
        return assess_constraints(context)

    with StateEvidenceStore.memory() as store, box_for(read, extract, member, batch, store=store,
            admission_guard=guard) as box, ThreadPoolExecutor(1) as reader:
        gate_publication(monkeypatch, store, 'instance.admitted', during_publication, occurrence=20)
        handle = box.submit(batch.id)
        sampled, stop = Event(), Event()

        def observe():
            last = None
            snapshots = {}
            while not stop.is_set():
                for current in (handle.progress(), box.session.progress(handle.run_id)):
                    if last is not None:
                        assert current.revision >= last.revision
                        assert current.total.workload.known_commands >= last.total.workload.known_commands
                    assert snapshots.setdefault(current.revision, current) == current
                    _check_counts(current.total)
                    last = current
                sampled.set()
                if current.finalization_status == 'finished':
                    break
                stop.wait(.005)

        try:
            assert before_registration.entered.wait(WAIT)
            before = handle.progress()
            assert before.total.workload.registered_commands == 0
            assert before.total.workload.total_commands == before.total.workload.known_unregistered_commands == 240
            assert before.total.settled_fraction == 0
            assert {key: counts.workload.known_unregistered_commands for key, counts in _rows(before).items()} == {
                'decode': 120, 'extract': 120,
            }
            _check_partition(handle.progress)
            probe = reader.submit(observe)
            assert sampled.wait(WAIT)
            before_registration.release.set()
            assert during_publication.entered.wait(WAIT)
            published = handle.progress()
            assert published.total.workload.registered_commands == published.total.workload.pending == 40
            assert published.total.workload.total_commands == 240
            assert published.total.workload.known_unregistered_commands == 200
            assert all(row.counts.workload.pending == 20 for row in published.rows)
            assert all(row.counts.workload.known_unregistered_commands == 100 for row in published.rows)
            _check_partition(handle.progress)
            assert handle.cancel()
            during_publication.release.set()
            with handle.result(WAIT) as result:
                assert result.outcome == 'cancelled', result.diagnostics
                terminal = handle.progress()
                assert terminal.finalization_status == 'finished' and terminal.run_outcome == 'cancelled'
                assert terminal.cancel_requested
                assert terminal.total.workload.outcomes.cancelled == terminal.total.workload.settled == 40
                assert terminal.total.workload.closed_unregistered_commands == 200
                assert terminal.total.remaining_known_commands == 0
                assert terminal.total.settled_fraction == pytest.approx(1 / 6)
                assert terminal.total.succeeded_fraction == 0
                probe.result(WAIT)
                _check_partition(handle.progress)
                for row in terminal.rows:
                    assert row.counts.workload.total_commands == 120
                    assert row.counts.workload.outcomes.cancelled == 20
                    assert row.counts.workload.closed_unregistered_commands == 100
        finally:
            stop.set()
            before_registration.release.set()
            during_publication.release.set()


@pytest.mark.parametrize('mismatch', ['id', 'stage', 'multiplicity', 'dynamic'])
def test_rejected_shape_changes_leave_registration_and_progress_atomic(mismatch):
    first = _bound_task('left', 'command.source.state.read', 'decode', 'items')
    second = _bound_task('right', 'command.table.interpret', 'extract', 'items')
    run = registered_run('map', template_tasks=(first, second))
    run.start_run()
    shape = TemplateShape({('decode', first.command.id): 1, ('extract', second.command.id): 1}, False)
    run.declare_map_membership('step', count=1, template_shape=shape)
    before = run.snapshot()
    known = tuple(_progress(run, group_by=dimension) for dimension in (*CLASSIFICATIONS, 'scope'))
    run.declare_map_membership('step', count=1, template_shape=shape)
    if mismatch == 'id':
        invalid = (replace(first, command=replace(first.command, id='command.source.state.scan')), second)
    elif mismatch == 'stage':
        invalid = (replace(first, command=replace(first.command, action_stage='inspect')), second)
    elif mismatch == 'multiplicity':
        invalid = (first, replace(second, command=first.command))
    else:
        invalid = (first, second, MapTask('nested', run.tasks['step'].spec.template, ()))

    step = ExpansionStep('map', 0)
    with pytest.raises(StateProtocolError):
        run.register_expansion('step', step, invalid, (), binding=None, expansion={'ordinal': 0})
    assert run.snapshot() == before and run.tasks['step'].runtime.expansion is None
    assert tuple(_progress(run, group_by=dimension) for dimension in (*CLASSIFICATIONS, 'scope')) == known

    # The same ordinal remains usable and the histogram accepts a different task order.
    run.register_expansion('step', step, (second, first), (), binding=None, expansion={'ordinal': 0})
    registered = _progress(run)
    assert registered.revision == before.revision + 1 and registered.total.workload.registered_commands == 2
    assert tuple(_rows(registered)) == tuple(_rows(known[0]))
    with pytest.raises(StateProtocolError):
        run.register_expansion('step', step, (second, first), (), binding=None, expansion={})
    assert _progress(run) == registered
    assert run.tasks['step'].runtime.expansion == {'ordinal': 0}


def test_scopes_include_real_and_inherited_ancestors_with_local_volume_status():
    read = _bound_task('outside-the-scope-namespace', 'command.source.state.read', 'decode', 'refresh/read')
    outside = replace(read, task_id='outside', scope_id='refresh/reader')
    empty_scope = replace(read, task_id='unscoped', scope_id='')
    template = PreparedPlan('fixture.member', (read, replace(read, task_id='inheriting')), (),
        {'dataset': ValueRef('inheriting'), 'state': ValueRef('inheriting')}, 'template', 'build')
    owner = MapTask('members', template, (0,), scope_id='global')
    repeat = RepeatTask('unresolved', template, 0, scope_id='unrelated/loop')
    unused = PreparedScope('unused', 'operation.fixture.unused', 'operation', None, {}, {})
    plan = PreparedPlan('fixture.progress', (owner, repeat, outside, empty_scope), (unused,), {}, 'root', 'build')
    run = RunState('scopes', validate_plan(plan))
    run.register_initial()
    run.start_run()
    initial = _progress(run, group_by='scope')
    assert {'global', 'unrelated/loop', 'refresh/reader', '', 'unused'} == _rows(initial).keys()
    assert _progress(run, group_by='scope', key='').rows[0].counts.workload.known_commands == 1
    assert _rows(initial)['unused'].workload.total_commands == 0
    assert _rows(initial)['refresh/reader'].workload.total_commands == 1
    assert _progress(run, group_by='scope', key='refresh').rows[0].counts.workload.total_commands == 1

    shape = TemplateShape({('decode', read.command.id): 2}, False)
    run.declare_map_membership('members', count=1, template_shape=shape)
    known = _progress(run, group_by='scope', key='global')
    assert known.total.workload.total_commands is None
    assert known.rows[0].counts.workload.known_unregistered_commands == 2
    assert known.rows[0].counts.workload.total_commands == 2

    children = (replace(read, task_id='members/item0/outside', scope_id='global/member'),
                replace(read, task_id='members/item0/inheriting', scope_id='members/item0/template'))
    run.register_expansion('members', ExpansionStep('map', 0), children, (), binding=None, expansion={})
    scopes = _progress(run, group_by='scope')
    rows = _rows(scopes)
    assert tuple(rows)[:initial.group_count] == tuple(_rows(initial))
    assert rows['global'].workload.known_commands == rows['global'].workload.pending == 2
    assert rows['global/member'].workload.pending == rows['members/item0/template'].workload.pending == 1
    assert _progress(run, group_by='scope', key='members').rows[0].counts.workload.pending == 1
    assert rows['unrelated/loop'].workload.total_commands is None
    assert rows['refresh/reader'].workload.total_commands == 1
    with pytest.raises(KeyError):
        _progress(run, group_by='scope', key='refresh/read')

    run.finish_task('unresolved', 'failed', reason='operation_failure')
    assert _progress(run).total.workload.total_status == 'incomplete'
    assert _progress(run, group_by='scope', key='unrelated').rows[0].counts.workload.total_status == 'incomplete'
    assert _progress(run, group_by='scope', key='global').rows[0].counts.workload.total_status == 'exact'
    _check_partition(lambda **query: _progress(run, **query))


def test_last_map_slice_atomically_opens_nested_dispatch_and_keeps_only_the_selected_branch(monkeypatch):
    published, branch_known = Gate(), Gate()
    read, extract = _classifiable_commands()
    rejected = replace(command(), id='command.network.acquire', action_stage='acquire')
    member = operation('progress_dispatch', (
        Call('selector', read.id, {'value': InputRef('value')}),
        DispatchCall('choose', OutputRef('selector'), {'file': extract.id, 'http': rejected.id},
                     input_name='value', output_port='value', selector_kind='acquisition_kind'),
    ), {'value': OutputRef('choose')}, inputs={'value': VALUE})
    batch = mapped(member, ('fixture.dat',))

    def guard(context):
        if context.phase == 'instance' and context.task_id.endswith('/choose'):
            branch_known.pause()
        return assess_constraints(context)

    with StateEvidenceStore.memory() as store, box_for(read, extract, rejected, member, batch, store=store,
            admission_guard=guard) as box:
        gate_publication(monkeypatch, store, 'instance.admitted', published)
        handle = box.submit(batch.id)
        try:
            assert published.entered.wait(WAIT)
            registered = handle.progress(group_by='command')
            assert registered.total.workload.total_status == 'open'
            assert registered.total.workload.registered_commands == 1
            assert tuple(_rows(registered)) == (read.id,)
            assert _rows(registered)[read.id].settled_fraction is None
            published.release.set()
            assert branch_known.entered.wait(WAIT)
            known = handle.progress(group_by='command')
            assert known.total.workload.total_commands == 2
            assert known.total.workload.known_unregistered_commands == 1
            assert tuple(_rows(known)) == (read.id, extract.id)
            assert _rows(known)[extract.id].workload.known_unregistered_commands == 1
        finally:
            published.release.set()
            branch_known.release.set()
        with handle.result(WAIT) as result:
            assert result.outcome == 'succeeded' and result.output('items') == ('fixture.dat',)
            terminal = handle.progress(group_by='command')
            assert terminal.total.succeeded_fraction == 1
            assert tuple(_rows(terminal)) == (read.id, extract.id)
            assert all(row.counts.succeeded_fraction == 1 for row in terminal.rows)


@pytest.mark.parametrize('close_mode', ['empty', 'skipped', 'unknown', 'denied'])
def test_map_totals_distinguish_zero_work_undiscovered_work_and_established_work(close_mode):
    child = _bound_task('child', 'command.table.interpret', 'extract', 'members')
    template = PreparedPlan('fixture.member', (child,), (), {}, 'template', 'build')
    task = MapTask('members', template, () if close_mode == 'empty' else (0,), scope_id='members',
                   condition=Condition(False) if close_mode == 'skipped' else None)
    run = RunState('map-totals', PreparedPlan('fixture.map', (task,), (), {}, 'map', 'build'))
    run.register_initial()
    run.start_run()
    initial = _progress(run, group_by='scope', key='members')
    assert initial.total.workload.total_status == initial.rows[0].counts.workload.total_status == 'open'

    if close_mode in {'empty', 'denied'}:
        shape = TemplateShape({('extract', child.command.id): 1}, False)
        run.declare_map_membership('members', count=int(close_mode == 'denied'), template_shape=shape)
    if close_mode == 'empty':
        run.finish_task('members', 'succeeded', reason='graph')
    elif close_mode == 'skipped':
        run.finish_task('members', 'skipped', reason='readiness')
    else:
        run.finish_task('members', 'failed', reason='operation_failure')

    closed = _progress(run, group_by='scope', key='members')
    counts = closed.total
    assert closed.rows[0].counts == counts
    assert counts.workload.total_status == ('incomplete' if close_mode == 'unknown' else 'exact')
    assert counts.workload.closed_unregistered_commands == int(close_mode == 'denied')
    assert counts.workload.registered_commands == counts.remaining_known_commands == 0
    assert counts.settled_fraction == (0 if close_mode == 'denied' else None)
    _check_partition(lambda **query: _progress(run, **query))


@pytest.mark.parametrize(('max_passes', 'minimum', 'expected_outcome'), [(5, 2, 'succeeded'), (2, 3, 'failed')])
def test_repeat_groups_only_passes_that_have_been_declared(monkeypatch, max_passes, minimum, expected_outcome):
    between_passes, second_declared = Gate(), Gate()
    work = replace(command('increment'), id='command.state.advance', action_stage='calculate')
    body = GraphBody((Call('next', work.id, {'value': InputRef('state')}),), {'state': OutputRef('next')})
    loop = RepeatUntil('loop', body, 0, stop=SemanticPredicate('', 'minimum', minimum), max_passes=max_passes)
    plan = operation('progress_repeat', (loop,), {'value': OutputRef('loop', 'state')})
    admissions = 0

    def guard(context):
        nonlocal admissions
        if context.phase == 'instance':
            admissions += 1
            if admissions == 2:
                second_declared.pause()
        return assess_constraints(context)

    with StateEvidenceStore.memory() as store, box_for(work, plan, store=store, admission_guard=guard) as box:
        gate_publication(monkeypatch, store, 'iteration.assessed', between_passes)
        handle = box.submit(plan.id)
        try:
            assert between_passes.entered.wait(WAIT)
            first = handle.progress(group_by='command', key=work.id).rows[0].counts
            assert first.workload.total_status == 'open'
            assert first.workload.known_commands == first.workload.settled == 1
            assert first.settled_fraction is None
            between_passes.release.set()
            assert second_declared.entered.wait(WAIT)
            second = handle.progress(group_by='command', key=work.id).rows[0].counts
            assert second.workload.known_commands == 2 and second.workload.known_unregistered_commands == 1
            assert second.settled_fraction == (0.5 if max_passes == 2 else None)
        finally:
            between_passes.release.set()
            second_declared.release.set()
        with handle.result(WAIT) as result:
            assert result.outcome == expected_outcome, result.diagnostics
            finished = handle.progress(group_by='command', key=work.id)
            assert finished.rows[0].counts == finished.total
            assert finished.total.workload.total_commands == 2
            assert finished.total.succeeded_fraction == 1
            assert finished.run_outcome == expected_outcome


def test_public_progress_captures_only_the_compact_index_and_projects_outside_the_lock(monkeypatch):
    work = command()

    def forbidden(*args, **kwargs):
        pytest.fail('A progress read accessed execution details or storage')

    class ForbiddenRegistry:
        __getattribute__ = __getitem__ = __iter__ = __len__ = __bool__ = forbidden

    with box_for(work) as box:
        handle = box.submit(work.id, inputs={'value': 11})
        with handle.result(WAIT) as result:
            assert result.outcome == 'succeeded', result.diagnostics
            coordinator = box.session._coordinator
            run = coordinator._runs[handle.run_id]
            expected = handle.progress(group_by='scope')
            capture = RunState.capture_progress
            projections = []

            def capture_locked(self, *args):
                assert coordinator._condition._is_owned()
                return capture(self, *args)

            def project_unlocked(captured):
                assert not coordinator._condition._is_owned()
                projections.append(captured.run.revision)
                return project_progress(captured)

            with monkeypatch.context() as patch:
                patch.setattr(RunState, 'capture_progress', capture_locked)
                patch.setattr(coordinator_engine, 'project_progress', project_unlocked)
                patch.setattr(RunState, 'snapshot', forbidden)
                patch.setattr(TaskState, '_snapshot', forbidden)
                for name in ('_tasks', '_tasks_view', '_scopes', '_scopes_view', '_extra_scopes'):
                    patch.setattr(run, name, ForbiddenRegistry())
                patch.setattr(run.runtime, 'meter', ForbiddenRegistry())
                patch.setattr(box.session.store._backend, 'read', forbidden)
                assert handle.progress(group_by='scope') == expected
                assert box.session.progress(handle.run_id, group_by='scope') == expected
            assert projections == [expected.revision, expected.revision]


@pytest.mark.parametrize('size', [100, 1_000, 10_000])
def test_late_scope_pages_copy_only_requested_counters_and_keys(monkeypatch, size):
    source = _bound_task('job-0', 'command.source.state.read', 'decode', 'scope-0')
    tasks = tuple(replace(source, task_id=f'job-{i}', scope_id=f'scope-{i}') for i in range(size))
    run = RunState('large', PreparedPlan('fixture.large', tasks, (), {}, 'large', 'build'))
    run.register_initial()
    index = run._workload._groups['scope']
    original_snapshot = _Counter.snapshot
    counter_reads = []
    key_reads = []

    def capture(counter, status=None):
        counter_reads.append(counter)
        return original_snapshot(counter, status)

    class SliceOnly(list):
        def __iter__(self):
            pytest.fail('Reading a page traversed the scope keys')

        def __getitem__(self, selection):
            assert isinstance(selection, slice)
            key_reads.append(selection)
            return super().__getitem__(selection)

    monkeypatch.setattr(index, 'keys', SliceOnly(index.keys))
    monkeypatch.setattr(_Counter, 'snapshot', capture)
    offset = size - 4
    page = _progress(run, group_by='scope', offset=offset, limit=3)
    assert key_reads == [slice(offset, offset + 3)]
    assert len(counter_reads) == 4
    assert tuple(_rows(page)) == tuple(f'scope-{i}' for i in range(offset, offset + 3))
    assert (page.offset, page.group_count, page.next_offset) == (offset, size, offset + 3)
    assert all(row.counts.workload.pending == 1 for row in page.rows)

    counter_reads.clear()
    key_reads.clear()
    selected = _progress(run, group_by='scope', key=f'scope-{size - 1}')
    assert len(counter_reads) == 2 and not key_reads
    assert selected.group_count == 1 and selected.next_offset is None
    assert selected.rows[0].key == f'scope-{size - 1}'
    with pytest.raises(KeyError):
        _progress(run, group_by='scope', key='absent')

    counter_reads.clear()
    empty = _progress(run, group_by='scope', offset=size + 1, limit=3)
    summary = _progress(run, group_by=None)
    assert len(counter_reads) == 2
    assert empty.rows == summary.rows == () and empty.next_offset is summary.next_offset is None
    assert empty.group_count == size and summary.group_count == 0
    assert empty.total == summary.total == page.total
