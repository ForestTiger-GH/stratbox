"""Crash-surviving observations for finite benchmark workers.

This sidecar is measurement evidence only. A heartbeat never establishes a
canonical commitment; a separate cold inspection records the surviving prefix.
The monitor reads process resources and copied counters, never a journal lock.
"""
from __future__ import annotations

from contextlib import contextmanager
from datetime import datetime, timezone
import faulthandler
import json
import math
import os
from pathlib import Path
import resource
import signal
import sqlite3
import subprocess
import sys
from threading import Event, Thread
from time import perf_counter

_native_fsync = os.fsync


class FixedBudgetUnits:
    """One declared finite sequence; ordinary measurement phases never reset it."""
    def __init__(self, names, timeout, *, clock=perf_counter):
        self.names, self.timeout, self.clock = tuple(names), timeout, clock
        if (not self.names or len(set(self.names)) != len(self.names)
                or any(not isinstance(name, str) or not name for name in self.names)
                or not isinstance(timeout, (int, float)) or isinstance(timeout, bool)
                or not math.isfinite(timeout) or timeout <= 0):
            raise ValueError('Declare distinct finite budget units and a positive timeout.')
        self.state = {'schema': 'stratbox.fixed-budget-units/1', 'declared_names': self.names,
            'unit_timeout_seconds': timeout, 'total_timeout_seconds': len(self.names)*timeout,
            'units': [{'name': self.names[0], 'started_monotonic': self.clock(), 'status': 'running'}]}

    def advance(self, name):
        rows = self.state['units']
        if (len(rows) >= len(self.names) or name != self.names[len(rows)]
                or rows[-1]['status'] != 'running'):
            raise ValueError('Budget units must follow their fixed declared sequence exactly once.')
        now = self.clock()
        rows[-1].update(status='completed', finished_monotonic=now,
            seconds=now-rows[-1]['started_monotonic'])
        rows.append({'name': name, 'started_monotonic': now, 'status': 'running'})

    def complete(self):
        rows = self.state['units']
        if len(rows) != len(self.names) or rows[-1]['status'] != 'running':
            raise ValueError('Every fixed budget unit must run exactly once before completion.')
        now = self.clock()
        rows[-1].update(status='completed', finished_monotonic=now,
            seconds=now-rows[-1]['started_monotonic'])


class BudgetUnitTimeout(subprocess.TimeoutExpired):
    def __init__(self, command, timeout, details):
        super().__init__(command, timeout)
        self.budget_watchdog = details


