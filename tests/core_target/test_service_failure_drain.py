"""Service shutdown drains physical work before reporting its final effect truth."""
from plan_helpers import authored_plan
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
from dataclasses import dataclass, field, replace
from pathlib import Path
import subprocess
import sys
from threading import Event
from time import monotonic, sleep

import pytest

from stratbox.actions.model import MethodRef, PortContract, ReuseContract
from stratbox.actions.plan.models import BoundCommand, CommandTask, PreparedPlan, ValueRef
from stratbox.shared.errors.failures import ExecutionFailure
from stratbox.core.execution.service import ExecutionService
from stratbox.core.execution.contracts import ExecutionSettings
from stratbox.core.execution.runner.backends.local import LocalPythonBackend
from stratbox.core.execution.state.run import RunState
from stratbox.core.storage.evidence.store import StateEvidenceStore
from stratbox.core.storage.evidence.sqlite import SQLiteStateEvidence


@dataclass
class Probe:
    entered: Event = field(default_factory=Event)
    release: Event = field(default_factory=Event)
    worker_close_returned: Event = field(default_factory=Event)
    calls: list = field(default_factory=list)
    blocked_starts: int = 0


PROBE = Probe()


@pytest.fixture(autouse=True)
def fresh_probe():
    global PROBE
    PROBE = Probe()
    yield
    PROBE.release.set()


@pytest.fixture
def backend_entered(monkeypatch):
    entered = Event()
    execute = LocalPythonBackend.execute

    def observe(backend, method, inputs, settings, context):
        entered.set()
        return execute(backend, method, inputs, settings, context)

    monkeypatch.setattr(LocalPythonBackend, 'execute', observe)
    return entered


def echo(inputs, settings, context):
    PROBE.calls.append(("echo", inputs["value"]))
    return {"value": inputs["value"]}


def blocked(inputs, settings, context):
    PROBE.blocked_starts += 1
    PROBE.entered.set()
    assert PROBE.release.wait(2), "test.release_timeout"
    return {"value": inputs["value"]}


def write_after_release(inputs, settings, context):
    def action():
        PROBE.entered.set()
        assert PROBE.release.wait(2), "test.release_timeout"
        PROBE.calls.append(("committed", inputs["value"]))
        if settings.get("lose_acknowledgement"):
            raise OSError("Acknowledgement was lost after physical mutation")
        return "stored"
    context.effect("storage.write", "blocked-write", action, resource="fixture.file")
    return {"value": inputs["value"]}


def close_from_worker(inputs, settings, context):
    PROBE.close_service(wait=True)
    PROBE.worker_close_returned.set()
    return {"value": inputs["value"]}


def command(method="echo", *, effects=(), settings=None):
    return BoundCommand("command.test.drain." + method, MethodRef(__name__ + ":" + method),
        settings or {}, {"value": PortContract("number", int)},
        {"value": PortContract("number", int)}, resources={"cpu": 1},
        effects=frozenset(effects), reuse=ReuseContract(shareable=False, completed=False))


def plan(*tasks):
    return authored_plan(PreparedPlan("service.drain.regression", tuple(tasks), (),
        {"value": ValueRef(tasks[-1].task_id)}, "service.drain.regression", "test-build"))


def one(name="work", value=1):
    return plan(CommandTask(name, command(), {"value": value}))


def eventually(predicate, timeout=1):
    deadline = monotonic() + timeout
    while monotonic() < deadline:
        if predicate():
            return
        sleep(.002)
    assert predicate()


def stop(service):
    """Every test releases fixture IO before waiting for service termination."""
    PROBE.release.set()
    service.close(wait=False)
    assert service.wait_closed(2), "test.service_did_not_close"


def test_idle_service_closes_idempotently_and_rejects_new_admission():
    journal = StateEvidenceStore.memory()
    service = ExecutionService(store=journal)
    try:
        assert service.state == "running"
        service.close(wait=False)
        assert service.wait_closed(1)
        assert service.state == "closed"
        before = journal.journal.read()
        with pytest.raises(ExecutionFailure, match="service_closed"):
            service.submit(one())
        assert journal.journal.read() == before
        service.close(wait=False)
        service.close(wait=True)
        assert service.state == "closed"
    finally:
        stop(service)


