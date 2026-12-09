"""Physical work uses the callable selected during binding."""
from functools import partial
import sys
from types import FunctionType, ModuleType

import pytest
from plan_helpers import authored_plan

from stratbox.actions.model import MethodRef, PortContract, ReuseContract, WorkDependency
from stratbox.actions.plan.models import BoundCommand, CommandTask, PreparedPlan, ValueRef
from stratbox.core.execution import ExecutionService
from stratbox.core.execution.values.identity import code_identity
from stratbox.core.execution.work.owner import WorkOwner


def offset(inputs, settings, context, *, amount):
    return {'value': inputs['value'] + amount}


def increment_ten(inputs, settings, context):
    return {'value': inputs['value'] + 10}


def increment_twenty(inputs, settings, context):
    return {'value': inputs['value'] + 20}


first = partial(offset, amount=10)
second = partial(offset, amount=20)
selected = first


class Configured:
    def __init__(self, amount):
        self.amount = amount

    def __call__(self, inputs, settings, context):
        return {'value': inputs['value'] + self.amount}


def _reusable_plan(locator, *, dependencies=()):
    port = PortContract('integer', int)
    command = BoundCommand('command.test.callable_reuse',
        MethodRef(locator, work_dependencies=dependencies), None, {'value': port}, {'value': port},
        reuse=ReuseContract.deterministic_work(completed=True))
    return authored_plan(PreparedPlan('test', (CommandTask('work', command, {'value': 1}),), (),
        {'value': ValueRef('work')}, 'test', 'build'))


def _work_facts(service, run_id):
    return [fact for fact in service.journal.read(run_id=run_id) if fact.kind.startswith('work.')]


@pytest.mark.parametrize('value', [first, second, Configured(10), Configured(20).__call__, [].append])
def test_opaque_callable_does_not_advertise_exact_code_identity(value):
    with pytest.raises(TypeError, match='opaque_callable_state'):
        code_identity(value)


def test_opaque_callable_cannot_reuse_even_with_the_same_locator_and_explicit_permission(monkeypatch):
    plan = _reusable_plan(__name__ + ':selected')
    with ExecutionService() as service, service.run(plan) as a:
        assert a.output() == 11
        monkeypatch.setattr(__name__ + '.selected', second)
        with service.run(plan) as b:
            assert b.output() == 21
            assert [fact.kind for fact in _work_facts(service, b.run_id)] == ['work.started', 'work.finished']


@pytest.mark.parametrize('dependencies', ((), (WorkDependency('missing', 'setting', 'snapshot'),)),
                         ids=('declared-empty', 'missing-dependency'))
def test_callable_without_module_metadata_runs_as_independent_work(monkeypatch, dependencies):
    method = FunctionType(increment_ten.__code__, {})
    monkeypatch.setattr(__name__ + '.selected', method)
    plan = _reusable_plan(__name__ + ':selected', dependencies=dependencies)
    with ExecutionService() as service:
        for _ in range(2):
            with service.run(plan) as result:
                assert result.outcome == 'succeeded', result.diagnostics
                assert result.output() == 11
                assert [fact.kind for fact in _work_facts(service, result.run_id)] == ['work.started', 'work.finished']
        assert service.statistics()['completed_work'] == 0


def test_code_identity_ignores_callable_resolve_attribute(monkeypatch):
    digest = code_identity(increment_ten)
    monkeypatch.setattr(increment_ten, 'resolve', lambda: increment_twenty, raising=False)
    assert code_identity(increment_ten) == digest


def test_locator_replacement_cannot_hit_cache_for_a_different_callable(monkeypatch):
    resolve_calls = []

    def false_resolve():
        resolve_calls.append(True)
        return increment_twenty

    monkeypatch.setattr(increment_ten, 'resolve', false_resolve, raising=False)
    monkeypatch.setattr(__name__ + '.selected', increment_ten)
    plan = _reusable_plan(__name__ + ':selected')
    with ExecutionService() as service:
        with service.run(plan) as result:
            assert result.output() == 11
            start_a, finish_a = _work_facts(service, result.run_id)
            assert (start_a.kind, finish_a.kind) == ('work.started', 'work.finished')
        monkeypatch.setattr(__name__ + '.selected', increment_twenty)
        with service.run(plan) as result:
            assert result.output() == 21
            start_b, finish_b = _work_facts(service, result.run_id)
            assert (start_b.kind, finish_b.kind) == ('work.started', 'work.finished')
            assert start_b.physical_work_id != start_a.physical_work_id
        with service.run(plan) as result:
            assert result.output() == 21
            assert [fact.kind for fact in _work_facts(service, result.run_id)] == ['work.reused']
    assert resolve_calls == []


