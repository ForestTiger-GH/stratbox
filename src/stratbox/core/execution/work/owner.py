"""Own each physical invocation from reservation to its last consumer."""
from __future__ import annotations

from contextlib import contextmanager
from itertools import islice
from time import monotonic, monotonic_ns
from types import MappingProxyType
from uuid import uuid4

from stratbox.actions.model.activity import TECHNICAL_PROGRESS
from stratbox.core.execution.activity import ProgressReporter, _ActivityCounter
from stratbox.core.execution.state.transitions import StateProtocolError, require
from stratbox.core.execution.state.work_accounting import _SessionWorkAccounting
from stratbox.core.execution.work.basis import build_key, python_activation
from stratbox.core.execution.work.generations import WorkObservation, _CacheEntry, _Generation
from stratbox.core.execution.work.reuse import is_reuse_eligible
from stratbox.core.runtime.capabilities import ProviderSelectionPort


class WorkOwner:
    """Coordinate physical resources under the service's execution condition.

    The coordinator calls under that condition. Worker checkpoints acquire it
    here, and authority reads update their records under the same condition.
    """

    def __init__(self, *, values, staging, scheduler, condition, runtime: ProviderSelectionPort,
                 max_retained_bytes, clock_ns=monotonic_ns):
        self._values = values
        self._staging = staging
        self._scheduler = scheduler
        self._condition = condition
        self._runtime = runtime
        self._retained_limit = max_retained_bytes
        self._clock_ns = clock_ns
        self._accounting = _SessionWorkAccounting()
        self._activity_index = {}
        self._activity_revision = 0
        self._rejected_activity = dict(phase=0, unit=0, counter=0)
        self._generations = {}
        self._inflight = {}
        self._completed = {}
        self._cache_uses = {}
        self._cache_bytes = 0
        self._python_activation = python_activation()

    def _activation_matches(self):
        if self._python_activation is not None and python_activation() != self._python_activation:
            self._python_activation = None
            self._inflight.clear()
            self.evict_cache()
        return self._python_activation is not None

    def allows_reuse(self, command):
        return is_reuse_eligible(command) and self._activation_matches()

    def key(self, run, task, inputs, accepted_snapshot, *,
            parameters, method_basis: tuple[str, str], http_protocol=None):
        command = task.spec.command
        if not self.allows_reuse(command):
            return None
        return build_key(self._values, self._runtime, self._python_activation,
            run, command, inputs, accepted_snapshot, parameters=parameters,
            method_basis=method_basis, http_protocol=http_protocol)

    def reserve_start(self, key, *, completed_eligible):
        generation_id = uuid4().hex
        self._generations[generation_id] = _Generation(generation_id, key, completed_eligible)
        return generation_id

    def reserve_working(self, generation_id, amount):
        generation = self._generation(generation_id)
        require(generation.state == 'reserved' and generation.future is None,
                'Physical work has already been dispatched')
        self._values.reserve_working(generation_id, amount)

    def _generation(self, generation_id):
        generation = self._generations.get(generation_id)
        if generation is None:
            raise StateProtocolError('Physical work generation is missing')
        return generation

    def _unindex(self, generation):
        if self._inflight.get(generation.work_key) == generation.generation_id:
            del self._inflight[generation.work_key]

    def _release_generation(self, generation):
        self._close_activity(generation)
        self._generations.pop(generation.generation_id)
        owner = 'producer:' + generation.generation_id
        try:
            self._staging.release(owner)
        finally:
            self._values.release(owner)

    def abort_start(self, generation_id):
        generation = self._generations.get(generation_id)
        if generation is None:
            return
        if generation.future is None:
            self._values.release_working(generation_id)
            self._release_generation(generation)
        else:
            generation.handoff_confirmed = False
            self._stop_demand(generation)

    def dispatch(self, generation_id, phase, claims, invoke, *, run, task, wake):
        generation = self._generation(generation_id)
        require(generation.state == 'reserved' and generation.future is None,
                'Physical work has already been dispatched')
        generation.claims = self._scheduler.acquire(claims)
        try:
            future = self._scheduler.submit(phase, generation.claims, self._invoke,
                generation, invoke, run, task)
        except BaseException:
            try:
                self._scheduler.release(generation.claims)
            finally:
                self.abort_start(generation_id)
            raise
        # The worker waits on the condition until the logical handoff is in
        # place. Once submitted, the Future remains ours even if handoff fails.
        generation.future = future
        try:
            future.add_done_callback(lambda _: wake())
        except BaseException as error:
            self.abort_start(generation_id)
            raise StateProtocolError('Physical work completion callback was not installed') from error
        return future, MappingProxyType(generation.claims)

    def _invoke(self, generation, invoke, run, task):
        try:
            with self._condition:
                require(generation.handoff_confirmed, 'Physical work handoff was not confirmed')
                run.close_wait(task, self._clock_ns(), expected='worker_handoff')
            try:
                return invoke()
            finally:
                with self._condition:
                    # An unchecked deadline can expire during a method
                    # that finishes without another checkpoint.
                    self._refresh_demand(generation, monotonic())
        finally:
            self._values.release_working(generation.generation_id)

    def confirm_handoff(self, generation_id, consumer, run, task):
        generation = self._generation(generation_id)
        require(generation.state == 'reserved' and generation.future is not None
                and not generation.future.done(), 'Physical work has no pending handoff')
        generation.producer = consumer
        generation.consumers.add(consumer)
        generation.demands[consumer] = run
        generation.state = 'running'
        generation.handoff_confirmed = True
        key = generation.work_key
        if key is not None and self._activation_matches():
            self._inflight[key] = generation_id
        self._accounting.record_handoff()
        run.record_count('producer_handoffs', descriptor=task.descriptor)

    @contextmanager
    def measure_invocation(self, run, task):
        """Attribute a backend call to its immutable physical producer."""
        descriptor = task.descriptor
        with self._condition:
            generation = self._generation(task.generation_id)
            require(generation.handoff_confirmed
                    and generation.producer == (run.run_id, descriptor.task_id)
                    and generation.invocation_state == 'not_started',
                    'Physical invocation has no confirmed producer or has already started')
            generation.invocation_state = 'running'
            self._accounting.begin_invocation()
            run.record_count('invocations_started', descriptor=descriptor)
            timing = run.begin_timing('invocation', None, self._clock_ns(), descriptor=descriptor)
        started_ns = self._clock_ns()
        raised = True
        try:
            yield
            raised = False
        finally:
            ended_ns = self._clock_ns()
            with self._condition:
                generation.invocation_state = 'finished'
                self._close_activity(generation)
                self._accounting.finish_invocation(ended_ns - started_ns, raised=raised)
                run.record_count('invocations_finished', descriptor=descriptor)
                if raised:
                    run.record_count('backend_raised', descriptor=descriptor)
                run.close_timing(timing, ended_ns, started_ns=started_ns)
                task.runtime.invocation_ns = ended_ns - started_ns
                task.runtime.invocation_ended_ns = ended_ns

    def accounting_snapshot(self, *, state='open'):
        return self._accounting.snapshot(state=state)

    @property
    def activity_revision(self):
        return self._activity_revision

    def progress_reporter(self, generation_id, command_id, progress=None):
        def reject(reason):
            with self._condition:
                if generation_id in self._generations:
                    self._rejected_activity[reason] = min((1 << 63) - 1, self._rejected_activity[reason] + 1)

        def publish(phase, unit, completed, total, attempt):
            with self._condition:
                generation = self._generations.get(generation_id)
                if (generation is None or generation.state != 'running'
                        or generation.invocation_state != 'running' or not generation.demands):
                    return False
                first = generation.activity is None
                if first:
                    generation.activity = _ActivityCounter()
                    generation.activity_command = command_id
                changed = generation.activity.report(phase, unit, completed, total, attempt, self._clock_ns())
                if first:
                    self._sync_activity(generation)
                elif changed:
                    self._activity_revision += 1
                return changed
        return ProgressReporter(publish, progress if progress is not None else TECHNICAL_PROGRESS, reject)

    def _sync_activity(self, generation):
        previous = generation.activity_runs
        current = {run_id for run_id, _ in generation.demands} if generation.activity is not None else set()
        for run_id in previous - current:
            members = self._activity_index[run_id]
            del members[generation.generation_id]
            if not members:
                del self._activity_index[run_id]
        for run_id in current - previous:
            self._activity_index.setdefault(run_id, {})[generation.generation_id] = generation
        generation.activity_runs = current
        if current or previous:
            self._activity_revision += 1

    def _close_activity(self, generation):
        if generation.activity is not None:
            generation.activity = None
            generation.activity_command = None
            self._sync_activity(generation)

    def capture_activity(self, run_id, offset, limit):
        """Capture at most one page of immutable reports under the condition."""
        members = self._activity_index.get(run_id, {})
        count = len(members)
        stop = min(offset + limit, count)
        selected = islice(members.values(), offset, stop) if offset < count else ()
        rows = tuple((item.activity.published, item.generation_id, item.activity_command, len(item.demands),
                      item.producer[0] if item.producer is not None else None)
            for item in selected)
        return self._activity_revision, self._clock_ns(), rows, stop if stop < count else None

    def has_candidate(self, key, *, completed_eligible):
        if key is None or self._python_activation is None:
            return False
        generation = self._generations.get(self._inflight.get(key))
        cached = completed_eligible and key in self._completed
        active = (generation is not None and generation.state == 'running'
                  and generation.future is not None and not generation.future.done())
        return (cached or active) and python_activation() == self._python_activation

    def join_target(self, key):
        if key is None or not self._activation_matches():
            return None
        generation_id = self._inflight.get(key)
        if generation_id is None:
            return None
        generation = self._generation(generation_id)
        if generation.future.done():
            self._unindex(generation)
        elif self._refresh_demand(generation, monotonic()):
            return generation_id, generation.future
        return None

    def attach(self, generation_id, future, consumer, run):
        generation = self._generation(generation_id)
        # A Future may finish immediately after RunState accepted the join.
        require(generation.future is future and generation.state == 'running'
                and self._inflight.get(generation.work_key) == generation_id
                and consumer not in generation.consumers,
                'Physical work join lost its generation')
        generation.consumers.add(consumer)
        generation.demands[consumer] = run
        if generation.activity is not None:
            self._sync_activity(generation)

    def _stop_demand(self, generation):
        generation.demands.clear()
        generation.demand_interrupted = True
        if generation.state in {'reserved', 'running'}:
            generation.state = 'cancelling'
        self._close_activity(generation)
        self._unindex(generation)

    def _refresh_demand(self, generation, now):
        previous_count = len(generation.demands)
        for consumer, run in tuple(generation.demands.items()):
            if (not run.requests_execution(consumer[1])
                    or run.deadline is not None and now >= run.deadline):
                del generation.demands[consumer]
        if (not generation.demands and generation.state == 'running'
                and not generation.future.done()):
            self._stop_demand(generation)
        elif generation.activity is not None and len(generation.demands) != previous_count:
            self._sync_activity(generation)
        return generation.demands

    def refresh_demand_for_run(self, run_id):
        now = monotonic()
        for generation in self._generations.values():
            if generation.state == 'running' and not generation.future.done() and any(
                    consumer[0] == run_id for consumer in generation.demands):
                self._refresh_demand(generation, now)

    def producer_needed(self, generation_id):
        with self._condition:
            generation = self._generations.get(generation_id)
            return bool(generation and self._refresh_demand(generation, monotonic()))

    def remaining_seconds(self, generation_id):
        with self._condition:
            generation = self._generations.get(generation_id)
            if generation is None:
                return 0.0
            now = monotonic()
            return max((float('inf') if run.deadline is None else max(0.0, run.deadline - now)
                for run in self._refresh_demand(generation, now).values()), default=0.0)

    def begin_authority_read(self, generation_id):
        generation = self._generation(generation_id)
        generation.persistent_authority_read = True
        self._unindex(generation)

    def record_authority_query(self, generation_id, key, query):
        self._generation(generation_id).authority_queries[key] = query

    def protected_accepted_uses(self):
        return {query.accepted_use for generation in self._generations.values()
            for query in generation.authority_queries.values()}

    def observe_completion(self, generation_id, future):
        generation = self._generation(generation_id)
        require(generation.future is future and future is not None and future.done(),
                'Physical work completed with an unexpected Future')
        if generation.observation is None:
            require(generation.invocation_state != 'running',
                'Physical work finished before its invocation accounting')
            completion = error = None
            try:
                completion = future.result()
            except BaseException as failure:
                error = failure
            generation.observation = WorkObservation(completion, error,
                MappingProxyType(dict(generation.authority_queries)), generation.persistent_authority_read,
                invocation_started=generation.invocation_state == 'finished')
            generation.state = 'settling'
            generation.demands.clear()
            self._unindex(generation)
            self._scheduler.release(generation.claims)
            # Covers a Future that was cancelled before it entered the worker.
            self._values.release_working(generation_id)
        return generation.observation

    def acquire_cached(self, key, consumer):
        existing = self._cache_uses.get(consumer)
        if existing is not None:
            require(existing.work_key == key, 'Consumer already holds a different physical result')
            return existing.completion
        if key is None or not self._activation_matches():
            return None
        entry = self._completed.get(key)
        if entry is None:
            return None
        self._cache_uses[consumer] = entry
        entry.uses += 1
        return entry.completion

    def maybe_cache(self, generation_id, consumer, candidate_ok, retained_result_bytes):
        generation = self._generations.get(generation_id)
        if (not candidate_ok or generation is None or generation.producer != consumer
                or consumer not in generation.consumers or not generation.completed_eligible
                or not generation.handoff_confirmed or generation.demand_interrupted
                or generation.persistent_authority_read or generation.observation is None
                or generation.observation.completion is None):
            return
        key = generation.work_key
        if key is None or not self._activation_matches() or key in self._completed:
            return
        completion = generation.observation.completion
        values = (completion.outputs, completion.consumed_basis, completion.qualifications)
        if self._values.references(values):
            return
        size = self._values.size(values)
        if self._cache_bytes + retained_result_bytes + size > self._retained_limit:
            return
        owner = 'cache:' + generation_id
        try:
            self._values.pin_graph(values, owner)
            self._completed[key] = _CacheEntry(key, completion, size, owner)
        except BaseException:
            self._values.release(owner)
            raise
        self._cache_bytes += size

    def detach(self, generation_id, consumer):
        if generation_id is None:
            entry = self._cache_uses.pop(consumer, None)
            if entry is not None:
                entry.uses -= 1
                if not entry.indexed and not entry.uses:
                    self._values.release(entry.owner)
            return
        generation = self._generations.get(generation_id)
        if generation is None:
            return
        generation.consumers.discard(consumer)
        if generation.demands.pop(consumer, None) is not None and generation.activity is not None:
            self._sync_activity(generation)
        if generation.future is not None and generation.future.done():
            if not generation.consumers:
                self.observe_completion(generation_id, generation.future)
                self._release_generation(generation)
        elif not generation.demands and generation.state == 'running':
            self._stop_demand(generation)

    def evict_cache(self):
        for key in tuple(self._completed):
            entry = self._completed.pop(key)
            entry.indexed = False
            self._cache_bytes -= entry.size
            if not entry.uses:
                self._values.release(entry.owner)

    def evict_for_results(self, required, retained):
        if required + retained + self._cache_bytes > self._retained_limit:
            self.evict_cache()

    def cache_statistics(self):
        return {'completed_work': len(self._completed), 'cache_bytes': self._cache_bytes,
                'activity_rejected': dict(self._rejected_activity)}

    def active_count(self):
        return sum(generation.future is not None and not generation.future.done()
            for generation in self._generations.values())

    def has_submission(self, generation_id):
        generation = self._generations.get(generation_id)
        return generation is not None and generation.future is not None

    def has_submissions(self):
        return any(generation.future is not None and generation.observation is None
            for generation in self._generations.values())

    def reap_unattached(self):
        reaped = False
        for generation in tuple(self._generations.values()):
            if (not generation.consumers and generation.future is not None
                    and generation.future.done()):
                self.observe_completion(generation.generation_id, generation.future)
                self._release_generation(generation)
                reaped = True
        return reaped

    def drain(self):
        """Close joins and observe every dispatched Future without waiting."""
        pending = []
        for generation in tuple(self._generations.values()):
            future = generation.future
            if future is None:
                self.abort_start(generation.generation_id)
            elif future.done():
                self.observe_completion(generation.generation_id, future)
                if not generation.consumers:
                    self._release_generation(generation)
            else:
                self._unindex(generation)
                pending.append(future)
        return tuple(pending)