def test_wait_closed_includes_resource_cleanup_outside_the_coordinator_lock(monkeypatch):
    service = ExecutionService()
    entered, release = Event(), Event()
    cleanup = service.staging.close

    def blocked_cleanup():
        entered.set()
        assert release.wait(2)
        cleanup()

    monkeypatch.setattr(service.staging, 'close', blocked_cleanup)
    with ThreadPoolExecutor(max_workers=1) as pool:
        try:
            service.close(wait=False)
            assert entered.wait(1)
            assert pool.submit(lambda: service.state).result(1) == 'draining'
            assert not service.wait_closed(.01)
            with pytest.raises(ExecutionFailure, match='service_closed'):
                service.resolve_provider('secrets')
        finally:
            release.set()
            stop(service)
    with pytest.raises(Exception, match='closed'):
        service.journal.append(kind='test.closed', run_id='closed')


def test_factory_can_request_close_while_host_holds_a_resource_lease(monkeypatch):
    marker = object()
    service = ExecutionService(providers={'test': marker})
    resolve = service._activation.resolve

    def close_from_factory(role):
        service.close(wait=True)
        with pytest.raises(ExecutionFailure, match='reentrant_wait'):
            service.wait_closed(.1)
        assert service.state == 'draining'
        return resolve(role)

    monkeypatch.setattr(service._activation, 'resolve', close_from_factory)
    try:
        assert service.resolve_provider('test') is marker
        assert service.wait_closed(1)
    finally:
        stop(service)


def test_cleanup_failure_records_bounded_diagnostic_and_closes_other_resources(monkeypatch):
    service = ExecutionService()
    cleanup = service.staging.close

    def failed_cleanup():
        cleanup()
        raise OSError('private resource details')

    monkeypatch.setattr(service.staging, 'close', failed_cleanup)
    service.close()
    assert service.wait_closed(1) and service.state == 'failed'
    assert service.failure.code == 'execution.cleanup_failed'
    assert service.cleanup_failures == (service.failure,)
    assert 'private resource details' not in repr(service.cleanup_failures)
    with pytest.raises(Exception, match='closed'):
        service.journal.append(kind='test.closed', run_id='closed')


def test_admission_pause_keeps_its_administrative_cut_live_during_close():
    service = ExecutionService()
    try:
        with service.admission_pause():
            service.close(wait=True)
            assert service.state == 'draining'
            assert service.journal.checkpoint().tail == 0
        assert service.wait_closed(1)
        assert service.state == 'closed'
    finally:
        stop(service)


def test_nonblocking_close_drains_an_accepted_dependency_chain():
    first = CommandTask("first", command("blocked"), {"value": 7})
    second = CommandTask("second", command(), {"value": ValueRef("first")}, ("first",))
    service = ExecutionService(settings=ExecutionSettings(max_workers=1))
    try:
        handle = service.submit(plan(first, second))
        assert PROBE.entered.wait(1)
        service.close(wait=False)
        assert service.state == "draining"
        assert not service.wait_closed(.02)
        assert not handle.done()
        with pytest.raises(ExecutionFailure, match="service_closed"):
            service.submit(one("late"))
        # Repeated close does not shut the executor down ahead of the dependency.
        service.close(wait=False)
        PROBE.release.set()
        result = handle.result(2)
        assert result.outcome == "succeeded", result.diagnostics
        assert result.output() == 7
        assert PROBE.calls == [("echo", 7)]
        assert service.wait_closed(1) and service.state == "closed"
        assert handle.snapshot()["tasks"] == {"first": "succeeded", "second": "succeeded"}
    finally:
        stop(service)


def exercise_worker_close():
    """Run in a subprocess so a regressed self-join cannot strand pytest itself."""
    service = ExecutionService(settings=ExecutionSettings(max_workers=1))
    PROBE.close_service = service.close
    try:
        first = CommandTask("close", command("close_from_worker"), {"value": 11})
        second = CommandTask("dependent", command(), {"value": ValueRef("close")}, ("close",))
        result = service.submit(plan(first, second)).result(2)
        assert PROBE.worker_close_returned.is_set()
        assert result.outcome == "succeeded", result.diagnostics
        assert result.output() == 11
        assert PROBE.calls == [("echo", 11)]
        assert service.wait_closed(1) and service.state == "closed"
    finally:
        service.close(wait=False)


def test_close_wait_from_a_worker_requests_drain_without_self_deadlock():
    code = ("import sys; sys.path.insert(0, " + repr(str(Path(__file__).parent)) + "); "
        "from test_service_failure_drain import exercise_worker_close; exercise_worker_close()")
    completed = subprocess.run([sys.executable, "-c", code], capture_output=True,
        text=True, timeout=3)
    assert completed.returncode == 0, completed.stdout + completed.stderr


