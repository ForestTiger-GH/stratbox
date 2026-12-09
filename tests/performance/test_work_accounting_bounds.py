"""Bound the numeric accounting query by returned rows and active intervals."""

from types import SimpleNamespace

import pytest

from stratbox.core.execution.state.task import TaskDescriptor, TaskState
from stratbox.core.execution.state.work_accounting import _WorkAccountingIndex
from stratbox.core.execution.state.workload import _WorkloadIndex


class _DirectLookups(dict):
    def __init__(self, data):
        super().__init__(data)
        self.lookups = []

    def __getitem__(self, key):
        self.lookups.append(key)
        return super().__getitem__(key)

    def get(self, key, default=None):
        self.lookups.append(key)
        return super().get(key, default)

    def _no_scan(self):
        pytest.fail('A work accounting query scanned an index')

    __iter__ = keys = items = values = _no_scan


class _KeyPages(list):
    def __init__(self, keys):
        super().__init__(keys)
        self.pages = []

    def __getitem__(self, selection):
        assert isinstance(selection, slice)
        self.pages.append(selection)
        return super().__getitem__(selection)

    def __iter__(self):
        pytest.fail('A work accounting query scanned group keys')


def _command(index, scope):
    command = SimpleNamespace(id='command.fixture.echo', action_stage='decode', effects=frozenset())
    spec = SimpleNamespace(task_id=f'task-{index}', scope_id=scope, required=True, kind='command', command=command)
    return TaskState(spec, scope_membership=(scope,))


def _capture(index, workload, *, group_by=None, key=None, offset=0, limit=20):
    return index.capture(
        workload, run_id='fixture', state_revision=1, phase='running', run_outcome=None,
        cancel_requested=False, now_ns=5, group_by=group_by, key=key, offset=offset, limit=limit,
    ).project()


@pytest.mark.parametrize('size', [100, 1_000, 10_000])
def test_scope_query_reads_only_the_requested_keys_and_aggregates(size):
    workload, accounting = _WorkloadIndex(), _WorkAccountingIndex(0)
    scopes = tuple(f'scope-{index}' for index in range(size))
    tasks = tuple(_command(index, scope) for index, scope in enumerate(scopes))
    workload.apply_registration(workload.prepare_registration(tasks, ()))
    for task in tasks:
        accounting.record_timing('acceptance', 'command', 5, descriptor=task.descriptor)

    scope_workload = workload._groups['scope']
    workload_lookups = scope_workload.values = _DirectLookups(scope_workload.values)
    metrics_lookups = accounting._groups['scope'] = _DirectLookups(accounting._groups['scope'])
    keys = scope_workload.keys = _KeyPages(scope_workload.keys)

    summary = _capture(accounting, workload)
    assert summary.rows == () and summary.group_count == 0
    assert summary.total.counts.logical_commands_registered == size
    assert summary.total.phases.acceptance.sum_ns == size * 5
    assert not (keys.pages or workload_lookups.lookups or metrics_lookups.lookups)

    offset = size - 21
    page = _capture(accounting, workload, group_by='scope', offset=offset)
    expected = scopes[offset:offset + 20]
    assert keys.pages == [slice(offset, offset + 20)]
    assert workload_lookups.lookups == metrics_lookups.lookups == list(expected)
    assert tuple(row.key for row in page.rows) == expected
    assert page.group_count == size and page.next_offset == offset + 20
    assert all(row.counts.logical_commands_registered == 1 for row in page.rows)
    assert all(row.phases.acceptance.sum_ns == 5 for row in page.rows)
    assert page.total == summary.total

    keys.pages.clear()
    workload_lookups.lookups.clear()
    metrics_lookups.lookups.clear()
    exact = _capture(accounting, workload, group_by='scope', key=scopes[-1])
    assert exact.group_count == 1 and exact.next_offset is None
    assert len(exact.rows) == 1 and exact.rows[0].key == scopes[-1]
    assert not keys.pages
    assert workload_lookups.lookups == metrics_lookups.lookups == [scopes[-1]]

    with pytest.raises(KeyError):
        _capture(accounting, workload, group_by='scope', key='absent')
    assert not keys.pages
    assert workload_lookups.lookups == [scopes[-1], 'absent']
    assert metrics_lookups.lookups == [scopes[-1]]

    empty = _capture(accounting, workload, group_by='scope', offset=size * 2)
    assert keys.pages == [slice(size * 2, size * 2 + 20)]
    assert empty.rows == () and empty.group_count == size and empty.next_offset is None
    assert empty.total == summary.total
    assert workload_lookups.lookups == [scopes[-1], 'absent']
    assert metrics_lookups.lookups == [scopes[-1]]


