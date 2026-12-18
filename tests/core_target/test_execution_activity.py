"""Physical producer activity follows demand rather than logical settlement."""

import json
from dataclasses import replace
from threading import Event

import pytest

from stratbox.actions.model.activity import ProgressSpec
from stratbox.core.execution.activity import ProgressReporter, _ActivityCounter
from stratbox.core.execution.contracts import ExecutionSettings
from stratbox.core.execution.runner.backends.local import LocalPythonBackend
from stratbox.core.execution.service import ExecutionService
from stratbox.sdk import ProgressGroup
from stratbox.sdk.machine import progress_view
from stratbox.shared.errors import StratboxValueError

from test_execution_backend import command_plan, scalar_reply, wait_for
from plan_helpers import authored_plan


OPTIMIZATION = ProgressSpec((('optimization', 'targets'),))


def _with_progress(plan, progress):
    task, = plan.tasks
    method = replace(task.command.method, progress=progress)
    command = replace(task.command, method=method)
    return authored_plan(replace(plan, tasks=(replace(task, command=command),)))


def test_coalescing_preserves_monotonicity_and_eta_is_scoped_to_the_current_attempt():
    state = _ActivityCounter()
    report = ProgressReporter(lambda *fields: state.report(*fields, now), OPTIMIZATION)
    now = 0

    def update(completed, *, total=100, attempt=1, phase='optimization', unit='targets'):
        return report.report(phase=phase, unit=unit, completed=completed, total=total, attempt=attempt)

    assert update(0)
    assert not update(1)
    assert not update(0)
    assert not update(True)
    assert not update(10, unit='rows')
    assert not update(101)
    for now, completed in ((1_000_000_000, 10), (2_000_000_000, 20), (3_000_000_000, 30)):
        assert update(completed)
    published = state.published
    estimate = published.row('generation', 'command.fixture', 2, now).estimate
    assert estimate.remaining_ns == 7_000_000_000 and estimate.samples == 3
    assert published.row('generation', 'command.fixture', 2, now + 6_000_000_000).estimate is None
    assert not update(50, total=80)
    assert update(0, total=None, attempt=2)
    assert not update(80, attempt=1)
    assert state.published.row('generation', 'command.fixture', 2, now).estimate is None


def test_shared_activity_survives_partial_cancellation_and_closes_at_last_consumer(monkeypatch):
    entered, finish = Event(), Event()
    reports = []

    def publish_backend(backend, method, inputs, settings, context):
        reports.append(context.progress)
        assert context.progress.report(phase='optimization', unit='targets', completed=3, total=5)
        entered.set()
        assert finish.wait(5)
        context.checkpoint()
        return method(inputs, settings, context)

    monkeypatch.setattr(LocalPythonBackend, 'execute', publish_backend)
    plan = _with_progress(command_plan(scalar_reply, reusable=True), OPTIMIZATION)
    with ExecutionService(settings=ExecutionSettings(max_workers=1, active_runs=3)) as service:
        handles = [service.submit(plan)]
        try:
            assert entered.wait(5)
            handles.extend(service.submit(plan) for _ in range(2))
            wait_for(lambda: all(handle.activity().rows for handle in handles))
            views = [handle.activity(limit=1) for handle in handles]
            assert len({view.rows[0].activity_id for view in views}) == 1
            assert all(view.rows[0].consumers == 3 for view in views)
            group = ProgressGroup()
            group.declare('b', 'Consumer B')
            group.declare('c', 'Consumer C')
            group.attach('b', handles[1])
            group.attach('c', handles[2])
            group.seal()
            report = group.progress()
            shared, = report['activity']['items']
            assert shared['external_producer']
            assert shared['producer_run_id'] == handles[0].run_id
            assert report['logical']['known'] == 2
            assert report['physical']['invocations_started'] == 0
            assert report['physical']['joined_consumers'] == 2
            assert service.activity(handles[0].run_id, offset=10**100).rows == ()
            with pytest.raises(StratboxValueError, match='sdk.page_invalid'):
                handles[0].activity(limit=201)
            assert json.loads(json.dumps(progress_view(handles[0])))['activity']['rows'][0]['total'] == 5
            for handle in handles[:-1]:
                assert handle.cancel()
            assert all(not handle.activity().rows for handle in handles[:-1])
            surviving, = handles[-1].activity().rows
            assert surviving.consumers == 1
            assert handles[-1].cancel()
            assert handles[-1].activity().rows == ()
            assert not reports[0].report(phase='optimization', unit='targets', completed=5, total=5)
        finally:
            finish.set()
        for handle in handles:
            with handle.result(5) as result:
                assert result.outcome == 'cancelled'
            final = handle.activity()
            assert final.done and final.phase == 'finished' and not final.rows


def test_completed_reuse_never_opens_a_physical_stage(monkeypatch):
    def backend_with_report(backend, method, inputs, settings, context):
        context.progress.report(phase='workbook_read', unit='sheets', completed=1, total=1)
        return method(inputs, settings, context)

    monkeypatch.setattr(LocalPythonBackend, 'execute', backend_with_report)
    plan = command_plan(scalar_reply, reusable=True)
    with ExecutionService() as service:
        with service.run(plan) as first:
            assert first.outcome == 'succeeded'
        hit = service.submit(plan)
        with hit.result(5) as result:
            assert result.outcome == 'succeeded'
            assert result.work_accounting.total.counts.cache_hits == 1
            assert not hit.activity().rows


def test_declared_progress_is_sealed_and_rejections_are_bounded(monkeypatch):
    draft = command_plan(scalar_reply)
    progress = ProgressSpec((('resolve_provinces', 'provinces'),))
    plan = _with_progress(draft, progress)
    assert plan.fingerprint != draft.fingerprint

    def report(backend, method, inputs, settings, context):
        assert context.progress.report(phase='resolve_provinces', unit='provinces', completed=0)
        assert not context.progress.report(phase='resolve_provinces', unit='regions', completed=1)
        assert not context.progress.report(phase='optimization', unit='targets', completed=1)
        assert not context.progress.report(phase='resolve_provinces', unit='provinces', completed=-1)
        return method(inputs, settings, context)

    monkeypatch.setattr(LocalPythonBackend, 'execute', report)
    with ExecutionService() as service, service.run(plan) as result:
        assert result.outcome == 'succeeded', result.diagnostics
        assert service.statistics()['activity_rejected'] == {'phase': 1, 'unit': 1, 'counter': 1}


def test_declared_progress_cannot_expand_unbounded_producer_state():
    with pytest.raises(StratboxValueError, match='method.invalid_progress'):
        ProgressSpec((('step', 'rows'), ('step', 'files')))
    with pytest.raises(StratboxValueError, match='method.invalid_progress'):
        ProgressSpec(tuple((f'phase_{i}', 'rows') for i in range(65)))
