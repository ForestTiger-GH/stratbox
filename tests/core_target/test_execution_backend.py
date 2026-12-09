"""Exercise the local invocation boundary through the composed execution service."""

from dataclasses import dataclass
from threading import Event, Lock, Thread, current_thread
from time import monotonic, sleep

import numpy as np
import pytest
from plan_helpers import authored_plan

from stratbox.actions.model import MethodRef, PortContract, ReuseContract
from stratbox.actions.plan.models import BoundCommand, CommandTask, PreparedPlan, ValueRef
from stratbox.core.execution.context import CommandContext
from stratbox.core.execution.contracts import CommandCompletion, ExecutionSettings
from stratbox.core.execution.runner.backends.local import LocalPythonBackend
from stratbox.core.execution.service import ExecutionService
from stratbox.shared.errors.failures import ExecutionFailure


@dataclass(frozen=True)
class MethodGate:
    entered: Event
    release: Event


_gate: MethodGate


@pytest.fixture
def method_gate():
    global _gate
    _gate = MethodGate(Event(), Event())
    return _gate


def held_reply(inputs, settings, context):
    _gate.entered.set()
    assert _gate.release.wait(10), 'The test did not release the physical invocation'
    return inputs['value']


def scalar_reply(inputs, settings, context):
    return inputs['value']


def sum_reply(inputs, settings, context):
    inputs['value'][0] += 1
    settings['adjustment'][0] += 2
    answer = int(inputs['value'][0] + settings['adjustment'][0])
    if settings['form'] == 'mapping':
        return {'value': answer}
    if settings['form'] == 'completion':
        return CommandCompletion({'value': answer})
    return answer


def ordinary_failure(inputs, settings, context):
    raise RuntimeError('The command raised an ordinary exception')


def invalid_reply(inputs, settings, context):
    return {'value': 'The output contract requires an integer'}


def command_plan(method, *, task_id='work', value=7, settings=None, resources=None, reusable=False):
    command = BoundCommand(
        'command.test.backend.' + method.__name__,
        MethodRef(f'{__name__}:{method.__name__}', work_dependencies=() if reusable else None),
        settings or {}, {'value': PortContract('input', type(value))}, {'value': PortContract('number', int)},
        resources=resources or {'cpu': 1},
        reuse=ReuseContract.deterministic_work(completed=True) if reusable else ReuseContract(shareable=False),
    )
    return authored_plan(PreparedPlan('backend.regression', (CommandTask(task_id, command, {'value': value}),),
        (), {'value': ValueRef(task_id)}, 'backend.regression', 'test-build'))


@dataclass(frozen=True)
class BackendCall:
    method: object
    thread: Thread
    worker_active: bool
    inputs: object
    settings: object
    context: CommandContext


def spy_on_backend(monkeypatch, service):
    original = LocalPythonBackend.execute
    calls = []
    lock = Lock()

    def observe(backend, method, inputs, settings, context):
        call = BackendCall(method, current_thread(),
            getattr(service._coordinator._worker_local, 'active', False), inputs, settings, context)
        with lock:
            calls.append(call)
        return original(backend, method, inputs, settings, context)

    def snapshot():
        with lock:
            return tuple(calls)

    monkeypatch.setattr(LocalPythonBackend, 'execute', observe)
    return snapshot


def wait_for(predicate):
    deadline = monotonic() + 5
    while monotonic() < deadline:
        if predicate():
            return
        sleep(.002)
    assert predicate(), 'The execution service did not reach the expected state'


