"""Operational per-unit milestones, independent of evidence and final coverage."""
from __future__ import annotations

from collections import Counter, defaultdict, deque
from collections.abc import Mapping
from copy import deepcopy
from datetime import datetime, timezone
import json
import os
from threading import RLock
from time import monotonic

from stratbox.shared.errors import Diagnostic, diagnostic_view

from stratbox.sdk.analytical.execution.obligations import unit_key


def _text(value, limit=160):
    return ' '.join(str(value).split())[:limit]


def _diagnostic(value):
    if isinstance(value, (tuple, list)):
        return ', '.join(_diagnostic(item) for item in value[:3])[:240]
    if isinstance(value, Diagnostic):
        value = diagnostic_view(value)
    if isinstance(value, Mapping):
        value = value.get('code') or value.get('message') or value
    return _text(value, 240)


class UnitProgress:
    """Keep distinct stage counts and a bounded live view over a run journal.

    Every stage is flushed before returning to the route. An interrupted run
    may end in an incomplete line. These events are never proof of delivery.
    """

    def __init__(self, state, started=None):
        directory = getattr(state, 'directory', None)
        self._path = directory / 'stages.jsonl' if directory is not None else None
        self._started = started if started is not None else monotonic()
        self._lock = RLock()
        self._stages = defaultdict(set)
        self._diagnostics = Counter()
        self._recent = deque(maxlen=5)
        self._events = 0
        self._last = self._error = self._identity = self._longest = None

    def _append(self, event):
        if self._path is None or self._error:
            return
        flags = os.O_WRONLY | os.O_APPEND | getattr(os, 'O_NOFOLLOW', 0) | getattr(os, 'O_BINARY', 0)
        if self._identity is None:
            flags |= os.O_CREAT | os.O_EXCL
        try:
            with os.fdopen(os.open(self._path, flags, 0o600), 'wb') as stream:
                info = os.fstat(stream.fileno())
                identity = info.st_dev, info.st_ino
                if self._identity is not None and self._identity != identity:
                    raise OSError('Stage journal replaced.')
                self._identity = identity
                stream.write((json.dumps(event, separators=(',', ':')) + '\n').encode())
        except OSError as error:
            # Progress must not invalidate an otherwise verified delivery.
            self._error = type(error).__name__

    def action(self, key, action, phase, accounting):
        """Keep measured worker intervals separate from wall time and coverage."""
        current = accounting.total.phases
        event = {'kind': 'action', 'at': datetime.now(timezone.utc).isoformat(),
                 'key': _text(key) if key is not None else None, 'action': action, 'phase': phase, 'run_id': accounting.run_id,
                 'elapsed_seconds': round(accounting.elapsed_ns / 1e9, 6),
                 'work_seconds': {name: round(getattr(current, name).sum_ns / 1e9, 6)
                                  for name in current.__slots__}}
        with self._lock:
            if self._longest is None or self._longest['elapsed_seconds'] < event['elapsed_seconds']:
                self._longest = event
            self._append(event)

    def record(self, group, key, stage, *, diagnostic=None, detail=None):
        group, key, stage = str(group), unit_key(key), str(stage)
        with self._lock:
            self._events += 1
            event = {'kind': 'stage', 'event': self._events, 'at': datetime.now(timezone.utc).isoformat(),
                     'elapsed_seconds': round(monotonic() - self._started, 6),
                     'group': _text(group), 'key': _text(key), 'stage': _text(stage)}
            if diagnostic is not None:
                event['diagnostic'] = _diagnostic(diagnostic)
            if detail is not None:
                event['detail'] = _text(detail, 240)
            if stage in {'missing', 'failed', 'not_attempted'}:
                self._recent.append(event)
                self._diagnostics[event.get('diagnostic') or stage] += 1
            self._last = event
            self._stages[stage].add((group, key))
            self._append(event)

    def summary(self):
        with self._lock:
            if not self._events and not self._longest:
                return {}
            return {'events': self._events, 'latest': deepcopy(self._last),
                    'stages': {name: len(keys) for name, keys in self._stages.items()},
                    'longest_action': deepcopy(self._longest),
                    'recent_issues': deepcopy(list(self._recent)),
                    'diagnostics': dict(self._diagnostics.most_common(10)),
                    'journal_error': self._error}
