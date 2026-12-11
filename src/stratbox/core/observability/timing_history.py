"""Rebuildable, age-limited duration samples outside canonical evidence."""
from __future__ import annotations

from collections import OrderedDict
from dataclasses import dataclass
from math import ceil
from threading import RLock
from time import time_ns

from stratbox.core.storage.checkpoints import atomic_json, read_json
from stratbox.shared.errors import StratboxError


_DAY_NS = 86_400_000_000_000
_MAX_AGE = 14 * _DAY_NS
_MAX_KEYS = 256
_MAX_SAMPLES_PER_KEY = 128
_MIN_SAMPLES = 5


@dataclass(frozen=True, slots=True)
class DurationInterval:
    p50: int
    p90: int
    sample_count: int
    age_ns: int


class TimingHistory:
    """Retain bounded successful stage samples independently of execution success."""

    def __init__(self, path=None, *, clock_ns=time_ns):
        self._path, self._clock = path, clock_ns
        self._lock = RLock()
        self._keys = OrderedDict()
        self._dirty = False
        self._unsuccessful = 0
        if path is not None:
            self._load(path)

    def _load(self, path):
        try:
            if path.is_symlink() or not path.is_file():
                return
            data = read_json(path, 4 * 1024**2)
            if data['version'] != 1 or not isinstance(data['keys'], dict):
                return
            now = self._clock()
            for key, values in tuple(data['keys'].items())[-_MAX_KEYS:]:
                if (not isinstance(key, str) or len(key) != 64 or not isinstance(values, list)):
                    continue
                rows = ((identity, observed, duration) for identity, observed, duration in values[-_MAX_SAMPLES_PER_KEY:]
                    if isinstance(identity, str) and len(identity) <= 64
                    and type(observed) is int and now - _MAX_AGE <= observed <= now
                    and type(duration) is int and 0 <= duration <= _DAY_NS)
                self._keys[key] = OrderedDict((identity, (observed, duration)) for identity, observed, duration in rows)
        except (OSError, StratboxError, ValueError, TypeError, KeyError):
            self._keys.clear()

    def observe(self, key, identity, duration_ns, *, successful=True):
        if not 0 <= duration_ns <= _DAY_NS:
            return
        with self._lock:
            if not successful:
                self._unsuccessful += 1
                return
            entries = self._keys.get(key)
            if entries is None:
                if len(self._keys) >= _MAX_KEYS:
                    self._keys.popitem(last=False)
                entries = self._keys[key] = OrderedDict()
            if identity in entries:
                return
            if len(entries) >= _MAX_SAMPLES_PER_KEY:
                entries.popitem(last=False)
            entries[identity] = self._clock(), duration_ns
            self._keys.move_to_end(key)
            self._dirty = True

    def interval(self, key):
        with self._lock:
            sample = self._keys.get(key)
            rows = tuple(sample.values()) if sample is not None else ()
        now = self._clock()
        recent = tuple(row for row in rows if now - _MAX_AGE <= row[0] <= now)
        if len(recent) < _MIN_SAMPLES:
            return None
        values = sorted(row[1] for row in recent)
        p50, p90 = (values[ceil(p * len(values)) - 1] for p in (0.50, 0.90))
        if p90 > max(10 * p50, 10_000_000):
            return None
        return DurationInterval(p50, p90, len(values), now - max(row[0] for row in recent))

    def close(self):
        if self._path is None:
            return
        with self._lock:
            if not self._dirty:
                return
            now = self._clock()
            data = {'version': 1, 'keys': {
                key: [(identity, observed, duration) for identity, (observed, duration) in values.items()
                      if now - _MAX_AGE <= observed <= now]
                for key, values in self._keys.items()}}
        try:
            atomic_json(self._path, data)
        except (OSError, ValueError):
            # This cache may be rebuilt from future successful executions.
            pass