def test_join_and_cache_share_one_local_invocation_with_separate_canonical_acceptance(monkeypatch, method_gate):
    plan = command_plan(held_reply, reusable=True)
    with ExecutionService(settings=ExecutionSettings(max_workers=1)) as service:
        calls = spy_on_backend(monkeypatch, service)
        producer = service.submit(plan)
        try:
            assert method_gate.entered.wait(5)
            follower = service.submit(plan)
            wait_for(lambda: follower.snapshot()['tasks']['work'] == 'waiting_shared')
            running = producer.work_accounting(group_by=None).total
            waiting = follower.work_accounting(group_by=None).total
            assert running.counts.invocations_active == running.phases.invocation.active == 1
            assert waiting.counts.joined_consumers == waiting.phases.waiting.active == 1
            assert waiting.counts.joined_with_invocation == 0
            assert service.physical_work_accounting().invocation.active == 1
        finally:
            method_gate.release.set()

        with producer.result(5) as first, follower.result(5) as second, service.run(plan, timeout=5) as third:
            accepted = []
            for result, work_fact in zip((first, second, third), ('work.started', 'work.joined', 'work.reused')):
                assert result.outcome == 'succeeded', result.diagnostics
                assert result.output() == 7
                facts = service.journal.read(run_id=result.run_id)
                assert sum(fact.kind == work_fact for fact in facts) == 1
                committed, = (fact for fact in facts if fact.kind == 'acceptance.committed')
                record, = service.store.evidence.acceptance_records(committed)
                assert result.accepted_use() == record['accepted_use_ref']
                accepted.append(result.accepted_use())
            assert len(set(accepted)) == 3
            measured = (first.work_accounting.total, second.work_accounting.total,
                third.work_accounting.total)
            for entry, (handoff, calls_started, joined, joined_calls, cache) in zip(
                    measured, ((1, 1, 0, 0, 0), (0, 0, 1, 1, 0), (0, 0, 0, 0, 1))):
                counts = entry.counts
                assert counts.logical_commands_registered == 1
                assert counts.producer_handoffs == handoff
                assert counts.invocations_started == counts.invocations_finished == calls_started
                assert counts.joined_consumers == joined
                assert counts.joined_with_invocation == joined_calls
                assert counts.cache_hits == cache
                assert counts.invocations_avoided == joined_calls + cache
                assert entry.phases.invocation.samples == calls_started
                assert entry.phases.acceptance.samples > 0
                assert entry.phases.commitment.samples > 0
            session = service.physical_work_accounting()
            assert session.producer_handoffs == session.invocations_started == session.invocations_finished == 1
            assert session.invocation == measured[0].phases.invocation

        call, = calls()
        assert call.method is held_reply
        assert call.thread in service._coordinator.scheduler.pool._threads
        assert call.worker_active


@pytest.mark.parametrize('form', ['mapping', 'completion', 'scalar'])
def test_local_backend_gets_isolated_arguments_and_runner_accepts_raw_return(monkeypatch, form):
    value, adjustment = np.array([3]), np.array([5])
    plan = command_plan(sum_reply, value=value, settings={'form': form, 'adjustment': adjustment})
    task, = plan.tasks
    with ExecutionService() as service:
        calls = spy_on_backend(monkeypatch, service)
        with service.run(plan, timeout=5) as result:
            assert result.outcome == 'succeeded', result.diagnostics
            assert result.output() == 11
            call, = calls()
            assert call.method is sum_reply
            assert isinstance(call.context, CommandContext)
            assert call.context.inputs is call.inputs
            assert call.context.run_id == result.run_id
            assert call.context.task_id == task.task_id
            assert call.context.action_id == task.command.id
            with pytest.raises(ExecutionFailure, match='provider.undeclared'):
                call.context.provider('network')
            assert not np.shares_memory(call.inputs['value'], task.inputs['value'])
            assert not np.shares_memory(call.settings['adjustment'], task.command.settings['adjustment'])
            assert int(value[0]) == int(task.inputs['value'][0]) == 3
            assert int(adjustment[0]) == int(task.command.settings['adjustment'][0]) == 5