class FixedUnitWatchdog:
    """Parent-owned deadlines with immutable starts and a fixed finite unit count."""
    def __init__(self, names, timeout, started):
        self.names, self.timeout, self.started = tuple(names), timeout, started
        FixedBudgetUnits(self.names, timeout, clock=lambda: started)
        self.starts, self.finishes = {}, {}
        self.current = 0

    def receipt(self, now, reason=None):
        return {'schema': 'stratbox.fixed-budget-watchdog/1', 'declared_names': self.names,
            'unit_timeout_seconds': self.timeout, 'total_timeout_seconds': len(self.names)*self.timeout,
            'parent_elapsed_seconds': now-self.started, 'active_unit': self.names[self.current],
            'active_unit_seconds': now-(self.started if self.current == 0
                else self.starts.get(self.current, self.started)),
            'observed_unit_starts': dict(self.starts), 'observed_unit_finishes': dict(self.finishes),
            'reason': reason, 'all_units_completed': len(self.finishes) == len(self.names)}

    def _fail(self, reason, now):
        raise BudgetUnitTimeout(None, self.timeout, self.receipt(now, reason))

    def check(self, snapshot, now):
        state = snapshot.get('budget_units') if isinstance(snapshot, dict) else None
        if state is not None:
            if (not isinstance(state, dict)
                    or not isinstance(state.get('declared_names'), (tuple, list))
                    or state.get('schema') != 'stratbox.fixed-budget-units/1'
                    or tuple(state.get('declared_names', ())) != self.names
                    or state.get('unit_timeout_seconds') != self.timeout
                    or state.get('total_timeout_seconds') != len(self.names)*self.timeout):
                self._fail('invalid_budget_declaration', now)
            rows = state.get('units')
            if not isinstance(rows, list) or not 1 <= len(rows) <= len(self.names):
                self._fail('invalid_budget_sequence', now)
            if len(rows)-1 < self.current:
                self._fail('budget_sequence_regressed', now)
            for index, row in enumerate(rows):
                if not isinstance(row, dict):
                    self._fail('invalid_budget_row', now)
                start = row.get('started_monotonic')
                if (row.get('name') != self.names[index]
                        or type(start) not in (int, float) or not math.isfinite(start)
                        or not self.started <= start <= now
                        or index in self.starts and self.starts[index] != start
                        or index and start != rows[index-1].get('finished_monotonic')):
                    self._fail('budget_start_changed_or_sequence_invalid', now)
                self.starts[index] = start
                status = row.get('status')
                if status not in {'running', 'completed'} or index < len(rows)-1 and status != 'completed':
                    self._fail('invalid_budget_status', now)
                finish = row.get('finished_monotonic')
                if status == 'completed':
                    if (type(finish) not in (int, float) or not math.isfinite(finish)
                            or not start <= finish <= now or finish-start > self.timeout
                            or index == 0 and finish-self.started > self.timeout
                            or row.get('seconds') != finish-start
                            or index in self.finishes and self.finishes[index] != finish):
                        self._fail('completed_unit_exceeded_or_changed', now)
                    self.finishes[index] = finish
                elif index in self.finishes:
                    self._fail('completed_unit_reopened', now)
            self.current = len(rows)-1
        if now-self.started >= len(self.names)*self.timeout:
            self._fail('total_budget_expired', now)
        # Process startup belongs to the first unit; completion never grants an
        # unbounded settlement period after the final declared unit.
        start = self.started if self.current == 0 else self.starts[self.current]
        if now-start >= self.timeout:
            self._fail('unit_budget_expired', now)
        return min(self.started+len(self.names)*self.timeout, start+self.timeout)-now


def wait_for_budgeted_worker(process, progress_path, names, timeout, started):
    watchdog = FixedUnitWatchdog(names, timeout, started)
    snapshot = None
    while True:
        try:
            snapshot = json.loads(Path(progress_path).read_text())
        except (OSError, ValueError):
            pass
        now = perf_counter()
        remaining = watchdog.check(snapshot, now)
        try:
            stdout, stderr = process.communicate(timeout=min(1.0, remaining))
        except subprocess.TimeoutExpired:
            continue
        try:
            snapshot = json.loads(Path(progress_path).read_text())
        except (OSError, ValueError):
            pass
        now = perf_counter()
        watchdog.check(snapshot, now)
        if process.returncode == 0 and len(watchdog.finishes) != len(watchdog.names):
            watchdog._fail('worker_finished_without_all_declared_units', now)
        return stdout, stderr, watchdog.receipt(now)


