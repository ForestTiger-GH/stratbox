"""Observe explicitly related runs while each handle retains execution ownership."""
from __future__ import annotations

from collections import Counter
from dataclasses import dataclass, field
from graphlib import TopologicalSorter
from threading import Condition, RLock
from time import monotonic_ns
from uuid import uuid4
from weakref import ref

from stratbox.core.execution.progress import validate_progress_page
from stratbox.core.execution.results import RunHandle
from stratbox.core.execution.work_accounting import WorkAccountingCounts
from stratbox.sdk.machine import _logical_progress, _progress_document, _progress_page, progress_view, project


@dataclass(slots=True)
class _Slot:
    label: str
    dependencies: tuple[str, ...]
    required: bool
    attempts: int = 0
    handle: object | None = None
    final: dict | None = None
    state: str | None = None
    reason: str | None = None
    history: list[dict] = field(default_factory=list)


class ProgressGroup:
    """Track named slots, attached handles, and retries in an explicit group."""

    def __init__(self):
        self.run_id = uuid4().hex
        self._condition = Condition(RLock())
        self._slots = {}
        self._attached = set()
        self._parents = set()
        self._analytical = set()
        self._previous_work = Counter()
        self._revision = self._semantic_revision = 0
        self._last_meaning = None
        self._started = monotonic_ns()
        self._finished = None
        self._sealed = False

    def declare(self, slot_id, label, *, depends_on=(), required=True):
        """Declare a display slot without starting a run."""
        self._validate_text(slot_id)
        self._validate_text(label)
        dependencies = tuple(dict.fromkeys(depends_on))
        for dependency in dependencies:
            self._validate_text(dependency)
        if slot_id in dependencies or type(required) is not bool:
            raise ValueError('Invalid progress slot requirements.')
        with self._condition:
            if self._sealed or slot_id in self._slots:
                raise ValueError('The progress slot cannot be declared.')
            self._slots[slot_id] = _Slot(label, dependencies, required)
            self._changed()

    @staticmethod
    def _validate_text(value):
        if not isinstance(value, str) or not 1 <= len(value) <= 256:
            raise ValueError('Progress slots require nonempty, bounded identifiers and labels.')

    def seal(self):
        """Close the inventory after validating declared relationships."""
        with self._condition:
            if self._sealed:
                return
            graph = {key: slot.dependencies for key, slot in self._slots.items()}
            if any(set(dependencies) - graph.keys() for dependencies in graph.values()):
                raise ValueError('Progress slot dependencies must be declared.')
            tuple(TopologicalSorter(graph).static_order())
            self._sealed = True
            self._changed()

    @staticmethod
    def _read(handle, *, details=True):
        from stratbox.sdk.analytical.machine import analytical_progress_view

        if isinstance(handle, RunHandle):
            return progress_view(handle, limit=3 if details else 1)
        return analytical_progress_view(handle.progress(limit=3 if details else 1), limit=3 if details else 1)

    def attach(self, slot_id, handle, *, retry=False):
        """Attach one already submitted action or analytical task to a slot."""
        from stratbox.sdk.analytical.execution.progress import AnalyticalTaskHandle

        if not isinstance(handle, (RunHandle, AnalyticalTaskHandle)):
            raise TypeError('Expected an action or analytical run handle.')
        direct = isinstance(handle, RunHandle)
        identity = (handle.execution_domain_id, handle.run_id) if direct else ('analytical', handle.run_id)
        parent = getattr(handle, '_analytical_parent_id', None)

        with self._condition:
            slot = self._slots[slot_id]
            previous = slot.handle
            if bool(slot.attempts) != retry or slot.state is not None or previous is not None and not previous.done():
                raise ValueError('A progress slot already has a current result or pending work.')
            if identity in self._attached or (parent in self._analytical if direct else handle.run_id in self._parents):
                raise ValueError('The selected runs overlap.')
        terminal = self._read(previous, details=False) if previous is not None else None
        with self._condition:
            if (slot.handle is not previous or slot.state is not None or bool(slot.attempts) != retry
                    or identity in self._attached
                    or (parent in self._analytical if direct else handle.run_id in self._parents)):
                raise ValueError('The selected runs or slot changed.')
            if retry:
                terminal = terminal or slot.final
                self._previous_work.update(self._counts(terminal['physical']))
                slot.history.append({'attempt': slot.attempts, 'run_id': terminal['run_id'],
                                     'outcome': terminal['outcome']['state']})
                if len(slot.history) > 20:
                    del slot.history[0]
            self._attached.add(identity)
            if parent is not None:
                self._parents.add(parent)
            if not direct:
                self._analytical.add(handle.run_id)
            slot.attempts += 1
            slot.handle, slot.final = handle, None
            self._finished = None
            self._changed()

        group = ref(self)
        def notify(_):
            owner = group()
            if owner is not None:
                with owner._condition:
                    owner._changed()
        handle._future.add_done_callback(notify)

    @staticmethod
    def _counts(physical):
        return {key: physical.get(key, 0) for key in WorkAccountingCounts.__slots__}

    def _close_slot(self, slot_id, state, reason):
        self._validate_text(reason)
        with self._condition:
            slot = self._slots[slot_id]
            if slot.attempts or slot.state is not None:
                raise ValueError('Only an unstarted progress slot can be closed.')
            slot.state, slot.reason = state, reason
            self._changed()

    def skip(self, slot_id, reason):
        self._close_slot(slot_id, 'skipped', reason)

    def abandon(self, slot_id, reason):
        self._close_slot(slot_id, 'abandoned', reason)

    def _changed(self):
        self._revision += 1
        self._condition.notify_all()

    def done(self):
        with self._condition:
            return self._sealed and all(slot.state is not None or slot.final is not None
                or slot.handle is not None and slot.handle.done() for slot in self._slots.values())

    def _wait(self, timeout):
        with self._condition:
            if not self.done():
                self._condition.wait(timeout)

    def cancel(self):
        """Request cancellation of attached active handles; planned slots stay explicit."""
        with self._condition:
            handles = tuple(slot.handle for slot in self._slots.values()
                            if slot.handle is not None and not slot.handle.done())
        results = tuple(handle.cancel() for handle in handles)
        return any(results)

    def _selection(self):
        with self._condition:
            return (self._revision, self._sealed, self._previous_work.copy(), tuple(
                (key, slot, slot.attempts, slot.handle, slot.final, slot.state, slot.reason, tuple(slot.history))
                for key, slot in self._slots.items()))

    def progress(self, *, offset=0, limit=20, max_bytes=65536):
        """Read the whole-group counts and one page of declared slots."""
        validate_progress_page(None, offset, limit)
        revision, sealed, physical, slots = self._selection()
        rows, activities, obligation_rows, producer_runs = [], {}, [], set()
        source_revisions = {}
        delivered_products, delivered_files = Counter(), Counter()
        has_analytical_members = activity_truncated = obligations_truncated = False
        states, counts, required_outcomes = Counter(), Counter(), []
        completed_slots, estimated_slots = set(), []
        open_volume, incomplete, cancel_requested = not sealed, False, False
        for index, (key, slot, attempt, handle, final, state, reason, history) in enumerate(slots):
            selected = offset <= index < offset + limit
            if handle is not None:
                done_before = handle.done()
                final = self._read(handle, details=selected or done_before)
                if done_before:
                    with self._condition:
                        if slot.handle is handle:
                            slot.handle, slot.final = None, final
            if final is not None:
                source_revisions[key] = final['revision']
                outcome = final['outcome']
                state = outcome['state']
                cancel_requested |= outcome['cancellation_requested']
                logical = final['logical']
                counts.update(known=logical['known'], completed=logical['completed'])
                open_volume |= logical['total_status'] == 'open'
                incomplete |= logical['total_status'] == 'incomplete'
                states.update(logical['states'])
                physical.update(self._counts(final['physical']))
                delivery = final['delivery']
                if final['run_kind'] == 'action':
                    producer_runs.add((final['activity'].get('execution_domain_id'), final['run_id']))
                    delivered_products.update(delivery.get('products', {}))
                    delivered_files.update(delivery.get('files', {}))
                else:
                    has_analytical_members = True
                    delivered_products.update(delivery)
                if selected:
                    activity = final['activity']
                    for row in activity['items']:
                        domain = row.get('execution_domain_id') or activity.get('execution_domain_id')
                        activities.setdefault((domain, row['activity_id']), row)
                    activity_truncated |= activity.get('truncated', False) or activity['next_offset'] is not None
                    obligations = final['obligations']
                    obligation_rows.extend({**row, 'slot_id': key} for row in obligations['items'])
                    obligations_truncated |= obligations['next_offset'] is not None
                else:
                    activity_truncated |= bool(final['activity']['items'])
                    obligations_truncated |= bool(final['obligations']['items'])
            else:
                open_volume |= state is None
                incomplete |= state == 'abandoned'
            if state is None and final is not None:
                timing = final['timing']
                estimate = timing.get('estimate')
                domain = final['activity'].get('execution_domain_id')
                if (domain is not None and estimate is not None and estimate['age_ns'] <= 5_000_000_000
                        and estimate['state_revision'] == final['logical']['revision']):
                    estimated_slots.append((slot.dependencies, domain, estimate))
            if state is not None:
                completed_slots.add(key)
                if slot.required:
                    required_outcomes.append(state)
            if selected:
                rows.append({'scope_id': key, 'slot_id': key, 'label': slot.label, 'kind': 'slot',
                    'depends_on': slot.dependencies, 'required': slot.required, 'attempt': attempt,
                    'attempts_retained': history, 'history_truncated': attempt > len(history) + 1,
                    'state': state or ('running' if final is not None else 'planned'), 'reason': reason,
                    'run_id': final['run_id'] if final is not None else None,
                    'action_id': final['action_id'] if final is not None else None,
                    'logical': final['logical'] if final is not None else {},
                    'delivery': final['delivery'] if final is not None else {},
                    'source_revision': final['revision'] if final is not None else None})
        outstanding = len(slots) - len(completed_slots)
        terminal = sealed and not outstanding
        status = 'open' if open_volume else 'incomplete' if incomplete else 'exact'
        state = self._outcome(required_outcomes) if terminal else None
        now = monotonic_ns()
        with self._condition:
            same_composition_revision = revision == self._revision
            meaning = revision, tuple(source_revisions.items()), counts, states, physical, status, state
            if same_composition_revision and meaning != self._last_meaning:
                self._last_meaning = meaning
                self._semantic_revision += 1
            state_revision = self._semantic_revision
            if terminal and same_composition_revision and self._finished is None:
                self._finished = now
            elapsed_ns = (self._finished if self._finished is not None else now) - self._started
        estimate = self._estimate(estimated_slots, completed_slots, outstanding, state_revision) if (
            sealed and not cancel_requested and same_composition_revision) else None
        activity_rows = [{**activity, 'execution_domain_id': domain,
            'external_producer': (domain, activity['producer_run_id']) not in producer_runs
            if activity.get('producer_run_id') is not None
            and not has_analytical_members
            else None} for (domain, _), activity in list(activities.items())[:limit]]
        return project(_progress_document(
            run_kind='group', run_id=self.run_id, action_id=None, revision=state_revision,
            phase='finished' if terminal else 'active', state=state, cancel_requested=cancel_requested,
            logical=_logical_progress(counts['known'], counts['completed'], status, dict(states), revision=state_revision),
            hierarchy=_progress_page(state_revision, rows, offset=offset,
                next_offset=offset + len(rows) if offset + len(rows) < len(slots) else None,
                known_slots=len(slots), completed_slots=len(completed_slots), sealed=sealed,
                source_revisions={row['slot_id']: row['source_revision'] for row in rows
                                  if row['source_revision'] is not None}),
            obligations=_progress_page(state_revision, obligation_rows[:limit],
                truncated=obligations_truncated or len(obligation_rows) > limit),
            physical={'scope': 'selected_group_producers', **WorkAccountingCounts(**physical).as_dict()},
            activity=_progress_page(state_revision, activity_rows,
                truncated=activity_truncated or len(activities) > limit),
            timing={'elapsed_ns': elapsed_ns, 'estimate': estimate},
            delivery={'scope': 'selected_slots', 'products': dict(delivered_products), 'files': dict(delivered_files)},
            same_composition_revision=same_composition_revision, composition_revision=revision,
        ), max_items=10000, max_bytes=max_bytes)

    @staticmethod
    def _estimate(candidates, completed, outstanding, revision):
        if (not candidates or len(candidates) != outstanding
                or len({domain for _, domain, _ in candidates}) != outstanding
                or any(not completed.issuperset(dependencies) for dependencies, _, _ in candidates)):
            return None
        intervals = tuple(estimate for _, _, estimate in candidates)
        return {'remaining_lower_ns': max(item['remaining_lower_ns'] for item in intervals),
                'remaining_upper_ns': max(item['remaining_upper_ns'] for item in intervals),
                'confidence': 'provisional', 'reason': 'independent_attached_runs',
                'state_revision': revision, 'sample_count': min(item['sample_count'] for item in intervals),
                'age_ns': max(item['age_ns'] for item in intervals)}

    @staticmethod
    def _outcome(required_outcomes):
        for state in ('unknown', 'failed', 'blocked', 'abandoned', 'cancelled', 'partial', 'skipped'):
            if state in required_outcomes:
                return 'failed' if state in {'blocked', 'abandoned'} else 'partial' if state == 'skipped' else state
        return 'succeeded'