@pytest.mark.parametrize(('method', 'code'), [
    (ordinary_failure, 'internal.error'),
    (invalid_reply, 'acceptance.value_type_mismatch'),
])
def test_backend_and_acceptance_failures_leave_the_next_invocation_available(monkeypatch, method, code):
    with ExecutionService(settings=ExecutionSettings(max_workers=1)) as service:
        calls = spy_on_backend(monkeypatch, service)
        with service.run(command_plan(method), timeout=5) as failed:
            assert failed.outcome == 'failed' and not failed.outputs and not failed.accepted_uses
            assert code in failed.diagnostic_codes
            assert not any(fact.kind == 'acceptance.committed' for fact in service.journal.read(run_id=failed.run_id))
            measured = failed.work_accounting.total
            assert measured.counts.invocations_started == measured.counts.invocations_finished == 1
            assert measured.counts.backend_raised == (method is ordinary_failure)
            assert measured.phases.invocation.samples == 1
            assert measured.phases.commitment.samples == 0
        assert service.state == 'running'
        assert not any(service.statistics()['resource_claims'].values())
        with service.run(command_plan(scalar_reply), timeout=5) as next_result:
            assert next_result.outcome == 'succeeded', next_result.diagnostics
            assert next_result.output() == 7
            assert next_result.work_accounting.total.counts.backend_returned == 1
        assert tuple(call.method for call in calls()) == (method, scalar_reply)


def test_cancelled_noncooperative_local_invocation_keeps_its_physical_claims(monkeypatch, method_gate):
    settings = ExecutionSettings(max_workers=1, active_runs=2, capacities={'solver': 1, 'cpu': 1})
    with ExecutionService(settings=settings) as service:
        calls = spy_on_backend(monkeypatch, service)
        scheduler = service._coordinator.scheduler
        release_claims = scheduler.release
        solver_releases = []

        def observe_release(claims):
            if claims.get('solver'):
                solver_releases.append(dict(claims))
            return release_claims(claims)

        monkeypatch.setattr(scheduler, 'release', observe_release)
        held = service.submit(command_plan(held_reply, resources={'solver': 1}))
        try:
            assert method_gate.entered.wait(5)
            assert held.cancel()
            queued = service.submit(command_plan(scalar_reply, task_id='next', value=19))
            wait_for(lambda: queued.snapshot()['waiting_tickets'].get('next') is not None)
            assert not held.done() and not queued.done()
            statistics = service.statistics()
            assert statistics['active_physical_work'] == 1
            assert statistics['resource_claims']['worker'] == statistics['resource_claims']['solver'] == 1
            assert statistics['parallelism']['active_workers'] == 1
            assert statistics['parallelism']['active_resources']['solver'] == 1
            physical = held.work_accounting(group_by=None).total
            assert physical.counts.invocations_active == physical.phases.invocation.active == 1
            assert physical.phases.invocation.samples == 0
            assert queued.work_accounting(group_by=None).total.phases.waiting.active == 1
            assert not solver_releases
            call, = calls()
            assert call.method is held_reply
        finally:
            method_gate.release.set()

        with held.result(5) as cancelled, queued.result(5) as succeeded:
            assert cancelled.outcome == 'cancelled' and not cancelled.outputs
            assert succeeded.outcome == 'succeeded', succeeded.diagnostics
            assert succeeded.output() == 19
            measured = cancelled.work_accounting.total
            assert measured.counts.invocations_finished == measured.phases.invocation.samples == 1
            assert measured.counts.invocations_active == measured.phases.invocation.active == 0
            assert any(detail.phase == 'waiting' and detail.kind == 'claims' and detail.totals.samples == 1
                for detail in succeeded.work_accounting.total.details)
        assert tuple(call.method for call in calls()) == (held_reply, scalar_reply)
        assert solver_releases == [{'solver': 1, 'worker': 1}]
        statistics = service.statistics()
        assert statistics['active_physical_work'] == statistics['parallelism']['active_workers'] == 0
        assert not any(statistics['resource_claims'].values())
