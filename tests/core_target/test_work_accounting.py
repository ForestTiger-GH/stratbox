"""Numeric work intervals and detached, bounded reads through the public routes."""

from types import SimpleNamespace

import pytest

from stratbox.core.execution.coordinator.engine import Coordinator
from stratbox.core.execution.state.run import RunState
from stratbox.core.execution.state.task import TaskState
from stratbox.core.execution.state.work_accounting import _CapturedWorkAccounting, _WorkAccountingIndex
from stratbox.core.execution.state.workload import _WorkloadIndex
from stratbox.core.execution.work_accounting import WorkPhaseTotals
from stratbox.shared.errors import StratboxValueError

from test_execution_workload import WAIT, box_for, command


def test_closed_intervals_use_integer_totals_and_keep_earlier_captures_detached():
    state, index = _WorkloadIndex(), _WorkAccountingIndex(20)

    def capture(now_ns):
        return index.capture(
            state, run_id='fixture', state_revision=3, phase='active', run_outcome=None,
            cancel_requested=False, now_ns=now_ns, group_by=None, key=None, offset=0, limit=1,
        )

    empty = capture(20).project()
    assert empty.elapsed_ns == empty.revision == 0
    assert empty.total.counts.logical_commands_registered == 0
    assert empty.total.counts.avoided_fraction is None
    assert empty.total.phases.waiting == WorkPhaseTotals()

    blocking = index.begin('waiting', 'run_slot', 21)
    live = capture(22)
    again = capture(23)
    assert live.revision == again.revision == 1
    assert live.elapsed_ns == 2 and again.elapsed_ns == 3

    assert index.close(blocking, 31)
    assert not index.close(blocking, 38)
    index.record_timing('waiting', 'claims', 0)
    index.freeze(39)
    end = capture(None).project()
    assert end.elapsed_ns == 19 and end.revision == 3
    assert end.total.phases.waiting == WorkPhaseTotals(samples=2, sum_ns=10, max_ns=10)
    assert {detail.kind: detail.totals for detail in end.total.details} == {
        'run_slot': WorkPhaseTotals(samples=1, sum_ns=10, max_ns=10),
        'claims': WorkPhaseTotals(samples=1, sum_ns=0, max_ns=0),
    }
    assert live.project().total.phases.waiting == WorkPhaseTotals(active=1)


def test_invalid_accounting_page_is_rejected_before_taking_the_condition():
    class UnavailableCondition:
        def __enter__(self):
            pytest.fail('Request validation tried to acquire the coordinator condition')

    coordinator = SimpleNamespace(_condition=UnavailableCondition())
    with pytest.raises(StratboxValueError):
        Coordinator.work_accounting(coordinator, 'missing', limit=201)
    with pytest.raises(ValueError, match='key must be a string in a selected grouping'):
        Coordinator._run_work_accounting(coordinator, None, key='root')


def test_accounting_queries_capture_only_the_index_and_project_after_unlock(monkeypatch):
    def forbidden(*args, **kwargs):
        pytest.fail('A numeric accounting read accessed the full runtime or storage')

    class UnavailableRegistry:
        __getattribute__ = __getitem__ = __iter__ = __len__ = __bool__ = forbidden

    work = command()
    with box_for(work) as box:
        handle = box.submit(work.id, inputs={'value': 11})
        with handle.result(WAIT) as result:
            assert result.outcome == 'succeeded', result.diagnostics
            coordinator = box.session._coordinator
            run = coordinator._runs[handle.run_id]
            expected = handle.work_accounting(group_by='scope')
            capture = RunState.capture_work_accounting
            project = _CapturedWorkAccounting.project
            projected = []

            def capture_locked(self, *args):
                assert coordinator._condition._is_owned()
                return capture(self, *args)

            def project_unlocked(captured):
                assert not coordinator._condition._is_owned()
                projected.append(captured.revision)
                return project(captured)

            with monkeypatch.context() as patch:
                patch.setattr(RunState, 'capture_work_accounting', capture_locked)
                patch.setattr(_CapturedWorkAccounting, 'project', project_unlocked)
                patch.setattr(RunState, 'snapshot', forbidden)
                patch.setattr(TaskState, '_snapshot', forbidden)
                for name in ('_tasks', '_tasks_view', '_scopes', '_scopes_view', '_extra_scopes'):
                    patch.setattr(run, name, UnavailableRegistry())
                patch.setattr(box.session.store._backend, 'read', forbidden)
                assert handle.work_accounting(group_by='scope') == expected
                assert box.session.work_accounting(handle.run_id, group_by='scope') == expected
            assert projected == [expected.revision, expected.revision]
