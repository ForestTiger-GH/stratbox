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
import os
from pathlib import Path
import resource
import signal
import sqlite3
import sys
from threading import Event, Thread
from time import perf_counter

_native_fsync = os.fsync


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
        return {'schema': 'stratbox.benchmark-progress/1', 'sequence': self.sequence,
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
