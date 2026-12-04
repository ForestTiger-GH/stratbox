"""Physical concurrency, continuously replenished maps and profile ownership."""
from contextlib import contextmanager
from threading import Condition, Event

import pytest

from plan_helpers import authored_plan
from stratbox.actions.catalog import ActionCatalog, DomainCatalog
from stratbox.actions.model import (
    CommandDefinition, GraphBody, MapCall, MethodRef, OperationDefinition,
    OutputRef, PortContract, ReuseContract,
)
from stratbox.actions.plan.models import (
    BoundCommand, CommandTask, MapTask, PreparedPlan, TemplateInput, ValueRef,
)
from stratbox.actions.plan.seal import seal_plan
from stratbox.core.execution.contracts import ExecutionSettings
from stratbox.core.execution.service import ExecutionService
from stratbox.sdk import StrategyBox
from stratbox.shared.errors import StratboxValueError


_STARTED = set()
_RELEASE = {}
_CONDITION = Condition()


def held(inputs, settings, context):
    value = inputs['value']
    with _CONDITION:
        _STARTED.add(value)
        _CONDITION.notify_all()
    assert _RELEASE[value].wait(30)
    return {'value': value}


def _plan(tasks, outputs):
    return authored_plan(PreparedPlan('parallelism.test', tuple(tasks), (), outputs,
                                    'parallelism.test', 'test-build'))


@contextmanager
def _hold_values(count):
    with _CONDITION:
        _STARTED.clear()
        _RELEASE.clear()
        _RELEASE.update({value: Event() for value in range(count)})
    try:
        yield
    finally:
        for event in _RELEASE.values():
            event.set()


def _held_command():
    return BoundCommand('command.parallelism.held', MethodRef(__name__ + ':held'), {},
                        {'value': PortContract('number', int)}, {'value': PortContract('number', int)},
                        resources={'network': 1, 'storage_write': 1}, reuse=ReuseContract(shareable=False),
                        action_stage='acquire')


@pytest.mark.parametrize('parallelism', (1, 3, 20, None), ids=('one', 'three', 'twenty', 'stock'))
def test_default_map_refills_a_released_slot_without_waiting_for_other_members(parallelism):
    expected = 100 if parallelism is None else parallelism
    count = expected + 5
    work = _held_command()
    template = _plan((CommandTask('held', work, {'value': TemplateInput('item')}),),
                     {'value': ValueRef('held')})
    mapped = MapTask('map', template, tuple(range(count)), item_output='value')
    settings = None if parallelism is None else ExecutionSettings().with_parallelism(parallelism)
    with ExecutionService(settings=settings) as service:
        with _hold_values(count):
            handle = service.submit(_plan((mapped,), {'values': ValueRef('map', 'items')}))
            with _CONDITION:
                assert _CONDITION.wait_for(lambda: len(_STARTED) >= expected, timeout=15)
                assert _STARTED == set(range(expected))
            _RELEASE[0].set()
            with _CONDITION:
                assert _CONDITION.wait_for(lambda: expected in _STARTED, timeout=15)
                assert all(not _RELEASE[item].is_set() for item in range(1, expected))
        with handle.result(15) as result:
            assert result.outcome == 'succeeded', result.diagnostics
            assert result.output('values') == tuple(range(count))
        measured = service.statistics()['parallelism']
        assert measured['peak_workers'] == expected
        assert measured['peak_resources']['network'] == expected
        assert measured['peak_resources']['storage_write'] == expected
        assert measured['active_workers'] == 0
        assert measured['completed_work_by_phase']['acquire'] == count
        assert measured['work_seconds_by_phase']['acquire'] > 0


