"""Physical work reuse preserves each consumer's own canonical knowledge cut."""
from dataclasses import replace
from threading import Event, Thread
from time import monotonic, sleep

from stratbox.actions.model import MethodRef, PortContract, ReuseContract
from stratbox.actions.plan.models import CommandTask, ValueRef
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
