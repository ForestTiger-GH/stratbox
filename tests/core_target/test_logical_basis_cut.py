"""Physical work reuse preserves each consumer's own canonical knowledge cut."""
from dataclasses import replace
from threading import Event, Thread
from time import monotonic, sleep

from stratbox.actions.model import MethodRef, PortContract, ReuseContract
from stratbox.actions.plan.models import CommandTask, ValueRef
from stratbox.core.execution.contracts import ExecutionSettings
from stratbox.core.execution.coordinator.synchronization import outside
from stratbox.core.execution.service import ExecutionService
from stratbox.shared.data.lifecycle import KnowledgeCut
from tests.core_target.test_logical_acceptance import command, plan


ENTERED, RELEASE = Event(), Event()


def held_value(inputs, settings, context):
    ENTERED.set()
    assert RELEASE.wait(10)
    return {'value': inputs['value']}


def _record(service, result):
    record = service.evidence.accepted_record(result.accepted_use())
    assert record['basis_complete'] is True
    assert isinstance(record['basis_cut'], KnowledgeCut)
    assert record['basis_cut'].stream_id == service.journal.stream_id
    return record


def test_completed_reuse_captures_the_new_logical_consumers_cut():
    echo = command('echo', inputs={'value': PortContract('integer', int)})
    work = replace(echo, method=replace(echo.method, work_dependencies=()),
        reuse=ReuseContract.deterministic_work(completed=True))
    prepared = plan((CommandTask('value', work, {'value': 1}),), {'value': ValueRef('value')})
    with ExecutionService() as service:
        with service.run(prepared) as first:
            assert first.outcome == 'succeeded', first.diagnostics
            original = _record(service, first)
            before_reuse = service.evidence.knowledge_cut()
            with service.run(prepared) as second:
                assert second.outcome == 'succeeded', second.diagnostics
                reused = _record(service, second)
                assert second.accepted_use() != first.accepted_use()
                assert reused['basis_cut'].sequence >= before_reuse.sequence
                assert reused['basis_cut'].sequence > original['basis_cut'].sequence
                facts = service.journal.read()
                assert sum(fact.kind == 'work.started' for fact in facts) == 1
                assert sum(fact.kind == 'work.reused' for fact in facts) == 1


def test_inflight_join_captures_its_cut_without_constructing_a_handler_context():
    ENTERED.clear()
    RELEASE.clear()
    work = replace(command('echo', inputs={'value': PortContract('integer', int)}),
        method=MethodRef(__name__ + ':held_value', work_dependencies=()), reuse=ReuseContract.deterministic_work())
    prepared = plan((CommandTask('value', work, {'value': 1}),), {'value': ValueRef('value')})
    with ExecutionService() as service:
        try:
            first = service.submit(prepared)
            assert ENTERED.wait(5)
            before_join = service.evidence.knowledge_cut()
            joined = service.submit(prepared)
            deadline = monotonic() + 5
            while joined.snapshot()['tasks']['value'] != 'waiting_shared' and monotonic() < deadline:
                sleep(.01)
            assert joined.snapshot()['tasks']['value'] == 'waiting_shared'
        finally:
            RELEASE.set()
        with first.result(5) as first_result, joined.result(5) as joined_result:
            assert first_result.outcome == joined_result.outcome == 'succeeded'
            original, consumer = _record(service, first_result), _record(service, joined_result)
            assert consumer['basis_cut'].sequence >= before_join.sequence
            assert consumer['basis_cut'].sequence > original['basis_cut'].sequence
            facts = service.journal.read()
            assert sum(fact.kind == 'work.started' for fact in facts) == 1
            assert sum(fact.kind == 'work.joined' for fact in facts) == 1


def test_delayed_cut_read_leaves_cancellation_responsive_and_never_starts_work():
    from stratbox.core.storage.evidence.sqlite import SQLiteStateEvidence
    from stratbox.core.storage.evidence.store import StateEvidenceStore
    entered, release = Event(), Event()

    class DelayedCut(SQLiteStateEvidence):
        def knowledge_cut(self):
            entered.set()
            assert release.wait(10)
            return super().knowledge_cut()

    journal = StateEvidenceStore(DelayedCut(None, capacity=10000, minimum_free_bytes=0))
    work = command('echo', inputs={'value': PortContract('integer', int)})
    prepared = plan((CommandTask('value', work, {'value': 1}),), {'value': ValueRef('value')})
    with ExecutionService(store=journal) as service:
        handle = service.submit(prepared)
        done, accepted = Event(), []
        cancellation = None
        def cancel():
            accepted.append(handle.cancel())
            done.set()
        try:
            assert entered.wait(5)
            cancellation = Thread(target=cancel, daemon=True)
            cancellation.start()
            assert done.wait(3), 'Canonical cut read holds the coordinator condition'
            assert accepted == [True]
        finally:
            release.set()
        if cancellation is not None:
            cancellation.join(5)
        with handle.result(5) as result:
            assert result.outcome == 'cancelled'
        assert not any(fact.kind == 'work.started' for fact in journal.journal.read())