def atomic_json(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    staging = path.with_suffix(path.suffix + '.pending')
    with staging.open('w') as stream:
        json.dump(value, stream, indent=2, sort_keys=True)
        stream.write('\n')
        stream.flush()
        _native_fsync(stream.fileno())
    staging.replace(path)


def cold_prefix(profile_root):
    """Inspect committed SQLite rows after the writer has exited.

    Read-only SQLite observes the committed WAL prefix, unlike immutable mode.
    This inspection neither repairs nor advances a product projection.
    """
    results = {}
    for path in sorted(Path(profile_root).rglob('*.sqlite')):
        item = {}
        try:
            db = sqlite3.connect(path.resolve().as_uri() + '?mode=ro', uri=True)
            try:
                names = {row[0] for row in db.execute("SELECT name FROM sqlite_master WHERE type='table'")}
                for name in ('facts', 'accepted_uses', 'source_links', 'result_index',
                             'product_editions', 'product_transitions', 'product_slots'):
                    if name in names:
                        item[name] = db.execute('SELECT count(*) FROM ' + name).fetchone()[0]
                if 'facts' in names:
                    item['committed_fact_sequence'] = db.execute('SELECT coalesce(max(sequence),0) FROM facts').fetchone()[0]
                if 'projection_meta' in names:
                    item['projection_checkpoints'] = db.execute('SELECT stream,payload FROM projection_meta').fetchall()
                item['quick_check'] = db.execute('PRAGMA quick_check').fetchone()[0]
            finally:
                db.close()
        except sqlite3.Error as error:
            item['inspection_error'] = str(error)
        results[str(path.relative_to(profile_root))] = item
    return {'scope': 'Committed rows after worker exit; no equivalence or publisher qualification claim.',
            'databases': results}


class WorkerProgress:
    def __init__(self, path, *, report, meter, profile_root, interval=1.0):
        self.path, self.report, self.meter = Path(path), report, meter
        self.profile_root, self.interval = Path(profile_root), interval
        self.started, self.stopped = perf_counter(), Event()
        self.sequence, self.last_completed_phase = 0, None
        self.thread = None
        self.stack_path = self.path.with_suffix('.stacks.log')
        self._stack_stream = None

    def snapshot(self):
        usage = resource.getrusage(resource.RUSAGE_SELF)
        io = {}
        try:
            for line in Path('/proc/self/io').read_text().splitlines():
                key, value = line.split(':', 1)
                io[key] = int(value.strip())
        except (OSError, ValueError):
            pass
        self.sequence += 1
        value = {'schema': 'stratbox.benchmark-progress/1', 'sequence': self.sequence,
            'pid': os.getpid(), 'heartbeat_at': datetime.now(timezone.utc).isoformat(),
            'elapsed_seconds': perf_counter() - self.started,
            'phase': self.meter.phase, 'last_completed_phase': self.last_completed_phase,
            'completed_action_calls': len(self.report['calls']),
            'completed_outcomes': dict(__import__('collections').Counter(
                call['outcome'] for call in tuple(self.report['calls']))),
            'source_sha256': self.report['source_before_sha256'],
            'harness_sources': self.report['harness_sources'],
            'case': self.report['case'], 'allocation_tracking': self.report['allocation_tracking'],
            'cpu_seconds': usage.ru_utime + usage.ru_stime,
            'rss_peak_bytes': usage.ru_maxrss * (1 if sys.platform == 'darwin' else 1024),
            'process_io': io, 'profile_root': str(self.profile_root),
            'counters': {phase: dict(counter) for phase, counter in tuple(self.meter.counts.items())},
            'canonical_commit_claim': False}
        if 'budget_units' in self.report:
            state = self.report['budget_units']
            value['budget_units'] = {**state, 'units': [dict(row) for row in state['units']]}
        return value

    def _write(self):
        try:
            atomic_json(self.path, self.snapshot())
        except (OSError, RuntimeError):
            # An interrupted observation never changes the benchmark result.
            pass

    def _monitor(self):
        while not self.stopped.wait(self.interval):
            self._write()

    def __enter__(self):
        self._stack_stream = self.stack_path.open('w')
        if hasattr(signal, 'SIGUSR1'):
            faulthandler.register(signal.SIGUSR1, file=self._stack_stream, all_threads=True)
        self._write()
        self.thread = Thread(target=self._monitor, name='benchmark-heartbeat', daemon=True)
        self.thread.start()
        return self

    def completed(self, phase):
        self.last_completed_phase = phase

    def __exit__(self, *_):
        self.stopped.set()
        self.thread.join(timeout=5)
        self._write()
        if hasattr(signal, 'SIGUSR1'):
            faulthandler.unregister(signal.SIGUSR1)
        self._stack_stream.close()


@contextmanager
def sample_directory(path=None):
    if path is None:
        from tempfile import TemporaryDirectory
        with TemporaryDirectory(prefix='stratbox-product-benchmark-') as temporary:
            yield Path(temporary)
    else:
        path = Path(path)
        path.mkdir(parents=True, exist_ok=False)
        yield path
