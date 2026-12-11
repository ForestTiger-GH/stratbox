"""Finite task snapshots over active execution handles and settled counters."""
from __future__ import annotations

from collections import Counter, defaultdict
from concurrent.futures import Future, wait
from copy import deepcopy
from dataclasses import dataclass, replace
from threading import RLock
from time import monotonic


class TaskCancelled(Exception):
    """The analytical composition has stopped admitting work."""


@dataclass(frozen=True, slots=True)
class AnalyticalProgressSnapshot:
    run_id: str
    task: str
    revision: int
    status: str
    cancel_requested: bool
    elapsed_seconds: float
    coverage: dict
    logical: dict
    physical: dict
    phases: dict
    outcome: dict | None = None

    def as_dict(self):
        return deepcopy({name: getattr(self, name) for name in self.__slots__})


class AnalyticalTaskHandle:
    """Wait for, inspect, or cancel one analytical run."""

    def __init__(self, progress):
        self._progress = progress
        self._future = Future()
        self.run_id = progress.run_id

    def done(self):
        return self._future.done()

    def result(self, timeout=None):
        return self._future.result(timeout)

    def progress(self):
        return self._progress.snapshot()

    def cancel(self):
        return self._progress.cancel()

    def _wait(self, timeout):
        wait((self._future,), timeout=timeout)


def _logical(snapshot):
    counts = snapshot.total
    work = counts.workload
    return Counter(known=work.known_commands, registered=work.registered_commands,
                   settled=work.settled, succeeded=work.outcomes.succeeded,
                   failed=work.outcomes.failed, cancelled=work.outcomes.cancelled,
                   partial=work.outcomes.partial, unknown=work.outcomes.unknown,
                   blocked=work.outcomes.blocked, skipped=work.outcomes.skipped,
                   remaining=counts.remaining_known_commands)


def _reuse(work):
    counts = work.total.counts
    return Counter(cache_hits=counts.cache_hits,
                   joined_with_invocation=counts.joined_with_invocation)


class TaskProgress:
    def __init__(self, task, run_id):
        self.task, self.run_id, self.started = task, run_id, monotonic()
        self._lock = RLock()
        self._active = {}
        self._logical, self._reuse = Counter(), Counter()
        self._accounting = defaultdict(Counter)
        self._version = self._revision = 0
        self._logical_incomplete = False
        self._cancel = self._closed = False
        self._context = self._service = self._final = self._last = None

    @property
    def cancelled(self):
        with self._lock:
            return self._cancel

    def attach(self, context):
        with self._lock:
            self._context, self._service = context, context.box.session
            self._version += 1

    def check(self):
        if self.cancelled:
            raise TaskCancelled('Analytical task cancellation requested.')

    def register(self, handle, action, phase):
        with self._lock:
            self._active[handle] = (str(getattr(action, 'id', action)), phase)
            self._version += 1
            cancel = self._cancel
        if cancel:
            handle.cancel()
        return handle

    def settle(self, handle, result=None):
        try:
            progress = handle.progress(group_by=None)
            accounting = result.work_accounting if result is not None else handle.work_accounting(group_by=None)
        except Exception:
            with self._lock:
                self._active.pop(handle, None)
                self._logical_incomplete = True
                self._version += 1
            raise
        with self._lock:
            action = self._active.pop(handle, None)
            if action is None:
                return
            self._version += 1
            self._logical.update(_logical(progress))
            self._logical_incomplete |= progress.total.workload.total_status != 'exact'
            self._reuse.update(_reuse(accounting))
            action_id, phase = action
            summary = self._accounting[action_id]
            summary['plans'] += 1
            if phase is not None:
                summary['phase:' + phase] += 1
            for name in accounting.total.counts.__slots__:
                summary[name] += getattr(accounting.total.counts, name)
            for name in accounting.total.phases.__slots__:
                phase = getattr(accounting.total.phases, name)
                summary[name + '_ns'] += phase.sum_ns

    def cancel(self):
        with self._lock:
            if self._closed:
                return False
            if self._cancel:
                return True
            self._cancel = True
            self._version += 1
            active = tuple(self._active)
        for handle in active:
            handle.cancel()
        return True

    def close_admission(self):
        with self._lock:
            self._closed = True
            self._version += 1
            return self._cancel

    def measurements(self):
        with self._lock:
            return {key: dict(value) for key, value in self._accounting.items()}

    def finish(self, outcome, *, groups=None, phases=None, physical=None):
        with self._lock:
            if self._final is not None:
                return
            self._closed = True
            self._revision += 1
            self._final = AnalyticalProgressSnapshot(
                self.run_id, self.task, self._revision, outcome['execution'], self._cancel,
                round(monotonic() - self.started, 6), groups or {},
                {**self._logical, 'active_plans': 0, 'admission_closed': True,
                    'total_status': 'incomplete' if self._logical_incomplete else 'exact'},
                {**(physical or {}), **self._reuse}, phases or {}, dict(outcome))
            self._context = self._service = None
            self._version += 1

    def snapshot(self):
        for _ in range(3):
            with self._lock:
                if self._final is not None:
                    return deepcopy(self._final)
                version, active, context, service = (self._version, tuple(self._active.items()),
                                                       self._context, self._service)
                logical, reuse = self._logical.copy(), self._reuse.copy()
                incomplete, closed = self._logical_incomplete, self._closed
            for handle, _ in active:
                logical.update(_logical(handle.progress(group_by=None)))
                reuse.update(_reuse(handle.work_accounting(group_by=None)))
            groups = context.obligations.groups() if context is not None else {}
            phases = context.timings.progress() if context is not None else {}
            if active:
                handle, (action, phase) = active[0]
                snapshot = handle.progress(group_by='stage', limit=8)
                if phase in phases:
                    phases[phase]['active_action'] = {
                        'action': action, 'stages': [{'stage': row.key,
                            'known': row.counts.workload.known_commands, 'settled': row.counts.workload.settled}
                            for row in snapshot.rows],
                        'activity': handle.activity(limit=2).as_dict()['rows']}
            if context is not None:
                phases['delivery']['products'] = context.product_counts()
            physical = service.physical_work_accounting().as_dict() if service is not None else {}
            if service is not None:
                physical['active_workers'] = service.statistics()['parallelism'].get('active_workers')
            with self._lock:
                if version == self._version:
                    self._revision += 1
                    self._last = AnalyticalProgressSnapshot(
                        self.run_id, self.task, self._revision,
                        'finishing' if closed else 'running' if context else 'starting',
                        self._cancel, round(monotonic() - self.started, 6), groups,
                        {**logical, 'active_plans': len(active), 'admission_closed': closed,
                            'total_status': ('incomplete' if incomplete else 'exact') if closed and not active else 'open'},
                        {**physical, **reuse}, phases)
                    return deepcopy(self._last)
        with self._lock:
            if self._final is not None:
                return deepcopy(self._final)
            if self._last is not None:
                if self._last.cancel_requested != self._cancel:
                    self._revision += 1
                    self._last = replace(self._last, revision=self._revision, cancel_requested=self._cancel)
                return deepcopy(self._last)
            self._revision += 1
            return AnalyticalProgressSnapshot(
                self.run_id, self.task, self._revision, 'running', self._cancel,
                round(monotonic() - self.started, 6), {}, {'total_status': 'open'}, {}, {})
