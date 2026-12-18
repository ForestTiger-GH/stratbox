"""Public progress snapshots and a caller-owned notebook output area."""

from dataclasses import FrozenInstanceError, astuple, replace
import json
import re
import sys
from threading import Event
from types import ModuleType, SimpleNamespace

import pytest

from stratbox.actions.catalog import ActionCatalog
from stratbox.actions.catalog.domains import DomainCatalog
from stratbox.actions.model import CommandDefinition, MethodRef, PortContract
from stratbox.core.execution import ProgressCounts, ProgressRow, ProgressSnapshot, RunHandle
from stratbox.core.execution.progress import project_progress
from stratbox.core.execution.state.snapshots import (
    CommandOutcomes, CommandWorkload, ExpansionWorkload, ProgressInput,
    WorkloadGroupSnapshot, WorkloadSnapshot,
)
from stratbox.sdk import StrategyBox, format_progress, notebook
from stratbox.sdk import ProgressCounts as SDKProgressCounts
from stratbox.sdk import ProgressRow as SDKProgressRow
from stratbox.sdk import ProgressSnapshot as SDKProgressSnapshot


_COMMAND_GATES = None


def echo(inputs, settings, context):
    started, release = _COMMAND_GATES
    started.set()
    assert release.wait(5), 'Progress test did not release its command'
    return {'value': inputs['value']}


def test_progress_public_snapshot_and_result_lifetime(monkeypatch, capsys):
    assert (SDKProgressSnapshot, SDKProgressCounts, SDKProgressRow) == (ProgressSnapshot, ProgressCounts, ProgressRow)
    started, release = Event(), Event()
    monkeypatch.setattr(sys.modules[__name__], '_COMMAND_GATES', (started, release))
    monkeypatch.setitem(sys.modules, 'IPython', None)
    port = PortContract('test.number', int)
    command = CommandDefinition('command.test.echo', inputs={'value': port}, outputs={'value': port},
                                method=MethodRef(f'{__name__}:echo'))
    with StrategyBox(catalog=ActionCatalog({command.id: command}), domains=DomainCatalog({})) as box:
        handle = box.submit(box.prepare(command.id, inputs={'value': 7}))
        try:
            assert started.wait(5)
            live = notebook.display_progress(handle, timeout=0)
            assert isinstance(live, ProgressSnapshot)
            assert live == box.session.progress(handle.run_id)
            assert live.phase == 'active' and live.total.workload.active == 1
        finally:
            release.set()

        with handle.result(timeout=5) as result:
            final = notebook.display_progress(handle)
            assert final == box.session.progress(handle.run_id)
            assert final.finalization_status == 'finished'
            assert final.run_outcome == result.outcome == 'succeeded'
            assert final.total.settled_fraction == final.total.succeeded_fraction == 1
            assert result.output() == 7
            payload = final.as_dict()
            assert json.loads(json.dumps(payload)) == payload
            assert payload['rows'][0]['key'] is None
            payload['rows'][0]['counts']['workload']['outcomes']['succeeded'] = 999
            assert final.rows[0].counts.workload.outcomes.succeeded == 1
            assert final.as_dict()['rows'] != payload['rows']
            with pytest.raises(FrozenInstanceError):
                final.total.remaining_known_commands = 4
            with pytest.raises(FrozenInstanceError):
                final.rows[0].key = 'extract'

        assert handle.progress() == final
        with pytest.raises(KeyError):
            box.session.progress(handle.run_id)
    assert 'Run outcome: succeeded' in capsys.readouterr().out