class FailingStartJournal(SQLiteStateEvidence):
    fail_next_start = False

    def append(self, **kwargs):
        if kwargs["kind"] == "run.started" and self.fail_next_start:
            self.fail_next_start = False
            raise RuntimeError("Injected coordinator journal failure")
        return super().append(**kwargs)


@pytest.mark.parametrize("lose_acknowledgement", [False, True])
@pytest.mark.parametrize("failure_source", ["journal", "readiness"])
def test_failure_rejects_new_work_but_waits_for_physical_mutation_truth(
        monkeypatch, lose_acknowledgement, failure_source):
    journal = StateEvidenceStore(FailingStartJournal(None, capacity=10000, minimum_free_bytes=0))
    service = ExecutionService(settings=ExecutionSettings(max_workers=2), store=journal)
    try:
        writer = command("write_after_release", effects=("storage.write",),
            settings={"lose_acknowledgement": lose_acknowledgement})
        writing = service.submit(plan(CommandTask("write", writer, {"value": 23})))
        assert PROBE.entered.wait(1)
        if failure_source == "journal":
            journal._backend.fail_next_start = True
        else:
            ready = service._coordinator.graph.ready
            def failed_ready(run, task):
                if task.spec.task_id == "coordinator-fault":
                    raise RuntimeError("Injected coordinator readiness failure")
                return ready(run, task)
            monkeypatch.setattr(service._coordinator.graph, "ready", failed_ready)
        failing = service.submit(one("coordinator-fault"))
        eventually(lambda: service.state == "failed")
        assert service.failure is not None
        assert not writing.done(), "Physical work was finalized before its acknowledgement"
        assert not service.wait_closed(.02)
        before = journal.journal.read()
        with pytest.raises(ExecutionFailure, match="service_failed"):
            service.submit(one("rejected-after-failure"))
        assert journal.journal.read() == before
        service.close(wait=False)
        service.close(wait=False)
        assert service.state == "failed"
        PROBE.release.set()
        result = writing.result(2)
        expected = "unknown" if lose_acknowledgement else "failed"
        assert result.outcome == expected, result.diagnostics
        assert not result.outputs
        receipt = result.effects["blocked-write"]
        assert receipt.status == ("unknown" if lose_acknowledgement else "confirmed")
        assert service.lookup_effect(receipt.effect_id) == receipt
        assert PROBE.calls == [("committed", 23)]
        assert failing.result(2).outcome == "failed"
        assert service.wait_closed(1) and service.state == "failed"
        # Resource occupancy is an internal invariant after every physical future settles.
        assert all(amount == 0 for amount in service._coordinator.scheduler.used.values())
        assert all(state not in {"pending", "running", "waiting_shared", "expanding"}
            for state in writing.snapshot()["tasks"].values())
        service.close(wait=True)
    finally:
        stop(service)


def test_failure_before_dispatch_is_structured_and_admission_stays_closed(backend_entered):
    journal = StateEvidenceStore(FailingStartJournal(None, capacity=10000, minimum_free_bytes=0))
    journal._backend.fail_next_start = True
    service = ExecutionService(store=journal)
    try:
        result = service.submit(one()).result(2)
        assert result.outcome == "failed" and not result.effects
        assert not PROBE.calls
        assert not backend_entered.is_set()
        assert service.wait_closed(1) and service.state == "failed"
        assert "execution.coordinator_failed" in result.diagnostic_codes
        with pytest.raises(ExecutionFailure, match="service_failed"):
            service.submit(one("after-failure"))
    finally:
        stop(service)


