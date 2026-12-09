"""Verify physical work accounting at handoff, backend exit, and drain."""

from threading import Event

from stratbox.core.execution.contracts import ExecutionSettings
from stratbox.core.execution.inputs import canonical
from stratbox.core.execution.runner.backends.local import LocalPythonBackend
from stratbox.core.execution.service import ExecutionService
from stratbox.core.runtime.configuration import RuntimeConfiguration
from stratbox.core.storage.evidence.store import StateEvidenceStore
from stratbox.shared.errors.failures import ExecutionFailure

from test_execution_adversarial import GateJournal, scalar_plan
from test_execution_backend import command_plan, scalar_reply, spy_on_backend, wait_for


def test_cancel_before_dispatch_counts_no_handoff_or_backend():
    journal = GateJournal('work.started')
    with ExecutionService(store=StateEvidenceStore(journal)) as service:
        handle = service.submit(scalar_plan(3))
        try:
            assert journal.entered.wait(5)
            assert handle.cancel()
        finally:
            journal.release.set()
        with handle.result(5) as result:
            assert result.outcome == 'cancelled'
            totals = result.work_accounting.total
            assert totals.counts.logical_commands_registered == 1
            assert totals.counts.producer_handoffs == totals.counts.invocations_started == 0
            assert totals.counts.avoided_fraction is None
            assert totals.phases.invocation.samples == totals.phases.invocation.active == 0
            assert totals.phases.finalization.samples == 1
        assert service.physical_work_accounting().producer_handoffs == 0


def test_shared_generation_stopped_before_backend_records_no_avoidance(monkeypatch):
    entered, release = Event(), Event()

    def deny_context(*args):
        entered.set()
        assert release.wait(5)
        raise ExecutionFailure('input.required', context={'subject': 'fixture'})

    plan = command_plan(scalar_reply, reusable=True)
    with ExecutionService(settings=ExecutionSettings(max_workers=1, active_runs=2)) as service:
        calls = spy_on_backend(monkeypatch, service)
        monkeypatch.setattr(service._coordinator.runner, 'context', deny_context)
        producer = service.submit(plan)
        try:
            assert entered.wait(5)
            follower = service.submit(plan)
            wait_for(lambda: follower.snapshot()['tasks']['work'] == 'waiting_shared')
            live = producer.work_accounting(group_by=None).total
            assert live.counts.producer_handoffs == live.phases.input_preparation.active == 1
            assert live.counts.invocations_started == live.phases.invocation.active == 0
        finally:
            release.set()
        with producer.result(5) as first, follower.result(5) as second:
            assert first.outcome == second.outcome == 'failed'
            left, right = first.work_accounting.total, second.work_accounting.total
            assert left.counts.producer_handoffs == left.phases.input_preparation.samples == 1
            assert left.counts.invocations_started == left.phases.invocation.samples == 0
            assert right.counts.joined_consumers == 1
            assert right.counts.joined_with_invocation == right.counts.invocations_avoided == 0
            assert right.counts.avoided_fraction is None
            assert right.phases.waiting.active == 0
        assert calls() == ()
        session = service.physical_work_accounting()
        assert session.producer_handoffs == 1 and session.invocations_started == 0


def test_failed_canonical_input_restoration_closes_preparation_without_dispatch(monkeypatch):
    def deny_restoration(*args, **kwargs):
        raise ExecutionFailure('input.required', context={'subject': 'fixture'})

    with ExecutionService() as service:
        monkeypatch.setattr(service._coordinator._values, 'described', lambda value: False)
        monkeypatch.setattr(canonical, 'restore_canonical_inputs', deny_restoration)
        with service.run(command_plan(scalar_reply), timeout=5) as result:
            assert result.outcome == 'failed' and 'input.required' in result.diagnostic_codes
            totals = result.work_accounting.total
            assert totals.counts.producer_handoffs == totals.counts.invocations_started == 0
            assert totals.phases.input_preparation.samples == 1
            assert totals.phases.input_preparation.active == 0
            detail, = (detail for detail in totals.details if detail.phase == 'input_preparation')
            assert detail.kind == 'logical' and detail.totals == totals.phases.input_preparation
        assert service.physical_work_accounting().invocations_started == 0