def test_repeated_classifications_retain_only_group_aggregates_and_open_tokens():
    workload, accounting = _WorkloadIndex(), _WorkAccountingIndex(0)
    descriptor = TaskDescriptor(
        'task', 'scope', True, 'command', 'data', command_id='command.fixture.echo',
        action_stage='decode', workload_scope_ids=('scope',),
    )
    active = accounting.begin('acceptance', 'command', 0, descriptor=descriptor)
    for time in range(10_000):
        token = accounting.begin('acceptance', 'command', time, descriptor=descriptor)
        assert accounting.close(token, time + 1)
    assert tuple(len(groups) for groups in accounting._groups.values()) == (1, 1, 1, 1)
    assert tuple(accounting._active) == (active,)
    accounting.close(active, 10_000)
    accounting.freeze(10_000)
    assert not accounting._active
    assert _capture(accounting, workload).total.phases.acceptance.samples == 10_001


def echo(inputs, settings, context):
    return {'value': inputs['value']}


def test_public_queries_project_the_detached_page_without_execution_state(monkeypatch):
    from stratbox.actions.catalog import ActionCatalog, DomainCatalog
    from stratbox.actions.model import CommandDefinition, MethodRef, PortContract
    from stratbox.core.execution.state.run import RunState
    from stratbox.core.execution.state.work_accounting import _CapturedWorkAccounting
    from stratbox.sdk import StrategyBox

    def forbidden(*args, **kwargs):
        pytest.fail('A work accounting query read execution details or storage')

    class ForbiddenRegistry:
        __getattribute__ = __getitem__ = __iter__ = __len__ = __bool__ = forbidden

    number = PortContract('integer', int)
    definition = CommandDefinition(
        'command.fixture.echo', inputs={'value': number}, outputs={'value': number},
        method=MethodRef(f'{__name__}:echo'), action_stage='calculate',
    )
    with StrategyBox(catalog=ActionCatalog({definition.id: definition}), domains=DomainCatalog({})) as box:
        handle = box.submit(definition.id, inputs={'value': 11})
        with handle.result(timeout=5):
            coordinator = box.session._coordinator
            run = coordinator._runs[handle.run_id]
            expected = handle.work_accounting(group_by='scope')
            capture = RunState.capture_work_accounting
            project = _CapturedWorkAccounting.project
            revisions = []

            def capture_locked(self, *args):
                assert coordinator._condition._is_owned()
                return capture(self, *args)

            def project_unlocked(self):
                assert not coordinator._condition._is_owned()
                revisions.append(self.revision)
                return project(self)

            with monkeypatch.context() as patch:
                patch.setattr(RunState, 'capture_work_accounting', capture_locked)
                patch.setattr(_CapturedWorkAccounting, 'project', project_unlocked)
                patch.setattr(RunState, 'snapshot', forbidden)
                patch.setattr(TaskState, '_snapshot', forbidden)
                for name in ('_tasks', '_tasks_view', '_scopes', '_scopes_view', '_extra_scopes'):
                    patch.setattr(run, name, ForbiddenRegistry())
                patch.setattr(box.session.store._backend, 'read', forbidden)
                assert handle.work_accounting(group_by='scope') == expected
                assert box.session.work_accounting(handle.run_id, group_by='scope') == expected
            assert revisions == [expected.revision, expected.revision]


def test_invalid_query_does_not_acquire_coordinator_condition():
    from stratbox.core.execution.coordinator.engine import Coordinator
    from stratbox.shared.errors import StratboxValueError

    class ForbiddenCondition:
        def __enter__(self):
            pytest.fail('The coordinator acquired its condition for an invalid query')

    coordinator = object.__new__(Coordinator)
    coordinator._condition = ForbiddenCondition()
    with pytest.raises(StratboxValueError, match='sdk.page_invalid'):
        coordinator.work_accounting('missing', limit=201)
    with pytest.raises(StratboxValueError, match='sdk.page_invalid'):
        coordinator._run_work_accounting(None, offset=-1)