@pytest.mark.parametrize("failure_point", ["submit", "handoff_refused", "handoff_interrupted"])
def test_failed_physical_dispatch_closes_the_confirmed_attempt(monkeypatch, failure_point, backend_entered):
    worker_entered, release_worker = Event(), Event()
    journal = StateEvidenceStore.memory()
    service = ExecutionService(settings=ExecutionSettings(max_workers=1), store=journal)
    staging_directory = service.staging.directory
    scheduler = service._coordinator.scheduler
    submit = scheduler.submit
    submitted = []

    def fail_or_delay_submit(phase, claims, operation, *args):
        if phase in {"input_preparation", "acceptance"}:
            return submit(phase, claims, operation, *args)
        if failure_point == "submit":
            raise RuntimeError("Injected physical submit failure")

        def delayed_worker(*worker_args):
            worker_entered.set()
            assert release_worker.wait(5)
            return operation(*worker_args)

        future = submit(phase, claims, delayed_worker, *args)
        submitted.append(future)
        return future

    monkeypatch.setattr(scheduler, "submit", fail_or_delay_submit)
    if failure_point == "handoff_refused":
        monkeypatch.setattr(RunState, "start_work", lambda *args, **kwargs: False)
    elif failure_point == "handoff_interrupted":
        start_work = RunState.start_work

        def interrupted_start(run, *args, **kwargs):
            assert start_work(run, *args, **kwargs)
            raise RuntimeError("Injected interruption after logical start")

        monkeypatch.setattr(RunState, "start_work", interrupted_start)
    try:
        handle = service.submit(one())
        if failure_point != "submit":
            assert worker_entered.wait(2)
            eventually(lambda: service.state == "failed")
            assert service.statistics()["active_physical_work"] == 1
            assert service.statistics()["resource_claims"]["worker"] == 1
            assert service.value_statistics()["working_bytes"] > 0
            assert staging_directory.exists()
            assert not handle.done() and not service.wait_closed(.02)
            release_worker.set()

        with handle.result(2) as result:
            assert result.outcome == "failed" and not result.outputs
            assert not PROBE.calls
            assert not backend_entered.is_set()
            facts = service.journal.read(run_id=handle.run_id)
            started, = (fact for fact in facts if fact.kind == "work.started")
            finished, = (fact for fact in facts if fact.kind == "work.finished")
            assert (finished.physical_work_id, finished.attempt_id) == (
                started.physical_work_id, started.attempt_id)
            expected = "blocked" if failure_point == "handoff_refused" else "failed"
            assert finished.data["outcome"] == expected
            assert finished.data["physical_outcome"] is None
            assert not any(fact.kind == "acceptance.committed" for fact in facts)

        if failure_point == "submit":
            assert service.state == "running"
            monkeypatch.setattr(scheduler, "submit", submit)
            with service.run(one("after-submit-refusal"), timeout=2) as result:
                assert result.outcome == "succeeded", result.diagnostics
                assert backend_entered.is_set()
        else:
            assert service.wait_closed(2) and service.state == "failed"
            future, = submitted
            assert future.done()
            assert not staging_directory.exists()
        statistics = service.statistics()
        assert statistics["active_physical_work"] == 0
        assert not any(statistics["resource_claims"].values())
        values = service.value_statistics()
        assert values["working_bytes"] == values["resident_bytes"] == 0
    finally:
        release_worker.set()
        try:
            stop(service)
        finally:
            journal.close()


def test_async_cancel_keeps_the_worker_owned_until_noncooperative_work_returns():
    first = CommandTask("blocked", command("blocked"), {"value": 31})
    second = CommandTask("never-started", command(), {"value": ValueRef("blocked")}, ("blocked",))
    service = ExecutionService(settings=ExecutionSettings(max_workers=1))
    try:
        handle = service.submit(plan(first, second))
        assert PROBE.entered.wait(1)
        service.close(wait=False, cancel=True)
        assert service.state == "draining" and not service.wait_closed(.02)
        assert not handle.done()
        PROBE.release.set()
        result = handle.result(2)
        assert result.outcome == "cancelled", result.diagnostics
        assert not PROBE.calls and not result.effects
        assert service.wait_closed(1) and service.state == "closed"
        assert all(amount == 0 for amount in service._coordinator.scheduler.used.values())
    finally:
        stop(service)


def test_failed_service_preserves_a_previously_completed_result_owner():
    journal = StateEvidenceStore(FailingStartJournal(None, capacity=10000, minimum_free_bytes=0))
    service = ExecutionService(store=journal)
    try:
        completed = service.run(one("completed", 41))
        assert completed.outcome == "succeeded" and completed.output() == 41
        journal._backend.fail_next_start = True
        failed = service.submit(one("fault")).result(2)
        assert failed.outcome == "failed"
        assert service.wait_closed(1) and service.state == "failed"
        assert completed.outcome == "succeeded" and completed.output() == 41
        completed.close()
        assert not completed.outputs
    finally:
        stop(service)