def test_backend_base_exception_is_counted_once_for_producer_and_follower_in_drain(monkeypatch):
    entered, release = Event(), Event()

    def abort_backend(backend, method, inputs, settings, context):
        entered.set()
        assert release.wait(5)
        raise BaseException('Controlled backend interruption')

    plan = command_plan(scalar_reply, reusable=True)
    with ExecutionService(settings=ExecutionSettings(max_workers=1, active_runs=2)) as service:
        monkeypatch.setattr(LocalPythonBackend, 'execute', abort_backend)
        first = service.submit(plan)
        try:
            assert entered.wait(5)
            second = service.submit(plan)
            wait_for(lambda: second.snapshot()['tasks']['work'] == 'waiting_shared')
        finally:
            release.set()
        with first.result(5) as producer, second.result(5) as follower:
            assert producer.outcome == follower.outcome == 'failed'
            left, right = producer.work_accounting.total, follower.work_accounting.total
            assert left.counts.invocations_finished == left.counts.backend_raised == 1
            assert left.phases.invocation.samples == 1
            assert right.counts.invocations_started == 0
            assert right.counts.joined_with_invocation == right.counts.joined_consumers == 1
            assert right.phases.waiting.active == 0
            assert left.phases.finalization.samples == right.phases.finalization.samples == 1
        session = service.physical_work_accounting()
        assert session.invocations_finished == session.backend_raised == session.invocation.samples == 1


def test_parallel_invocation_sums_match_exact_backend_windows(monkeypatch):
    entered = {1: Event(), 2: Event()}
    release = {1: Event(), 2: Event()}
    now_ns = 0

    def clock():
        return now_ns

    def held_backend(backend, method, inputs, settings, context):
        value = inputs['value']
        entered[value].set()
        assert release[value].wait(5)
        return method(inputs, settings, context)

    monkeypatch.setattr(LocalPythonBackend, 'execute', held_backend)
    configuration = RuntimeConfiguration(settings=ExecutionSettings(max_workers=2, active_runs=2,
        capacities={'cpu': 2}))
    with ExecutionService._open(configuration, _clock_ns=clock) as service:
        first = service.submit(command_plan(scalar_reply, value=1))
        second = service.submit(command_plan(scalar_reply, value=2))
        try:
            assert entered[1].wait(5) and entered[2].wait(5)
            assert service.physical_work_accounting().invocation.active == 2
            now_ns = 40_000_000
            release[1].set()
            with first.result(5) as result:
                assert result.work_accounting.total.phases.invocation.sum_ns == now_ns
                assert result.work_accounting.elapsed_ns == now_ns
            now_ns = 60_000_000
        finally:
            release[1].set()
            release[2].set()
        with second.result(5) as result:
            assert result.work_accounting.total.phases.invocation.sum_ns == now_ns
            assert result.work_accounting.elapsed_ns == now_ns
        session = service.physical_work_accounting()
        assert session.invocation.sum_ns == 100_000_000
        assert session.invocation.max_ns == 60_000_000
        assert session.invocation.samples == 2 and session.invocation.active == 0


def test_cancelled_producer_retains_physical_attribution_for_multiple_followers(monkeypatch):
    entered, release = Event(), Event()

    def held_backend(backend, method, inputs, settings, context):
        entered.set()
        assert release.wait(5)
        return method(inputs, settings, context)

    monkeypatch.setattr(LocalPythonBackend, 'execute', held_backend)
    plan = command_plan(scalar_reply, reusable=True)
    with ExecutionService(settings=ExecutionSettings(max_workers=2, active_runs=9)) as service:
        producer = service.submit(plan)
        try:
            assert entered.wait(5)
            followers = [service.submit(plan) for _ in range(8)]
            wait_for(lambda: all(handle.snapshot()['tasks']['work'] == 'waiting_shared'
                for handle in followers))
            assert producer.cancel()
            for handle in followers[::2]:
                assert handle.cancel()
            assert producer.work_accounting(group_by=None).total.counts.invocations_active == 1
        finally:
            release.set()
        with producer.result(5) as result:
            assert result.outcome == 'cancelled'
            assert result.work_accounting.total.counts.invocations_finished == 1
        for index, handle in enumerate(followers):
            with handle.result(5) as result:
                assert result.outcome == ('succeeded' if index % 2 else 'cancelled')
                counts = result.work_accounting.total.counts
                assert counts.joined_consumers == counts.joined_with_invocation == 1
                assert counts.invocations_started == 0
        assert service.physical_work_accounting().invocations_finished == 1