def test_waiting_for_worker_claims_does_not_read_an_admission_cut(monkeypatch):
    ENTERED.clear()
    RELEASE.clear()
    held = replace(command('held', inputs={'value': PortContract('integer', int)}),
        method=MethodRef(__name__ + ':held_value'))
    echo = command('echo', inputs={'value': PortContract('integer', int)})
    first_plan = plan((CommandTask('held', held, {'value': 1}),), {'value': ValueRef('held')})
    next_plan = plan((CommandTask('echo', echo, {'value': 2}),), {'value': ValueRef('echo')})
    with ExecutionService(settings=ExecutionSettings(max_workers=1, active_runs=2)) as service:
        coordinator = service._coordinator
        admission = coordinator.input_reliance_admission
        admit = admission.admit
        wait_for_claims = coordinator._wait_for_work_claims
        cuts = []
        probes = []
        waiting = Event()

        def capture_cut(reliance):
            cut = admit(reliance)
            cuts.append(cut)
            return cut

        def observe_wait(run, task):
            wait_for_claims(run, task)
            probes.append(task.wait_ticket)
            if len(probes) == 3:
                waiting.set()

        monkeypatch.setattr(admission, 'admit', capture_cut)
        monkeypatch.setattr(coordinator, '_wait_for_work_claims', observe_wait)
        try:
            first = service.submit(first_plan)
            assert ENTERED.wait(5)
            waiting_run = service.submit(next_plan)
            assert waiting.wait(5)
            assert len(cuts) == 1
            assert len(set(probes)) == 1 and probes[0] is not None
        finally:
            RELEASE.set()
        with first.result(5) as first_result, waiting_run.result(5) as next_result:
            assert first_result.outcome == next_result.outcome == 'succeeded'
            assert [_record(service, result)['basis_cut'] for result in (first_result, next_result)] == cuts


def test_raced_join_retries_admission_and_reuses_the_completed_result(monkeypatch):
    ENTERED.clear()
    RELEASE.clear()
    shared = replace(command('echo', inputs={'value': PortContract('integer', int)}),
        method=MethodRef(__name__ + ':held_value', work_dependencies=()),
        reuse=ReuseContract.deterministic_work(completed=True))
    prepared = plan((CommandTask('value', shared, {'value': 1}),), {'value': ValueRef('value')})
    with ExecutionService(settings=ExecutionSettings(max_workers=1, active_runs=2)) as service:
        coordinator = service._coordinator
        admission = coordinator.input_reliance_admission
        admit = admission.admit
        lookup = coordinator.work.join_target
        cuts = []
        raced = Event()

        def capture_cut(reliance):
            cut = admit(reliance)
            cuts.append(cut)
            return cut

        def finish_after_lookup(key):
            target = lookup(key)
            if target is not None:
                with outside(coordinator._condition):
                    RELEASE.set()
                    target[1].result(5)
                raced.set()
            return target

        monkeypatch.setattr(admission, 'admit', capture_cut)
        monkeypatch.setattr(coordinator.work, 'join_target', finish_after_lookup)
        try:
            producer = service.submit(prepared)
            assert ENTERED.wait(5)
            follower = service.submit(prepared)
            assert raced.wait(5)
        finally:
            RELEASE.set()
        with producer.result(5) as first, follower.result(5) as second:
            assert first.outcome == second.outcome == 'succeeded'
            assert second.work_accounting.total.counts.joined_consumers == 0
            assert second.work_accounting.total.counts.cache_hits == 1
            assert len(cuts) == 3
            assert _record(service, first)['basis_cut'] == cuts[0]
            assert _record(service, second)['basis_cut'] == cuts[2]
            assert cuts[2].sequence > cuts[1].sequence
