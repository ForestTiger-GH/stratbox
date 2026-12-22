"""Finite task snapshots over active execution handles and settled counters."""
from __future__ import annotations

from collections import Counter, OrderedDict, defaultdict
from concurrent.futures import Future, wait
from contextlib import contextmanager
from copy import deepcopy
from dataclasses import asdict, dataclass, replace
from threading import RLock
from time import monotonic

from stratbox.core.execution.progress import validate_progress_page
from stratbox.core.execution.work_accounting import WorkAccountingCounts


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
    active_runs: tuple[dict, ...] = ()
    active_runs_offset: int = 0
    active_runs_remaining: int = 0
    activity: tuple[dict, ...] = ()
    activity_truncated: bool = False
    confirmed: dict | None = None
    related_obligations: tuple[dict, ...] = ()
    units: dict | None = None
    active_work: dict | None = None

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

    def progress(self, *, offset=0, limit=20):
        return self._progress.snapshot(offset=offset, limit=limit)

    def run_progress(self, run_id, parent_id=None, *, offset=0, limit=50):
        """Read a branch of a child run or a recently settled compact child summary."""
        return self._progress.run_progress(run_id, parent_id, offset=offset, limit=limit)

    def cancel_goal(self, key):
        """Withdraw a single named demand, preserving work needed by other consumers."""
        return self._progress.cancel_goal(key)

    def cancel(self):
        return self._progress.cancel()

    def _wait(self, timeout):
        wait((self._future,), timeout=timeout)


def _logical(snapshot):
    counts = snapshot.total
    work = counts.workload
    return Counter(known=work.known_commands, registered=work.registered_commands,
                   settled=work.settled, pending=work.pending, active=work.active, succeeded=work.outcomes.succeeded,
                   failed=work.outcomes.failed, cancelled=work.outcomes.cancelled,
                   partial=work.outcomes.partial, unknown=work.outcomes.unknown,
                   blocked=work.outcomes.blocked, skipped=work.outcomes.skipped,
                   remaining=counts.remaining_known_commands)


def _physical(work):
    return Counter(asdict(work.total.counts))


def _physical_view(counters):
    return {'scope': 'selected_group_producers', **WorkAccountingCounts(**counters).as_dict()}


def _meaning(snapshot):
    phases = {name: (row.get('active'), row.get('products')) for name, row in snapshot.phases.items()}
    return (snapshot.status, snapshot.cancel_requested, snapshot.coverage, snapshot.logical,
        snapshot.physical, phases, snapshot.confirmed, snapshot.units)


def _units(context):
    units = getattr(context, 'units', None)
    return units.summary() if units is not None else {}