@pytest.mark.parametrize(('lost_response', 'cleanup_error'), ((True, False), (True, True), (False, True)))
def test_terminal_cleanup_preserves_acceptance_truth(lost_response, cleanup_error):
    class InterruptedJournal(SQLiteStateEvidence):
        commit_id = None
        committed_fact = None
        release_failed = False

        def commit_acceptance(self, **record):
            fact = super().commit_acceptance(**record)
            self.commit_id = record['commit_id']
            self.committed_fact = fact
            if lost_response:
                raise OSError('Acceptance response was lost')
            return fact

        def resolve_commit(self, commit_id, **expected):
            if lost_response and commit_id == self.commit_id:
                raise OSError('Acceptance resolution is unavailable')
            return super().resolve_commit(commit_id, **expected)

        def release_work(self, lease_id):
            if cleanup_error and self.commit_id and not lease_id.startswith('plan:') and not self.release_failed:
                self.release_failed = True
                raise OSError('Completion lease release is unavailable')
            return super().release_work(lease_id)

    journal = StateEvidenceStore(InterruptedJournal(None, capacity=10000, minimum_free_bytes=0))
    with ExecutionService(store=journal) as service:
        handle = service.submit(one())
        with handle.result(3) as result:
            assert result.outcome == ('unknown' if lost_response else 'failed')
            assert not result.outputs and not result.accepted_uses
            if lost_response:
                assert 'acceptance.commit_unknown' in result.diagnostic_codes
            task_outcome = 'unknown' if lost_response else 'succeeded'
            assert handle.snapshot()['tasks'] == {'work': task_outcome}
            counts = handle.workload_snapshot()
            assert counts.phase == 'finished' and counts.run_outcome == result.outcome
            assert counts.workload.settled == counts.workload.registered_commands == 1
            assert getattr(counts.workload.outcomes, task_outcome) == 1
            assert journal._backend.release_failed == cleanup_error
            facts = journal.journal.read(run_id=handle.run_id)
            group, = (fact for fact in facts if fact.kind == 'acceptance.committed')
            assert SQLiteStateEvidence.resolve_commit(journal._backend, journal._backend.commit_id) == group == journal._backend.committed_fact
            member, = journal.evidence.acceptance_records(group)
            assert member['output_name'] == 'value'
            assert sum(fact.kind == 'work.started' for fact in facts) == 1
            terminal, = (fact for fact in facts if fact.kind == 'work.finished')
            assert terminal.data['outcome'] == task_outcome
        assert not any(service.statistics()['resource_claims'].values())
        values = service.value_statistics()
        assert values['working_bytes'] == values['resident_bytes'] == 0
        assert journal.usage()['reserved_accepted_uses'] == 0


def test_unverifiable_sqlite_acceptance_settles_without_observation(tmp_path, monkeypatch):
    directory = tmp_path / 'journal'
    offered = []
    with StateEvidenceStore.open(directory) as journal, ExecutionService(store=journal, observer=lambda fact: None) as service:
        transaction, commit = journal._backend.ledger.transaction, journal._backend.commit_acceptance
        candidate = {}

        @contextmanager
        def lose_response():
            with transaction() as connection:
                yield connection
            raise OSError('Acceptance response was lost after COMMIT')

        def marker_unavailable(*args):
            raise OSError('Acceptance marker could not be verified')

        def interrupted_commit(**record):
            candidate.update(record)
            with monkeypatch.context() as fault:
                fault.setattr(journal._backend.ledger, 'transaction', lose_response)
                fault.setattr(journal._backend, '_read_acceptance_cut', marker_unavailable)
                return commit(**record)

        monkeypatch.setattr(journal._backend, 'commit_acceptance', interrupted_commit)
        dispatcher = service._coordinator._observer_dispatcher
        offer = dispatcher.offer

        def track_offer(fact, **kwargs):
            offered.append(fact.kind)
            return offer(fact, **kwargs)

        monkeypatch.setattr(dispatcher, 'offer', track_offer)
        handle = service.submit(one())
        with handle.result(3) as result:
            assert result.outcome == 'unknown'
            assert 'acceptance.commit_unknown' in result.diagnostic_codes
            assert not result.outputs and not result.accepted_uses
            terminal = handle.progress(group_by='command')
            assert terminal.finalization_status == 'finished' and terminal.run_outcome == 'unknown'
            assert terminal.total.settled_fraction == 1 and terminal.total.succeeded_fraction == 0
            assert terminal.rows[0].counts.workload.outcomes.unknown == 1
        assert offered and 'acceptance.committed' not in offered
        assert len(PROBE.calls) == 1

    commit_id = candidate.pop('commit_id')
    candidate.pop('reservation_id')
    with StateEvidenceStore.open(directory) as reopened:
        fact = reopened.acceptance.resolve_commit(commit_id, **candidate)
        assert fact.kind == 'acceptance.committed'
        assert reopened.journal.read_page(after=fact.sequence - 1).facts == (fact,)
        reopened.validate_integrity()
    assert handle.progress(group_by='command') == terminal