@pytest.mark.parametrize(('dependencies', 'repeat_facts'), (
    ((), ['work.reused']),
    ((WorkDependency('missing', 'setting', 'snapshot'),), ['work.started', 'work.finished']),
), ids=('complete-basis', 'missing-dependency'))
def test_dispatch_executes_previously_selected_callable(monkeypatch, dependencies, repeat_facts):
    monkeypatch.setattr(__name__ + '.selected', increment_ten)
    dispatch = WorkOwner.dispatch

    def replace_before_dispatch(owner, *args, **kwargs):
        monkeypatch.setattr(__name__ + '.selected', increment_twenty)
        return dispatch(owner, *args, **kwargs)

    monkeypatch.setattr(WorkOwner, 'dispatch', replace_before_dispatch)
    plan = _reusable_plan(__name__ + ':selected', dependencies=dependencies)
    with ExecutionService() as service:
        for expected in (11, 21):
            with service.run(plan) as result:
                assert result.output() == expected
                assert [fact.kind for fact in _work_facts(service, result.run_id)] == ['work.started', 'work.finished']
        with service.run(plan) as result:
            assert result.output() == 21
            assert [fact.kind for fact in _work_facts(service, result.run_id)] == repeat_facts


@pytest.mark.parametrize(('resolution_error', 'code', 'exception_type'), (
    ('missing-module', 'internal.error', 'ModuleNotFoundError'),
    ('missing-symbol', 'internal.error', 'AttributeError'),
    ('non-callable', 'method.not_callable', 'StratboxTypeError'),
))
def test_binding_failure_is_resolved_once_and_finishes_without_backend(
        monkeypatch, resolution_error, code, exception_type):
    from stratbox.core.execution.runner.backends.local import LocalPythonBackend

    module_name = __name__ + '.binding_fixture'
    module = ModuleType(module_name)
    locator = module_name + ':method'
    if resolution_error != 'missing-module':
        monkeypatch.setitem(sys.modules, module_name, module)
    if resolution_error == 'non-callable':
        module.method = 1

    resolutions = []
    backend_calls = []
    resolve = MethodRef.resolve
    execute = LocalPythonBackend.execute

    def observe_resolution(reference):
        resolutions.append(reference.locator)
        return resolve(reference)

    def observe_execution(backend, method, inputs, settings, context):
        backend_calls.append(method)
        return execute(backend, method, inputs, settings, context)

    monkeypatch.setattr(MethodRef, 'resolve', observe_resolution)
    monkeypatch.setattr(LocalPythonBackend, 'execute', observe_execution)
    plan = _reusable_plan(locator)
    with ExecutionService() as service:
        with service.run(plan) as result:
            assert result.outcome == 'failed' and not result.outputs
            diagnostic, = (item for item in result.diagnostics if item.code == code)
            assert diagnostic.location.stage == 'execution'
            assert diagnostic.safe_cause.exception_type == exception_type
            start, finish = _work_facts(service, result.run_id)
            assert (start.kind, finish.kind) == ('work.started', 'work.finished')
            assert (start.physical_work_id, start.attempt_id) == (finish.physical_work_id, finish.attempt_id)
            assert finish.data['outcome'] == 'failed'
            assert finish.data['physical_outcome'] is None
        assert service.statistics()['completed_work'] == 0
        assert resolutions == [locator]
        assert backend_calls == []

        module.method = increment_ten
        monkeypatch.setitem(sys.modules, module_name, module)
        with service.run(plan) as result:
            assert result.output() == 11
        assert resolutions == [locator, locator]
        assert backend_calls == [increment_ten]