def test_authored_map_prepares_the_stock_window_without_changing_explicit_windows():
    command = CommandDefinition('command.parallelism.held', method=MethodRef(__name__ + ':held'),
                                inputs={'value': PortContract('number', int)},
                                outputs={'value': PortContract('number', int)})
    operations = []
    for action_id, options in (('operation.parallelism.default', {}),
                               ('operation.parallelism.explicit', {'window': 4})):
        mapped = MapCall('map', command.id, tuple(range(101)), item_input='value', output_port='value', **options)
        operations.append(OperationDefinition(action_id, outputs={'values': PortContract('numbers', tuple)},
            body=GraphBody((mapped,), {'values': OutputRef('map', 'items')})))
    catalog = ActionCatalog({definition.id: definition for definition in (command, *operations)})
    with StrategyBox(catalog=catalog, domains=DomainCatalog({})) as box:
        default, explicit = (box.prepare(operation.id) for operation in operations)
        assert default.tasks[0].window == 100
        assert explicit.tasks[0].window == 4


def test_stock_profile_runs_one_hundred_independent_graphs_and_refills():
    count = 101
    work = _held_command()
    with ExecutionService() as service:
        settings = service.settings
        assert settings.max_workers == settings.active_runs == 100
        assert settings.max_pending_runs >= 100
        assert set(settings.capacities.values()) == {100}
        plans = [seal_plan(PreparedPlan('parallelism.test', (CommandTask('held', work, {'value': value}),),
                         (), {'value': ValueRef('held')}, 'parallelism.test', service.build_identity))
                 for value in range(count)]
        with _hold_values(count):
            handles = [service.submit(plan) for plan in plans]
            with _CONDITION:
                assert _CONDITION.wait_for(lambda: len(_STARTED) >= 100, timeout=15)
                assert len(_STARTED) == 100
                released = min(_STARTED)
            _RELEASE[released].set()
            with _CONDITION:
                assert _CONDITION.wait_for(lambda: len(_STARTED) == count, timeout=15)
        for value, handle in enumerate(handles):
            with handle.result(15) as result:
                assert result.outcome == 'succeeded', result.diagnostics
                assert result.output('value') == value
        assert service.statistics()['parallelism']['peak_workers'] == 100
        assert service.statistics()['open_runs'] == 0


def test_uniform_parallelism_preserves_memory_budgets_and_explicit_custom_resource_capacity():
    original = ExecutionSettings(max_retained_bytes=123456, max_pending_runs=17,
                                 max_staged_bytes=654321, max_staged_readers=4,
                                 capacities={'network': 2, 'custom_license': 1})
    changed = original.with_parallelism(7)
    assert changed.max_workers == changed.active_runs == 7
    assert changed.capacities['network'] == changed.capacities['storage_write'] == 7
    assert changed.capacities['custom_license'] == 1
    assert changed.max_retained_bytes == 123456 and changed.max_pending_runs == 17
    assert changed.max_staged_bytes == 654321 and changed.max_staged_readers == 4
    assert original.capacities['network'] == 2
    for invalid in (0, -1, True, 2.5, '20'):
        with pytest.raises(StratboxValueError):
            original.with_parallelism(invalid)


@pytest.mark.parametrize(('profile', 'capacity'), ((None, 100), (ExecutionSettings(capacities={'network': 7}), 7)))
def test_default_http_is_sized_from_selected_profile_and_closed_with_its_service(monkeypatch, profile, capacity):
    monkeypatch.setattr('stratbox.core.runtime.discovery.active_providers', lambda: None)
    with ExecutionService(settings=profile) as service:
        http = service.resolve_provider('http')
        assert http.statistics()['configured_per_origin'] == capacity
    assert http._closed


def test_supplied_http_remains_caller_owned_when_another_local_provider_is_resolved(monkeypatch):
    monkeypatch.setattr('stratbox.core.runtime.discovery.active_providers', lambda: None)
    class Http:
        closed = False
        def close(self):
            self.closed = True
    http = Http()
    with ExecutionService(providers={'http': http}) as service:
        service.resolve_provider('filestore')
        assert service.resolve_provider('http') is http
    assert not http.closed