def test_failure_drains_a_shared_physical_future_and_releases_its_claim_once(monkeypatch):
    service = ExecutionService(settings=ExecutionSettings(max_workers=1))
    try:
        blocked = command("blocked")
        shared = replace(blocked, method=replace(blocked.method, work_dependencies=()),
            reuse=ReuseContract.deterministic_work())
        shared_plan = plan(CommandTask("shared", shared, {"value": 53}))
        first = service.submit(shared_plan)
        assert PROBE.entered.wait(1)
        second = service.submit(shared_plan)
        eventually(lambda: any(fact.kind == "work.joined" and fact.run_id == second.run_id
            for fact in service.journal.read()))
        ready = service._coordinator.graph.ready
        def failed_ready(run, task):
            if task.spec.task_id == "coordinator-fault":
                raise RuntimeError("Injected coordinator readiness failure")
            return ready(run, task)
        monkeypatch.setattr(service._coordinator.graph, "ready", failed_ready)
        failing = service.submit(one("coordinator-fault"))
        eventually(lambda: service.state == "failed")
        assert not first.done() and not second.done()
        PROBE.release.set()
        assert first.result(2).outcome == second.result(2).outcome == "failed"
        assert failing.result(2).outcome == "failed"
        assert service.wait_closed(1) and PROBE.blocked_starts == 1
        assert all(amount == 0 for amount in service._coordinator.scheduler.used.values())
    finally:
        stop(service)


def test_emergency_drain_settles_input_preparation_when_required_publication_is_unavailable(monkeypatch):
    class FailedDiagnosticJournal(SQLiteStateEvidence):
        def append(self, **kwargs):
            if kwargs['kind'] == 'diagnostic.emitted':
                raise OSError('Injected diagnostic publication failure')
            return super().append(**kwargs)

    service = ExecutionService(settings=ExecutionSettings(max_workers=1), store=StateEvidenceStore(FailedDiagnosticJournal(None, capacity=10000, minimum_free_bytes=0)))
    ready = service._coordinator.graph.ready

    def failed_preparation(run, task, inputs, parameters):
        PROBE.entered.set()
        assert PROBE.release.wait(2), 'test.release_timeout'
        raise ValueError('Injected input preparation failure')

    def failed_ready(run, task):
        if task.spec.task_id == 'coordinator-fault':
            raise RuntimeError('Injected coordinator readiness failure')
        return ready(run, task)

    # Exercise the real preparation worker lane before any physical command starts.
    monkeypatch.setattr(service._coordinator._values, 'described', lambda value: False)
    monkeypatch.setattr(service._coordinator.runner, 'prepare_inputs', failed_preparation)
    monkeypatch.setattr(service._coordinator.graph, 'ready', failed_ready)
    try:
        preparing = service.submit(one('preparing'))
        assert PROBE.entered.wait(1)
        before = preparing.workload_snapshot()
        assert before.workload.active == 1 and before.workload.settled == 0
        failing = service.submit(one('coordinator-fault'))
        with failing.result(2) as result:
            assert result.outcome == 'failed'
        assert not preparing.done()
        PROBE.release.set()
        with preparing.result(2) as result:
            assert result.outcome == 'failed'
            assert 'execution.coordinator_failed' in result.diagnostic_codes
            assert any(item.location.stage == 'drain' for item in result.diagnostics)
            assert not result.effects and not result.outputs
            counts = preparing.workload_snapshot()
            assert counts.phase == 'finished' and counts.run_outcome == 'failed'
            assert counts.workload.active == 0
            assert counts.workload.outcomes.failed == counts.workload.settled == counts.workload.registered_commands == 1
        assert service.wait_closed(1) and service.state == 'failed'
        assert all(amount == 0 for amount in service._coordinator.scheduler.used.values())
        assert not PROBE.calls
    finally:
        stop(service)