class TaskProgress:
    def __init__(self, task, run_id):
        self.task, self.run_id, self.started = task, run_id, monotonic()
        self._lock = RLock()
        self._active = {}
        self._child = None
        self._run_ids = set()
        self._recent = OrderedDict()
        self._related_obligations = OrderedDict()
        self._logical, self._physical = Counter(), Counter()
        self._accounting = defaultdict(Counter)
        self._version = self._revision = 0
        self._logical_incomplete = False
        self._cancel = self._closed = False
        self._context = self._final = self._last = None
        self._last_meaning = None

    def name_goals(self, keys):
        with self._lock:
            self._goal_keys = frozenset(keys)
            self._withdrawn = set()

    def cancel_goal(self, key):
        with self._lock:
            if key not in getattr(self, '_goal_keys', ()):
                raise KeyError(key)
            if self._closed:
                return False
            self._withdrawn.add(key)
            self._version += 1
            return True

    def withdrawn(self):
        with self._lock:
            return frozenset(getattr(self, '_withdrawn', ()))

    @contextmanager
    def follow(self, child):
        """Expose one serial member without assigning its journal IDs to the batch."""
        with self._lock:
            if child is self or self._child is not None or self._closed:
                raise RuntimeError('Invalid progress attachment.')
            self._child = child
            self._version += 1
            cancelled = self._cancel
        try:
            if cancelled:
                child.cancel()
            yield
        finally:
            # One lock order throughout. External handle methods run outside both locks.
            with self._lock, child._lock:
                self._logical.update(child._logical)
                self._physical.update(child._physical)
                self._logical_incomplete |= child._logical_incomplete or bool(child._active)
                for cache, settled in ((self._recent, child._recent),
                                       (self._related_obligations, child._related_obligations)):
                    cache.update(settled)
                    while len(cache) > 128:
                        cache.popitem(last=False)
                self._child = None
                self._version += 1

    @property
    def cancelled(self):
        with self._lock:
            return self._cancel

    def attach(self, context):
        with self._lock:
            self._context = context
            self._version += 1

    def check(self):
        if self.cancelled:
            raise TaskCancelled('Analytical task cancellation requested.')

    def child_run_ids(self):
        with self._lock:
            return frozenset(self._run_ids)

    def register(self, handle, action, phase):
        with self._lock:
            handle._analytical_parent_id = self.run_id
            self._run_ids.add(handle.run_id)
            self._active[handle] = (str(getattr(action, 'id', action)), phase)
            self._version += 1
            cancel = self._cancel
        if cancel:
            handle.cancel()
        return handle

    def admitted(self, handle, key):
        """Associate the batch key with its run until the run settles."""
        with self._lock:
            handle._analytical_unit = ' '.join(str(key).split())[:160]
            self._version += 1

    def settle(self, handle, result=None):
        try:
            progress = handle.progress(group_by=None)
            accounting = result.work_accounting if result is not None else handle.work_accounting(group_by=None)
            obligations = handle.obligation_progress(limit=20)
            scope = handle.scope_progress(limit=4)
            root_scope = handle.scope_progress('root', limit=8)
            delivery = handle.delivery_progress()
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
            self._physical.update(_physical(accounting))
            for row in obligations.rows:
                key = handle.run_id, row.scope_id, row.rule_id, row.phase
                self._related_obligations[key] = {'run_id': handle.run_id, **asdict(row)}
                if len(self._related_obligations) > 128:
                    self._related_obligations.popitem(last=False)
            self._recent[handle.run_id] = (progress, accounting.total.counts, action, accounting.elapsed_ns,
                                           scope, root_scope, obligations, delivery)
            if len(self._recent) > 128:
                self._recent.popitem(last=False)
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
            units = getattr(self._context, 'units', None)
        key = getattr(handle, '_analytical_unit', None)
        if units is not None and key is not None:
            units.action(key, action_id, action[1], accounting)

    def cancel(self):
        with self._lock:
            if self._closed:
                return False
            if self._cancel:
                return True
            self._cancel = True
            self._version += 1
            active = tuple(self._active)
            child = self._child
        if child is not None:
            child.cancel()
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

    def _logical_summary(self, active=0, *, incomplete=False, closed=True, counters=None):
        logical = self._logical if counters is None else counters
        status = ('incomplete' if incomplete else 'exact') if closed and not active else 'open'
        return {**logical, 'active_plans': active, 'admission_closed': closed, 'total_status': status}

    def related_obligations(self):
        with self._lock:
            return deepcopy(tuple(self._related_obligations.values()))

    def terminal_work(self):
        """Capture compact work metadata for a manifest before publication."""
        with self._lock:
            return {'logical': self._logical_summary(incomplete=self._logical_incomplete),
                    'physical': _physical_view(self._physical), 'cancel_requested': self._cancel,
                    'units': _units(self._context)}

    def finish(self, outcome, *, groups=None, phases=None, confirmed=None, units=None):
        with self._lock:
            if self._final is not None:
                return
            self._closed = True
            self._revision += 1
            self._final = AnalyticalProgressSnapshot(
                self.run_id, self.task, self._revision, outcome['execution'], self._cancel,
                round(monotonic() - self.started, 6), groups or {},
                self._logical_summary(incomplete=self._logical_incomplete),
                _physical_view(self._physical), phases or {}, dict(outcome), confirmed=confirmed,
                related_obligations=self.related_obligations(),
                units=_units(self._context) if units is None else units)
            self._context = None
            self._version += 1

    def run_progress(self, run_id, parent_id, *, offset, limit):
        from stratbox.sdk.machine import (
            _progress_document, _logical_progress, _progress_page, _scope_progress_row, progress_view,
        )
        validate_progress_page(parent_id, offset, limit)
        with self._lock:
            handle = next((handle for handle in self._active if handle.run_id == run_id), None)
            recent = self._recent.get(run_id)
            child = self._child
        if recent is None and handle is None and child is not None:
            return child.run_progress(run_id, parent_id, offset=offset, limit=limit)
        if handle is not None:
            return progress_view(handle, parent_id=parent_id, offset=offset, limit=limit)
        if recent is None:
            return None
        progress, counts, action, elapsed, scope, root_scope, obligations, delivery = recent
        revision = progress.revision
        logical = _logical(progress)
        hierarchy = scope if parent_id is None else root_scope if parent_id == 'root' else None
        scope_rows = hierarchy.rows[offset:offset + limit] if hierarchy is not None else ()
        next_scope_offset = offset + len(scope_rows)
        obligation_rows = obligations.rows[offset:offset + limit]
        next_obligation_offset = offset + len(obligation_rows)
        return _progress_document(
            run_kind='action', run_id=run_id, action_id=action[0], revision=revision,
            phase=progress.phase, state=progress.run_outcome, cancel_requested=progress.cancel_requested,
            logical=_logical_progress(logical['known'], logical['settled'], progress.total.workload.total_status,
                {name: logical[name] for name in ('pending', 'active', 'succeeded', 'failed', 'partial',
                    'cancelled', 'blocked', 'skipped', 'unknown')}, revision=revision),
            hierarchy=_progress_page(revision, [_scope_progress_row(row) for row in scope_rows],
                offset=offset, parent_id=parent_id, availability='settled_summary',
                next_offset=next_scope_offset if hierarchy is not None and next_scope_offset < len(hierarchy.rows) else None,
                truncated=hierarchy is None or hierarchy.next_offset is not None),
            obligations=_progress_page(revision, [asdict(row) for row in obligation_rows], offset=offset,
                next_offset=next_obligation_offset if next_obligation_offset < len(obligations.rows) else None,
                truncated=obligations.next_offset is not None),
            physical={'scope': 'run_producer', **counts.as_dict()},
            timing={'elapsed_ns': elapsed, 'estimate': None},
            activity=_progress_page(revision, []), delivery=delivery,
        )

    @staticmethod
    def _settled_run(snapshot, counts, action):
        action_id, phase = action
        return {'run_id': snapshot.run_id, 'scope_id': snapshot.run_id, 'kind': 'action', 'action_id': action_id, 'phase': phase,
            'execution_phase': snapshot.phase, 'outcome': snapshot.run_outcome,
            'revision': snapshot.revision, 'logical': {**_logical(snapshot),
                'total_status': snapshot.total.workload.total_status,
                'planned': snapshot.total.workload.total_commands},
            'physical': {'scope': 'run_producer', **counts.as_dict()}}

    def snapshot(self, *, offset=0, limit=20):
        validate_progress_page(None, offset, limit)
        for _ in range(3):
            with self._lock:
                if self._final is not None:
                    return deepcopy(self._final)
                version, active, context = self._version, tuple(self._active.items()), self._context
                logical, physical = self._logical.copy(), self._physical.copy()
                incomplete, closed = self._logical_incomplete, self._closed
                related = list(self._related_obligations.values())
                child = self._child
                if child is not None:
                    with child._lock:
                        active += tuple(child._active.items())
                        context = child._context
                        logical.update(child._logical)
                        physical.update(child._physical)
                        incomplete |= child._logical_incomplete
                        related.extend(child._related_obligations.values())
                        child_version = child._version
            rows, activities, activity_truncated, members = [], {}, False, []
            active_phases, oldest = Counter(), None
            for index, (handle, (action, phase)) in enumerate(active):
                summary = handle.progress(group_by=None)
                accounting = handle.work_accounting(group_by=None)
                current = {name: count for name in accounting.total.phases.__slots__
                           if (count := getattr(accounting.total.phases, name).active)}
                active_phases.update(current)
                unit = getattr(handle, '_analytical_unit', None)
                elapsed = round(accounting.elapsed_ns / 1e9, 3)
                if oldest is None or elapsed > oldest['elapsed_seconds']:
                    oldest = {'run_id': handle.run_id, 'action': action, 'unit': unit,
                              'elapsed_seconds': elapsed, 'phases': current}
                members.append((handle.run_id, summary.revision, accounting.revision))
                logical.update(_logical(summary))
                physical.update(_physical(accounting))
                incomplete |= summary.total.workload.total_status == 'incomplete'
                if not offset <= index < offset + limit:
                    continue
                detail = handle.progress(group_by='stage', limit=8)
                report = handle.activity(limit=min(limit, 5))
                related.extend({'run_id': handle.run_id, **asdict(row)}
                               for row in handle.obligation_progress(limit=3).rows)
                for item in report.rows:
                    key = handle.execution_domain_id, item.activity_id
                    if key not in activities and len(activities) < limit:
                        activities[key] = {**asdict(item), 'execution_domain_id': key[0]}
                    elif key not in activities:
                        activity_truncated = True
                activity_truncated |= report.next_offset is not None
                rows.append({**self._settled_run(summary, accounting.total.counts, (action, phase)),
                    'unit': unit, 'elapsed_seconds': elapsed, 'active_phases': current,
                    'stage_revision': detail.revision, 'activity_revision': report.activity_revision,
                    'stages': [{'stage': row.key, 'known': row.counts.workload.known_commands,
                                'settled': row.counts.workload.settled} for row in detail.rows]})
            groups = context.obligations.groups() if context is not None else {}
            phases = context.timings.progress() if context is not None else {}
            confirmed = context.fulfillment if context is not None else None
            for row in rows:
                if row['phase'] in phases:
                    phases[row['phase']].setdefault('active_actions', []).append(row)
                    phases[row['phase']].setdefault('active_action', {
                        'action': row['action_id'], 'stages': row['stages'], 'activity': []})
            if context is not None:
                phases['delivery']['products'] = context.product_counts()
            remaining = max(0, len(active) - offset - len(rows))
            with self._lock:
                if version == self._version and (child is None or child_version == child._version):
                    snapshot = AnalyticalProgressSnapshot(
                        self.run_id, self.task, self._revision,
                        'finishing' if closed else 'running' if context or active or child is not None else 'starting',
                        self._cancel, round(monotonic() - self.started, 6), groups,
                        self._logical_summary(len(active), incomplete=incomplete, closed=closed, counters=logical),
                        _physical_view(physical), phases, active_runs=tuple(rows),
                        active_runs_offset=offset, active_runs_remaining=remaining,
                        activity=tuple(activities.values()), activity_truncated=activity_truncated or bool(remaining),
                        confirmed=confirmed, related_obligations=tuple(related),
                        units=_units(context), active_work={'phases': dict(active_phases), 'oldest': oldest})
                    semantic = version, child.run_id if child else None, tuple(members), _meaning(snapshot)
                    if semantic != self._last_meaning:
                        self._revision += 1
                        self._last_meaning = semantic
                    snapshot = replace(snapshot, revision=self._revision)
                    self._last = snapshot if offset == 0 else self._last
                    return deepcopy(snapshot)
        with self._lock:
            if self._final is not None:
                return deepcopy(self._final)
            if self._last is not None and offset == self._last.active_runs_offset:
                if self._last.cancel_requested != self._cancel:
                    self._revision += 1
                    self._last = replace(self._last, revision=self._revision, cancel_requested=self._cancel)
                return deepcopy(self._last)
            return AnalyticalProgressSnapshot(
                self.run_id, self.task, self._revision, 'running', self._cancel,
                round(monotonic() - self.started, 6), {}, {'total_status': 'open'}, {}, {},
                active_runs_offset=offset)