def _snapshot(*, status='exact', phase='active', outcome=None, cancel=False, pending=0, active=0,
              unregistered=0, closed=0, revision=1, outcomes=None, group_by='stage', key=None, next_offset=None):
    outcomes = outcomes or CommandOutcomes(0, 0, 0, 0, 0, 0, 0)
    settled = sum(astuple(outcomes))
    registered = pending + active + settled
    known = registered + unregistered + closed
    workload = CommandWorkload(registered, unregistered, closed, known, status,
                               known if status == 'exact' else None, pending, active, settled, outcomes)
    finalization = {'active': 'pending', 'finishing': 'in_progress', 'finished': 'finished'}[phase]
    run = WorkloadSnapshot('r1', revision, phase, outcome, cancel, finalization, workload,
                           ExpansionWorkload(0, 0, 0, 0, 0, 0, 0, 0))
    rows = (WorkloadGroupSnapshot(key, workload),) if group_by is not None else ()
    return project_progress(ProgressInput(run, group_by, rows, 0, len(rows) + bool(next_offset), next_offset))


@pytest.mark.parametrize(('snapshot', 'label'), (
    (_snapshot(group_by=None), '0 commands'),
    (_snapshot(status='open', unregistered=3), 'Volume is still being determined (3 known commands)'),
    (_snapshot(status='incomplete', closed=3, phase='finished'), 'Full volume is undetermined (3 known commands)'),
))
def test_format_progress_without_percentage(snapshot, label):
    text = format_progress(snapshot)
    assert label in text
    assert re.search(r'\d+(?:\.\d+)?%', text) is None


def test_format_progress_details_groups_outcomes_and_phase():
    finishing = _snapshot(phase='finishing', cancel=True, group_by='scope', key='refresh/read', next_offset=1,
                          outcomes=CommandOutcomes(6, 1, 1, 1, 1, 1, 1), active=2, unregistered=1, closed=1)
    text = format_progress(finishing)
    for label in ('Phase: finishing', 'Cancellation requested', '12/16 commands (75.0%)', 'Active: 2',
                  'Remaining known: 3', 'Closed before registration: 1', 'Succeeded: 6', 'Partial: 1',
                  'Failed: 1', 'Skipped: 1', 'Blocked: 1', 'Cancelled: 1', 'Unknown: 1', 'Execution scope',
                  'refresh/read', 'at offset 1'):
        assert label in text
    assert 'Run outcome:' not in text
    cancelled = _snapshot(phase='finished', cancel=True, outcome='cancelled', closed=200,
                          outcomes=CommandOutcomes(0, 0, 0, 0, 0, 40, 0))
    assert 'Run outcome: cancelled' in format_progress(cancelled)
    assert '40/240 commands (16.7%)' in format_progress(cancelled)
    assert 'Unclassified' in format_progress(cancelled)


def test_format_progress_avoids_rounding_unsettled_work_to_completion():
    large = _snapshot(pending=1, outcomes=CommandOutcomes(9_999, 0, 0, 0, 0, 0, 0))
    text = format_progress(large)
    assert '9999/10000 commands (>99.9%)' in text
    assert '100.0%' not in text


def test_analytical_display_shows_active_child_and_its_confirmed_obligation():
    from stratbox.sdk.analytical.execution.progress import AnalyticalProgressSnapshot
    from stratbox.sdk.formatting import format_analytical_progress

    snapshot = AnalyticalProgressSnapshot('task', 'kep2', 4, 'running', False, 2.0,
        {}, {'known': 1, 'settled': 1, 'total_status': 'open'}, {},
        {'rendering': {'active': True, 'elapsed_seconds': 1.0,
            'active_actions': [{'run_id': 'child', 'action_id': 'scenario.kep2.render'}]}},
        related_obligations=({'run_id': 'child', 'scope_id': 'root', 'rule_id': 'representations',
            'phase': 'retained', 'status': 'recorded', 'coverage_status': 'complete',
            'expected': 2, 'counts': {'satisfied': 2}},))
    text = format_analytical_progress(snapshot)
    assert 'scenario.kep2.render [child]' in text
    assert 'representations: 2 confirmed, 2 expected' in text
    assert '1 settled, 1 known commands (open)' in text


class _SequenceHandle:
    def __init__(self, *snapshots):
        self._snapshots = iter(snapshots)
        self.queries = []

    def progress(self, **query):
        self.queries.append(query)
        return next(self._snapshots)


