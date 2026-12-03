"""Physical concurrency, continuously replenished maps and profile ownership."""
from threading import Condition, Event

import pytest

from plan_helpers import authored_plan
from stratbox.actions.model import MethodRef, PortContract, ReuseContract
from stratbox.actions.plan.models import BoundCommand, CommandTask, MapTask, PreparedPlan, TemplateInput, ValueRef
from stratbox.core.execution.contracts import ExecutionSettings
from stratbox.core.execution.service import ExecutionService
from stratbox.shared.errors import StratboxValueError


_STARTED = set()
_RELEASE = {}
_CONDITION = Condition()


def held(inputs, settings, context):
    value = inputs['value']
    with _CONDITION:
        _STARTED.add(value)
        _CONDITION.notify_all()
    while not _RELEASE[value].wait(.01):
        context.checkpoint()
    return {'value': value}


def _plan(tasks, outputs):
    return authored_plan(PreparedPlan('parallelism.test', tuple(tasks), (), outputs,
                                    'parallelism.test', 'test-build'))


@pytest.mark.parametrize('parallelism', (1, 3, 20))
def test_default_map_refills_a_released_slot_without_waiting_for_other_members(parallelism):
    count = 25
    with _CONDITION:
        _STARTED.clear()
        _RELEASE.clear()
        _RELEASE.update({value: Event() for value in range(count)})
    work = BoundCommand('command.parallelism.held', MethodRef(__name__ + ':held'), {},
        {'value': PortContract('number', int)}, {'value': PortContract('number', int)},
        resources={'network': 1, 'storage_write': 1}, reuse=ReuseContract(shareable=False),
        action_stage='acquire')
    template = _plan((CommandTask('held', work, {'value': TemplateInput('item')}),),
                     {'value': ValueRef('held')})
    mapped = MapTask('map', template, tuple(range(count)), item_output='value')
    settings = ExecutionSettings().with_parallelism(parallelism)
    with ExecutionService(settings=settings) as service:
        try:
            handle = service.submit(_plan((mapped,), {'values': ValueRef('map', 'items')}))
            with _CONDITION:
                assert _CONDITION.wait_for(lambda: len(_STARTED) == parallelism, timeout=5)
                assert _STARTED == set(range(parallelism))
            _RELEASE[0].set()
            with _CONDITION:
                assert _CONDITION.wait_for(lambda: parallelism in _STARTED, timeout=5)
                assert all(not _RELEASE[item].is_set() for item in range(1, parallelism))
        finally:
            for event in _RELEASE.values():
                event.set()
        with handle.result(10) as result:
            assert result.outcome == 'succeeded', result.diagnostics
            assert result.output('values') == tuple(range(count))
        measured = service.statistics()['parallelism']
        assert measured['peak_workers'] == parallelism
        assert measured['peak_resources']['network'] == parallelism
        assert measured['peak_resources']['storage_write'] == parallelism
        assert measured['active_workers'] == 0
        assert measured['completed_work_by_phase']['acquire'] == count
        assert measured['work_seconds_by_phase']['acquire'] > 0


def test_uniform_parallelism_preserves_memory_budgets_and_explicit_custom_resource_capacity():
    original = ExecutionSettings(max_retained_bytes=123456, max_pending_runs=17,
                                 capacities={'network': 2, 'custom_license': 1})
    changed = original.with_parallelism(7)
    assert changed.max_workers == changed.active_runs == 7
    assert changed.capacities['network'] == changed.capacities['storage_write'] == 7
    assert changed.capacities['custom_license'] == 1
    assert changed.max_retained_bytes == 123456 and changed.max_pending_runs == 17
    assert original.capacities['network'] == 2
    for invalid in (0, -1, True, 2.5, '20'):
        with pytest.raises(StratboxValueError):
            original.with_parallelism(invalid)


def test_default_http_is_sized_from_selected_profile_and_closed_with_its_service(monkeypatch):
    monkeypatch.setattr('stratbox.core.runtime.discovery.active_providers', lambda: None)
    with ExecutionService(settings=ExecutionSettings(capacities={'network': 7})) as service:
        http = service.resolve_provider('http')
        assert http.statistics()['configured_per_origin'] == 7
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
