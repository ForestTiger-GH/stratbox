"""Finite parent deadlines survive phase changes, reset attempts and bad receipts."""
from copy import deepcopy
import importlib.util
import json
from pathlib import Path
import subprocess

import pytest


NAMES = ('core_history', 'maintenance', 'recovery_export', 'recovery_verify',
         'recovery_restore', 'restored_readback')


@pytest.fixture
def progress():
    path = Path(__file__).resolve().parents[2] / 'scripts' / 'benchmark_progress.py'
    spec = importlib.util.spec_from_file_location('fixture_budget_progress', path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def tracker(module, started=100.):
    clock = [started]
    units = module.FixedBudgetUnits(NAMES, 600, clock=lambda: clock[0])
    return units, clock


def snapshot(units):
    return {'budget_units': deepcopy(units.state)}


def timeout_reason(module, watchdog, observed, now, reason):
    with pytest.raises(module.BudgetUnitTimeout) as caught:
        watchdog.check(observed, now)
    assert caught.value.budget_watchdog['reason'] == reason


def test_tracker_requires_every_declared_unit_once_and_keeps_contiguous_boundaries(progress):
    units, clock = tracker(progress)
    with pytest.raises(ValueError):
        units.complete()
    with pytest.raises(ValueError):
        units.advance('recovery_export')
    for name in NAMES[1:]:
        clock[0] += 10
        units.advance(name)
    clock[0] += 10
    units.complete()
    rows = units.state['units']
    assert tuple(row['name'] for row in rows) == NAMES
    assert all(row['status'] == 'completed' and row['seconds'] == 10 for row in rows)
    assert all(previous['finished_monotonic'] == current['started_monotonic']
               for previous, current in zip(rows, rows[1:]))
    with pytest.raises(ValueError):
        units.complete()
    with pytest.raises(ValueError):
        units.advance('core_history')


@pytest.mark.parametrize('names,limit', (((), 600), (('same', 'same'), 600),
    (('',), 600), (NAMES, 0), (NAMES, True), (NAMES, float('inf')),
    (NAMES, float('nan'))))
def test_budget_declaration_must_be_finite_and_have_distinct_units(progress, names, limit):
    with pytest.raises(ValueError):
        progress.FixedBudgetUnits(names, limit)
    with pytest.raises(ValueError):
        progress.FixedUnitWatchdog(names, limit, 0.)


def test_missing_heartbeat_is_bounded_by_first_unit_including_process_startup(progress):
    watchdog = progress.FixedUnitWatchdog(NAMES, 600, 100.)
    assert watchdog.check(None, 699.) == 1.
    timeout_reason(progress, watchdog, None, 700., 'unit_budget_expired')


def test_unrelated_measurement_phases_never_extend_the_budget(progress):
    units, _ = tracker(progress, 120.)
    watchdog = progress.FixedUnitWatchdog(NAMES, 600, 100.)
    for phase in ('fixture', 'seal', 'publication', 'reopen', 'reads'):
        observed = snapshot(units)
        observed['phase'] = phase
        assert watchdog.check(observed, 690.) == 10.
    timeout_reason(progress, watchdog, observed, 700., 'unit_budget_expired')


def test_delayed_first_unit_completion_cannot_erase_parent_startup_time(progress):
    units, clock = tracker(progress, 100.)
    clock[0] = 650.
    units.advance('maintenance')
    watchdog = progress.FixedUnitWatchdog(NAMES, 600, 0.)
    with pytest.raises(progress.BudgetUnitTimeout) as caught:
        watchdog.check(snapshot(units), 651.)
    assert caught.value.budget_watchdog['reason'] in {
        'completed_unit_exceeded_or_changed', 'unit_budget_expired'}


def test_observed_running_start_cannot_be_reset(progress):
    units, _ = tracker(progress)
    watchdog = progress.FixedUnitWatchdog(NAMES, 600, 100.)
    watchdog.check(snapshot(units), 200.)
    units.state['units'][0]['started_monotonic'] = 199.
    timeout_reason(progress, watchdog, snapshot(units), 201.,
        'budget_start_changed_or_sequence_invalid')


@pytest.mark.parametrize('damage', ('wrong_name', 'future_start', 'nonfinite_start',
                                  'gap', 'unfinished_prefix', 'too_many_units'))
def test_malformed_sequence_cannot_renew_or_skip_a_unit(progress, damage):
    units, clock = tracker(progress)
    clock[0] = 200.
    units.advance('maintenance')
    observed = snapshot(units)
    rows = observed['budget_units']['units']
    if damage == 'wrong_name':
        rows[1]['name'] = 'recovery_export'
    elif damage == 'future_start':
        rows[1]['started_monotonic'] = 301.
    elif damage == 'nonfinite_start':
        rows[1]['started_monotonic'] = float('nan')
    elif damage == 'gap':
        rows[1]['started_monotonic'] = 201.
    elif damage == 'unfinished_prefix':
        rows[0]['status'] = 'running'
    else:
        rows.extend(deepcopy(rows[1]) for _ in range(len(NAMES)))
    watchdog = progress.FixedUnitWatchdog(NAMES, 600, 100.)
    with pytest.raises(progress.BudgetUnitTimeout):
        watchdog.check(observed, 300.)


@pytest.mark.parametrize('state', ([], 'invalid', {'units': []}, {'units': [None]}))
def test_malformed_sidecar_shapes_produce_bounded_watchdog_failures(progress, state):
    watchdog = progress.FixedUnitWatchdog(NAMES, 600, 100.)
    if isinstance(state, dict):
        units, _ = tracker(progress)
        state = {**units.state, **state}
    with pytest.raises(progress.BudgetUnitTimeout):
        watchdog.check({'budget_units': state}, 200.)


def test_completed_prefix_and_its_timestamps_cannot_regress_or_change(progress):
    units, clock = tracker(progress)
    initial = snapshot(units)
    clock[0] = 200.
    units.advance('maintenance')
    observed = snapshot(units)
    watchdog = progress.FixedUnitWatchdog(NAMES, 600, 100.)
    watchdog.check(observed, 250.)
    timeout_reason(progress, watchdog, initial, 251., 'budget_sequence_regressed')
    changed = deepcopy(observed)
    changed['budget_units']['units'][0]['finished_monotonic'] = 201.
    timeout_reason(progress, watchdog, changed, 251., 'completed_unit_exceeded_or_changed')


def test_completed_units_are_still_subject_to_their_own_wall_limit(progress):
    units, clock = tracker(progress)
    clock[0] = 701.
    units.advance('maintenance')
    watchdog = progress.FixedUnitWatchdog(NAMES, 600, 100.)
    timeout_reason(progress, watchdog, snapshot(units), 702.,
        'completed_unit_exceeded_or_changed')


def test_published_unit_duration_cannot_differ_from_its_recorded_wall_interval(progress):
    units, clock = tracker(progress)
    clock[0] = 200.
    units.advance('maintenance')
    units.state['units'][0]['seconds'] = 1.
    watchdog = progress.FixedUnitWatchdog(NAMES, 600, 100.)
    timeout_reason(progress, watchdog, snapshot(units), 250.,
        'completed_unit_exceeded_or_changed')


def test_fast_observation_of_complete_fixed_sequence_retains_total_round_trip(progress):
    units, clock = tracker(progress)
    for name in NAMES[1:]:
        clock[0] += 20
        units.advance(name)
    clock[0] += 20
    units.complete()
    watchdog = progress.FixedUnitWatchdog(NAMES, 600, 100.)
    assert watchdog.check(snapshot(units), 230.) == 570.
    receipt = watchdog.receipt(230.)
    assert receipt['all_units_completed'] is True
    assert receipt['total_timeout_seconds'] == 3600
    assert receipt['parent_elapsed_seconds'] == 130.
    assert len(receipt['observed_unit_finishes']) == 6
    reopened = snapshot(units)
    reopened['budget_units']['units'][-1]['status'] = 'running'
    timeout_reason(progress, watchdog, reopened, 231., 'completed_unit_reopened')


def test_final_completion_grants_no_unbounded_process_settlement(progress):
    units, clock = tracker(progress)
    for name in NAMES[1:]:
        clock[0] += 20
        units.advance(name)
    clock[0] += 20
    units.complete()
    watchdog = progress.FixedUnitWatchdog(NAMES, 600, 100.)
    timeout_reason(progress, watchdog, snapshot(units), 800., 'unit_budget_expired')


def test_absolute_total_budget_remains_finite(progress):
    watchdog = progress.FixedUnitWatchdog(NAMES, 600, 100.)
    timeout_reason(progress, watchdog, None, 3700., 'total_budget_expired')


def test_successful_process_must_report_exactly_all_fixed_units(progress, tmp_path, monkeypatch):
    class Process:
        returncode = 0

        def communicate(self, *, timeout):
            return 'native stdout', 'native stderr'

    units, clock = tracker(progress)
    path = tmp_path / 'progress.json'
    path.write_text(json.dumps(snapshot(units)))
    monkeypatch.setattr(progress, 'perf_counter', lambda: 250.)
    with pytest.raises(progress.BudgetUnitTimeout) as caught:
        progress.wait_for_budgeted_worker(Process(), path, NAMES, 600, 100.)
    assert caught.value.budget_watchdog['reason'] == 'worker_finished_without_all_declared_units'
    for name in NAMES[1:]:
        clock[0] += 20
        units.advance(name)
    clock[0] += 20
    units.complete()
    path.write_text(json.dumps(snapshot(units)))
    stdout, stderr, receipt = progress.wait_for_budgeted_worker(Process(), path, NAMES, 600, 100.)
    assert (stdout, stderr) == ('native stdout', 'native stderr')
    assert receipt['all_units_completed'] is True


def test_parent_waits_do_not_renew_missing_progress_deadline(progress, tmp_path, monkeypatch):
    class Process:
        returncode = None

        def communicate(self, *, timeout):
            assert 0 < timeout <= 1.
            raise subprocess.TimeoutExpired('fixture', timeout)

    ticks = iter((200., 700.))
    monkeypatch.setattr(progress, 'perf_counter', lambda: next(ticks))
    with pytest.raises(progress.BudgetUnitTimeout) as caught:
        progress.wait_for_budgeted_worker(Process(), tmp_path / 'missing.json', NAMES, 600, 100.)
    assert caught.value.budget_watchdog['reason'] == 'unit_budget_expired'