def test_display_progress_updates_one_escaped_notebook_area(monkeypatch):
    seen = []
    ipython = ModuleType('IPython')
    ipython.get_ipython = lambda: SimpleNamespace(kernel=object())
    display_module = ModuleType('IPython.display')
    display_module.HTML = lambda value: value

    def display(value, *, display_id):
        assert display_id is True
        seen.append(('display', value))
        return SimpleNamespace(update=lambda next_value: seen.append(('update', next_value)))

    display_module.display = display
    monkeypatch.setitem(sys.modules, 'IPython', ipython)
    monkeypatch.setitem(sys.modules, 'IPython.display', display_module)

    initial = _snapshot(pending=1, group_by='scope', key='<scope & child>')
    final = _snapshot(phase='finished', outcome='succeeded', outcomes=CommandOutcomes(1, 0, 0, 0, 0, 0, 0),
                      revision=3, group_by='scope', key='<scope & child>')
    handle = _SequenceHandle(initial, replace(initial, revision=2), final)
    waits = []

    def wait(handles, *, timeout):
        assert handles == (handle,)
        waits.append(timeout)
        return () if len(waits) == 1 else handles

    monkeypatch.setattr(RunHandle, 'wait_any', staticmethod(wait))
    assert notebook.display_progress(handle, group_by='scope', key='<scope & child>', limit=1) is final
    assert handle.queries == [{'group_by': 'scope', 'key': '<scope & child>', 'offset': 0, 'limit': 1}] * 3
    assert waits == [0.5, 0.5]
    assert [operation for operation, _ in seen] == ['display', 'update']
    assert all(value.startswith('<pre>') and value.endswith('</pre>') for _, value in seen)
    assert all('&lt;scope &amp; child&gt;' in value for _, value in seen)
    assert 'Run outcome: succeeded' in seen[-1][1]


def test_display_timeout_returns_freshest_snapshot_without_duplicate_text(monkeypatch, capsys):
    monkeypatch.setitem(sys.modules, 'IPython', None)
    clock = iter((1.0, 1.0, 1.25))
    monkeypatch.setattr(notebook, 'monotonic', lambda: next(clock))
    timeouts = []
    monkeypatch.setattr(RunHandle, 'wait_any', staticmethod(lambda _, *, timeout: timeouts.append(timeout) or ()))
    initial = _snapshot(pending=1)
    newest = replace(initial, revision=2)
    assert notebook.display_progress(_SequenceHandle(initial, newest), timeout=0.25) is newest
    assert timeouts == [0.25]
    assert capsys.readouterr().out.count('Run r1') == 1


@pytest.mark.parametrize('kwargs', (
    {'poll_interval': 0}, {'poll_interval': -1}, {'poll_interval': True}, {'poll_interval': float('nan')},
    {'timeout': -1}, {'timeout': False}, {'timeout': float('inf')}, {'timeout': '1'},
))
def test_invalid_progress_timing_is_rejected_before_read(kwargs):
    handle = _SequenceHandle()
    with pytest.raises(ValueError):
        notebook.display_progress(handle, **kwargs)
    assert handle.queries == []


def test_compact_analytical_progress_separates_inventory_from_scheduled_work():
    from stratbox.sdk.analytical.execution.progress import AnalyticalProgressSnapshot
    from stratbox.sdk.formatting import format_analytical_progress
    group = dict(processed=40, known=94, closed=False, failed=0, missing=0)
    snapshot = AnalyticalProgressSnapshot('sample', 'industry_apk', 4, 'running', False, 3.0,
        {'debt_publications': group, 'issuance_publications': group,
         'debt_metrics': dict(group, known=188, processed=80)},
        {'known': 1258, 'settled': 1254, 'total_status': 'open'}, {}, {})
    for detail in ('compact', 'standard'):
        text = format_analytical_progress(snapshot, detail=detail)
        assert '80/188 currently known (inventory open)' in text
        assert '1254 settled' in text
