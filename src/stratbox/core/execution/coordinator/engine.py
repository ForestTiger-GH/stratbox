"""Order execution decisions, external I/O, settlement and failure drain."""
from __future__ import annotations
from collections import deque
from concurrent.futures import Future
from dataclasses import replace
from functools import partial
from threading import Condition, Event, RLock, Thread, current_thread, local
from time import monotonic
from typing import Mapping
from uuid import uuid4
from contextlib import contextmanager
from stratbox.shared.errors import DiagnosticBuffer, DiagnosticLocation, StratboxError, StratboxValueError
from stratbox.shared.errors.failures import ExecutionFailure, DiagnosticReference as _DiagnosticReference
from stratbox.core.observability.diagnostics import normalize_exception
from stratbox.core.execution.admission.binding import AdmissionContext
from stratbox.core.execution.admission.plans import inspect_plan, snapshot_plan, replace_record, AdmissionRejected
from stratbox.core.execution.values.owned import seal_plan_inputs
from stratbox.core.execution.acceptance.uses import unsuccessful
from stratbox.core.limits import BudgetMeter
from stratbox.shared.data.materials.carriers import staged_references

from stratbox.core.execution.state.run import RunState
from stratbox.core.execution.state.snapshots import ProgressGroup, WorkloadSnapshot
from stratbox.core.execution.progress import ProgressSnapshot, project_progress, validate_progress_query
from stratbox.core.execution.state.transitions import StateProtocolError, is_active, is_terminal, is_usable_completion
from stratbox.core.execution.values.generations import _WorkGeneration
from stratbox.core.execution.runner.invocation import prepare_parameters
from stratbox.core.execution.acceptance.validation import validate as _validate
from stratbox.core.execution.graph.expressions import resolve, scope_origin
from stratbox.core.execution.results import RunHandle, RunResult
from stratbox.core.observability.diagnostics.registry import DiagnosticScope
from stratbox.core.observability.journal.envelope import FactContext, fact_data
from stratbox.core.execution.coordinator.context import make_context
from stratbox.core.execution.coordinator.synchronization import synchronized, outside


class Coordinator:
    def __init__(self, *, settings, journal, evidence, values, staging, scheduler,
                 build_identity, error_catalog, catalog_identity, cleanup):
        self.settings = settings
        self.journal, self.evidence = journal, evidence
        self.error_catalog, self.catalog_identity = error_catalog, catalog_identity
        self.build_identity = build_identity
        self._condition = Condition(RLock())
        self._state, self._failure = 'running', None
        self._closed_event, self._worker_local = Event(), local()
        self._admitting = self._admission_pauses = 0
        self._admission_commits = {}
        self._resource_users = {}
        self._cleanup = cleanup
        self._cleanup_failures = ()
        self._runs, self._order = {}, deque()
        self._values, self.staging, self.scheduler = values, staging, scheduler

    def start(self):
        """Start only after the composition root has installed all owner ports."""
        self._thread = Thread(target=self._coordinate, name='stratbox-coordinator', daemon=True)
        self._thread.start()

    @synchronized
    def _diagnostic(self, run, value, task=None, *, stage='execution', scope=None, context=None, cause_refs=(), outcome='failed'):
        return self.diagnostics.normalize(self._diagnostic_scope(run, task, stage=stage, scope=scope),
            value, context=context, cause_refs=cause_refs, outcome=outcome)


    @synchronized
    def _record_failure(self, run, error, task=None, *, stage='execution', scope=None, emergency=False, emit=True, return_occurrence=False):
        return self.diagnostics.record(self._diagnostic_scope(run, task, stage=stage, scope=scope),
            error, emergency=emergency, emit=emit, return_occurrence=return_occurrence)


    @synchronized
    def _retain_diagnostic(self, run, occurrence, task=None, *, scope=None, emergency=False, emit=True):
        view = self._diagnostic_scope(run, task, scope=scope,
            location=getattr(occurrence, 'location', None))
        return self.diagnostics.retain(view, occurrence, emergency=emergency, emit=emit)


    @synchronized
    def _findings(self, run, values, task=None, *, scope=None):
        return self.diagnostics.findings(self._diagnostic_scope(run, task, scope=scope), values)


    @synchronized
    def _scope_diagnostic(self, run, scope, key, value, *, context=None, cause_refs=()):
        """Establish a scope violation once; polling keeps its original identity.

        Keys are bounded by admitted graph constraints. Discarded diagnostics keep
        only compact references, so assessment cannot bypass the run byte budget.
        """
        cache_key = (scope.scope_id, key)
        if cache_key not in run.scope_failures:
            if isinstance(value, BaseException):
                occurrence = self._record_failure(run, value, scope=scope, stage='acceptance')
            else:
                occurrence = self._diagnostic(run, value, scope=scope, stage='acceptance',
                    context=context, cause_refs=cause_refs)
                self._retain_diagnostic(run, occurrence, scope=scope)
            run.scope_failures[cache_key] = (run.diagnostics.get(occurrence.diagnostic_id) or
                _DiagnosticReference(occurrence.diagnostic_id, occurrence.code))
        return run.scope_failures[cache_key]


    @synchronized
    def _fact(self, run, kind, task=None, output_name=None, scope_id=None,
              reservation_id=None, physical_id=None, raise_on_failure=False, **data):
        terminal = kind in {'run.finished', 'work.finished', 'work.reused', 'work.consumer_finished'}
        service_fact = terminal or kind in {'run.admitted', 'run.started', 'work.started', 'work.joined'}
        protected_terminal = terminal and (task.runtime.capacity_reserved if task is not None else run.runtime.capacity_reserved)
        if run.journal_failed and not protected_terminal:
            return None
        if task is not None and output_name in task.output_uses:
            data.update(task.output_uses[output_name].fact())
        context, reservation_id = self._fact_context(run, task, data, scope_id=scope_id,
            output_name=output_name, physical_id=physical_id, service_fact=service_fact,
            reservation_id=reservation_id)
        if terminal:
            data['journal_failed'] = run.journal_failed
            data['diagnostic_details_status'] = 'publication_failed' if run.journal_failed else 'retained'
        try:
            with outside(self._condition):
                fact = self.facts.append(context, kind, output_name=output_name,
                    reservation_id=reservation_id, **data)
        except Exception as error:
            self._fact_failure(run, kind, task, error, reservation_id=reservation_id,
                raise_on_failure=raise_on_failure)
            return None
        confirmed = protected_terminal or kind == 'work.started'
        return fact if confirmed or not run.journal_failed else None

    @synchronized
    def _commit_acceptance(self, run, kind, task=None, *, commit_id, records,
                           scope_id=None, reservation_id=None, **data):
        """Confirm command or scope outputs before offering their group fact."""
        if run.journal_failed:
            return None
        context, reservation_id = self._fact_context(run, task, data,
            scope_id=scope_id, reservation_id=reservation_id)
        with outside(self._condition):
            try:
                fact = self.acceptance_commit(commit_id=commit_id, records=records, kind=kind,
                    run_id=context.run_id, scope_id=context.scope_id, command_id=context.command_id,
                    physical_work_id=context.physical_work_id, attempt_id=context.attempt_id,
                    data=fact_data(context, data), reservation_id=reservation_id)
            except Exception as error:
                self.facts.record_publication_failure()
                failure = error
            else:
                self.facts.observe_committed(fact, error_catalog=context.catalog)
                return fact
        self._fact_failure(run, kind, task, failure, reservation_id=reservation_id,
            acceptance_unknown=getattr(failure, 'outcome', None) == 'unknown')
        return None

    def _fact_context(self, run, task, data, *, scope_id, reservation_id,
                      output_name=None, physical_id=None, service_fact=False):
        command = getattr(getattr(task, 'spec', None), 'command', None)
        metadata = {'catalog_identity': getattr(run.binding, 'catalog_identity', None)}
        if task is not None:
            metadata.update(action_id=getattr(command, 'id', None),
                action_kind='command' if command else getattr(task.spec, 'kind', 'command'),
                origin=task.descriptor.origin)
            dependencies = tuple(getattr(task.spec, 'deps', ()))
            metadata['dependency_count' if service_fact else 'dependencies'] = (
                len(dependencies) if service_fact else dependencies)
            if task.binding is not None:
                metadata['binding_id'] = task.binding.binding_id
            if command is not None:
                metadata['action_stage'] = command.action_stage
                if output_name is not None:
                    metadata['data_stage'] = command.data_stages.get(output_name)
        elif 'origin' not in data:
            tasks = [run.tasks[key] for key in run.root_ids] if run.root_ids else list(run.tasks.values())
            metadata['origin'] = 'notification' if tasks and all(item.descriptor.origin == 'notification' for item in tasks) else 'data'
        physical_id = physical_id if physical_id is not None else getattr(task, 'physical_id', None)
        context = FactContext(run.run_id,
            scope_id if scope_id is not None else getattr(getattr(task, 'spec', None), 'scope_id', ''),
            getattr(command, 'id', None), physical_id, physical_id + ':1' if physical_id else None,
            metadata, run.error_catalog)
        if reservation_id is None:
            if task is not None and task.runtime.capacity_reserved:
                reservation_id = run.run_id + ':' + task.spec.task_id
            elif run.runtime.capacity_reserved:
                reservation_id = 'plan:' + run.run_id
        return context, reservation_id

    def _fact_failure(self, run, kind, task, error, *, reservation_id,
                      acceptance_unknown=False, raise_on_failure=False):
        active = any(item.state in {'running', 'waiting_shared'} for item in run.tasks.values())
        structural = kind in {'instance.admitted', 'map.completed', 'collection.completed', 'iteration.assessed'}
        structural |= kind == 'binding.resolved' and (reservation_id or '').startswith('instance:')
        if not structural and not active and not run.effect_ids and not run.started_work:
            raise error
        run.mark_journal_failure(acceptance_unknown=acceptance_unknown)
        cause = self._record_failure(run, error, task, stage='journal', emergency=True, emit=False)
        statuses = tuple(getattr(self.effects.cached(key), 'status', 'unknown') for key in run.effect_ids)
        status = 'unknown' if 'unknown' in statuses else 'confirmed' if 'confirmed' in statuses else 'rejected' if statuses else 'none'
        self._retain_diagnostic(run, self._diagnostic(run, 'journal.publication_failed', task, stage='journal',
            context={'event_kind': kind, 'stage': 'append', 'effect_status': status},
            cause_refs=(cause.diagnostic_id,), outcome='unknown'
                if status == 'unknown' or run.acceptance_unknown else 'failed'),
            task, emergency=True, emit=False)
        if raise_on_failure:
            outcome = 'unknown' if getattr(error, 'outcome', None) == 'unknown' else 'failed'
            raise ExecutionFailure('journal.publication_failed', outcome=outcome) from error


    @property
    def state(self):
        with self._condition: return self._state


    @property
    def failure(self):
        with self._condition: return self._failure

    @property
    def cleanup_failures(self):
        with self._condition:
            return self._cleanup_failures


    @property
    def _closing(self): return self._state != "running"


    @property
    def _stopped(self): return self._closed_event.is_set()


    def observer_status(self):
        return None if self._observer_dispatcher is None else self._observer_dispatcher.status()


    def value_statistics(self):
        """Bounded ownership counters; inspecting them never visits payloads."""
        with self._values._lock:
            return {'resident_bytes': self._values.resident_bytes,
                'working_bytes': self._values.working_bytes,
                'peak_resident_bytes': self._values.peak_resident_bytes,
                'peak_working_bytes': self._values.peak_working_bytes,
                'peak_owned_bytes': self._values.peak_owned_bytes,
                'sealed_values': self._values.sealed_values,
                'exact_identity_passes': self._values.identity_passes,
                'live_values': len(self._values._entries), 'owners': len(self._values._owners)}


    def wait_closed(self, timeout=None):
        with self._condition:
            if self._reentrant_close():
                raise ExecutionFailure("execution.reentrant_wait")
        return self._closed_event.wait(timeout)

    def _reentrant_close(self):
        thread = current_thread()
        return (thread is self._thread or getattr(self._worker_local, 'active', False)
            or thread in self._resource_users)

    @contextmanager
    def resource_access(self, *, require_running=True):
        """Keep resource cleanup behind an in-progress host operation."""
        thread = current_thread()
        with self._condition:
            running = self._state == 'running'
            if running:
                self._resource_users[thread] = self._resource_users.get(thread, 0) + 1
            elif require_running:
                code = 'execution.service_failed' if self._state == 'failed' else 'execution.service_closed'
                raise ExecutionFailure(code)
        try:
            yield running
        finally:
            if running:
                with self._condition:
                    remaining = self._resource_users[thread] - 1
                    if remaining:
                        self._resource_users[thread] = remaining
                    else:
                        del self._resource_users[thread]
                    self._condition.notify_all()


    def _check_accepting(self):
        if self._state == "failed": raise ExecutionFailure("execution.service_failed")
        if self._state != "running": raise ExecutionFailure("execution.service_closed")
        if self._admission_pauses: raise ExecutionFailure('execution.admission_paused')


    @property
    def active_physical_count(self):
        with self._condition:
            return sum(generation.future is None or not generation.future.done()
                for generation in self.work.generations.values())


    @property
    def quiescent(self):
        with self._condition:
            return not self._admitting and not any(not run.future.done() for run in self._runs.values())


    @contextmanager
    def admission_pause(self, *, timeout=None):
        """Drain admitted work and hold a stable, reversible admission barrier.

        Unknown durable effects remain evidence. This waits for actual worker
        settlement, without closing the service or discarding open results.
        """
        from math import isfinite
        if timeout is not None and (type(timeout) not in (int, float) or not isfinite(timeout) or timeout < 0):
            raise StratboxValueError('execution.invalid_timeout')
        if current_thread() is self._thread or getattr(self._worker_local, 'active', False):
            raise ExecutionFailure('execution.reentrant_wait')
        deadline = None if timeout is None else monotonic() + timeout
        with self._condition:
            if self._state != 'running':
                raise ExecutionFailure('execution.service_closed')
            self._admission_pauses += 1
        try:
            with self._condition:
                while not self.quiescent:
                    if self._state != 'running':
                        raise ExecutionFailure('execution.service_closed')
                    remaining = None if deadline is None else deadline - monotonic()
                    if remaining is not None and remaining <= 0:
                        raise ExecutionFailure('execution.quiescence_timeout')
                    self._condition.wait(remaining)
                if self._state != 'running':
                    raise ExecutionFailure('execution.service_closed')
            with self.resource_access():
                yield self
        finally:
            with self._condition:
                self._admission_pauses -= 1
                self._condition.notify_all()


    def submit(self, plan, *, timeout=None, expected_catalog=None, catalog_snapshot=None):
        from math import isfinite
        if timeout is not None and (type(timeout) not in (int,float) or not isfinite(timeout) or timeout < 0):
            raise StratboxValueError("execution.invalid_timeout")
        selected_errors = catalog_snapshot.errors if catalog_snapshot is not None else self.error_catalog
        if catalog_snapshot is not None:
            if expected_catalog is not None and expected_catalog != catalog_snapshot.identity:
                raise ExecutionFailure('plan.catalog_mismatch')
            expected_catalog = catalog_snapshot.identity
        with self._condition:
            self._check_accepting()
            if len(self._runs)+self._admitting >= self.settings.max_open_runs: raise ExecutionFailure("admission.open_runs")
            pending = sum(not run.started and not run.future.done() for run in self._runs.values())
            if pending+self._admitting >= self.settings.max_pending_runs: raise ExecutionFailure("admission.pending_runs")
            self._admitting += 1
        reservation = None
        stage_owner = None
        value_owner = 'admission:' + uuid4().hex
        run = None
        accepted = False
        try:
            footprint = inspect_plan(plan,max_nodes=self.settings.max_plan_nodes,max_bytes=self.settings.max_plan_bytes)
            with self._condition:
                self._check_accepting()
                self.admission.reserve(footprint.nodes,footprint.bytes)
                reservation = footprint
            # No service lock is held while scientific literals are copied.
            owned = snapshot_plan(plan, max_bytes=self.settings.max_plan_bytes)
            actual = inspect_plan(owned,max_nodes=self.settings.max_plan_nodes,max_bytes=self.settings.max_plan_bytes)
            from stratbox.actions.plan.seal import verify_plan
            try:
                owned = verify_plan(owned, expected_build=self.build_identity,
                    expected_catalog=expected_catalog if expected_catalog is not None else self.catalog_identity,
                    capacities={**dict(self.settings.capacities), 'worker': self.settings.max_workers})
                if catalog_snapshot is not None:
                    from stratbox.actions.plan.binding import validate_catalog_binding
                    validate_catalog_binding(owned, catalog_snapshot)
            except ValueError as error:
                raise ExecutionFailure(normalize_exception(error,catalog=selected_errors,
                    location=DiagnosticLocation(action_id=getattr(plan,'action_id',None),stage='admission'))[-1]) from error
            with self.resource_access():
                binding = self.admission.bind(owned)
            with self._condition:
                self._check_accepting()
            self.admission.admit(AdmissionContext('plan', owned, binding,
                claims=self.admission.claims(owned), obligations=self.admission.obligations(owned)),
                catalog=selected_errors)
            seal_plan_inputs(self._values, owned, value_owner)
            owned_references = tuple(staged_references(owned))
            actual = inspect_plan(owned,max_nodes=self.settings.max_plan_nodes,max_bytes=self.settings.max_plan_bytes)
            with self._condition:
                self._check_accepting()
                if actual.nodes > footprint.nodes or actual.bytes > footprint.bytes:
                    self.admission.reserve(max(0,actual.nodes-footprint.nodes),max(0,actual.bytes-footprint.bytes))
                    from stratbox.core.execution.admission.plans import PlanFootprint
                    reservation = PlanFootprint(max(actual.nodes,footprint.nodes),max(actual.bytes,footprint.bytes))
                ids = [task.task_id for task in owned.tasks]
                if len(ids) != len(set(ids)): raise ExecutionFailure("plan.duplicate_task")
                durations = [value for value in (timeout, self.settings.run_limits.seconds) if value is not None]
                run = RunState(value_owner.split(':', 1)[1], owned,
                    deadline=monotonic()+min(durations) if durations else None,
                    binding=binding, provider_references={item.role: item for item in binding.providers},
                    catalog_snapshot=catalog_snapshot, error_catalog=selected_errors)
                run.register_initial(owned.tasks)
                run.runtime.diagnostics = DiagnosticBuffer(capacity=self.settings.diagnostic_capacity,
                    max_bytes=self.settings.max_diagnostic_bytes,factory=lambda value:self._diagnostic(run,value))
                self.admission.verify_providers(run)
                # Deadline belongs to active logical demand. A producer's run
                # clock cannot terminate another consumer of its generation.
                run.runtime.meter = BudgetMeter(replace(self.settings.run_limits, seconds=None))
                for task in run.tasks.values():
                    if set(getattr(task.spec,"deps",()))-run.tasks.keys(): raise ExecutionFailure("plan.unknown_dependency")
                    for resource,amount in self.scheduler.claims(task.spec).items():
                        if amount > self.scheduler.capacity(resource): raise ExecutionFailure('resource.impossible_claim', context={"subject":resource})
                stage_owner = "admission:" + run.run_id
                self.staging.pin(owned_references, stage_owner)
                # Admission has reserved its commit before the mandatory append.
                # Close drains this reservation; uncommitted input snapshots can
                # still be rejected without delaying shutdown.
                self._admission_commits[run.run_id] = run
                self.admission.reserve_plan(run)
                self._fact(run,"run.admitted", intent_id=owned.intent_id,
                    plan_identity=owned.fingerprint, binding_id=binding.binding_id,
                    catalog_identity=owned.catalog_identity,
                    runtime_activation_id=binding.runtime_activation_id)
                run.runtime.plan = replace_record(owned, tasks=())
                run.runtime.admission_nodes, run.runtime.admission_bytes = reservation.nodes, reservation.bytes
                self._runs[run.run_id] = run
                if self._state == 'failed':
                    cause = self._record_failure(run, ExecutionFailure(self._failure),
                        stage='coordinator', emergency=True, emit=False)
                    run.record_failure_refs((cause.diagnostic_id,))
                accepted = True
                self._order.append(run.run_id)
                reservation = None
                stage_owner = None
                self._condition.notify_all()
                return self._handle(run)
        except AdmissionRejected as error:
            raise ExecutionFailure(normalize_exception(error,catalog=selected_errors,location=DiagnosticLocation(stage='admission'))[-1]) from error
        finally:
            with self._condition:
                try:
                    if not accepted and run is not None:
                        self.admission.release_plan(run)
                finally:
                    self._admitting -= 1
                    self._admission_commits.pop(value_owner.split(':', 1)[1], None)
                    if reservation is not None:
                        self.admission.unreserve(reservation.nodes, reservation.bytes)
                    if stage_owner is not None:
                        self.staging.release(stage_owner)
                    if not accepted:
                        self._values.release(value_owner)
                    self._condition.notify_all()


    def run(self, plan, *, timeout=None, expected_catalog=None, catalog_snapshot=None):
        return self.submit(plan, timeout=timeout, expected_catalog=expected_catalog,
            catalog_snapshot=catalog_snapshot).result()


    def _lookup(self, run_id):
        with self._condition:
            return self._runs[run_id]


    def status(self, run_id):
        return self._run_snapshot(self._lookup(run_id))

    @synchronized
    def workload_snapshot(self, run_id: str) -> WorkloadSnapshot:
        return self._runs[run_id].workload_snapshot()

    def progress(
        self, run_id: str, *, group_by: ProgressGroup | None, key: str | None,
        offset: int, limit: int,
    ) -> ProgressSnapshot:
        validate_progress_query(group_by, key, offset, limit)
        with self._condition:
            captured = self._runs[run_id].capture_progress(group_by, key, offset, limit)
        return project_progress(captured)


    def cancel(self, run_id, scope_id=None):
        return self._cancel_run(self._lookup(run_id), scope_id)


    def result(self, run_id, timeout=None):
        return self._lookup(run_id).future.result(timeout)


    def _release_claims(self, task):
        self.scheduler.release(task.runtime.claims)
        task.runtime.claims = {}


    def _pin(self, values, owner):
        self.staging.pin(self._values.references(values), owner)
        try:
            self._values.pin_graph(values, owner)
        except BaseException:
            self.staging.release(owner)
            raise


    def _release(self, owner):
        try:
            self.staging.release(owner)
        finally:
            self._values.release(owner)


    def _terminal_error(self, run, task, error, *, stage='execution', outcome=None):
        finding = self._record_failure(run, error, task, stage=stage)
        if is_terminal(task.state):
            return
        if outcome is None:
            reported = getattr(error, 'outcome', 'failed')
            outcome = reported if reported in {'failed', 'cancelled', 'unknown'} else 'failed'
        if task.physical_outcome == 'unknown':
            outcome = 'unknown'
        run.finish_task(task.spec.task_id, outcome, reason='operation_failure', findings=(finding,))


    def _settled_task(self, run, task):
        """Close the observed attempt and release its logical demand."""
        from stratbox.core.execution.inputs.canonical import release_restored_inputs

        runtime = task.runtime
        owner = run.run_id + ':' + task.spec.task_id
        try:
            if task.reused or task.physical_id is not None:
                self._fact(run, 'work.reused' if task.reused else 'work.finished'
                    if task.physical_producer or task.start_confirmed else 'work.consumer_finished',
                    task, outcome=task.state, physical_outcome=task.physical_outcome,
                    diagnostic_refs=tuple(item.diagnostic_id for item in task.findings[:32]),
                    diagnostic_count=len(task.findings), diagnostic_refs_truncated=len(task.findings) > 32)
        finally:
            release_restored_inputs(task, condition=self._condition)
            for prefix in ('input:', 'acceptance:', 'plan-input:'):
                self._release(prefix + owner)
            runtime.owned_inputs = runtime.accepted_snapshot = runtime.bound_parameters = None
            runtime.physical_completion = None
            runtime.authority_queries.clear()
            runtime.input_keys.clear()
            run.release_task_future(task.spec.task_id)
            generation = self.work.generations.get(task.generation_id)
            if generation is not None:
                demand = (run.run_id, task.spec.task_id)
                generation.demands.pop(demand, None)
                generation.consumers.discard(demand)
                if not generation.consumers and generation.future.done():
                    self._release('producer:' + generation.generation_id)
                    self.work.generations.pop(generation.generation_id, None)
            self.admission.release_completion(run, task)


    def _submit_worker(self, task, phase, claims, operation, *args):
        for resource, amount in claims.items():
            self.scheduler.used[resource] = self.scheduler.used.get(resource, 0) + amount
        task.runtime.claims = claims
        try:
            future = self.scheduler.submit(phase, claims, self._after_handoff, operation, args)
        except BaseException:
            self._release_claims(task)
            raise
        future.add_done_callback(lambda _future: self._wake())
        return future


    def _after_handoff(self, operation, args):
        # The worker may start in the pool immediately. Its first read of the
        # task must follow the coordinator's installation of the handoff.
        with self._condition:
            pass
        return operation(*args)


    def _observe_work(self, run, task):
        runtime = task.runtime
        generation = self.work.generations.get(task.generation_id)
        if generation is not None:
            generation.state = 'settling'
            if self.work.inflight.get(task.work_key) is generation:
                self.work.inflight.pop(task.work_key)
            runtime.authority_queries.update(generation.authority_queries)
            runtime.persistent_authority_read |= generation.persistent_authority_read
        if task.physical_producer:
            self._release_claims(task)
        future = task.future
        try:
            completion = future.result()
        except Exception as error:
            run.observe_physical_completion(task.spec.task_id, future, None)
            policy = task.spec.command.logical_output
            if task.work_key is not None and not task.physical_producer and policy.kind == 'acquisition':
                from stratbox.core.materials.acquisition import rebind_acquisition_failure
                error = rebind_acquisition_failure(error, task.owned_inputs.get(policy.input_name))
            self._terminal_error(run, task, error)
            self._settled_task(run, task)
        else:
            run.observe_physical_completion(task.spec.task_id, future, completion.outcome, completion)


    def _cache_completion(self, task, candidate):
        generation = self.work.generations.get(task.generation_id)
        if (not task.physical_producer or not task.work_key or generation is None
                or candidate.outcome != 'succeeded' or candidate.findings
                or not task.spec.command.reuse.completed_eligible or task.runtime.persistent_authority_read
                or not self.work.activation_matches()
                or task.work_key in self.work.completed):
            return
        physical = generation.future.result()
        values = (physical.outputs, physical.consumed_basis, physical.qualifications)
        if self._values.references(values):
            return
        amount = self._values.size(values)
        if self.work.cache_bytes + self.work.retained_bytes + amount <= self.settings.max_retained_bytes:
            owner = 'cache:' + task.work_key
            try:
                self._values.pin_graph(values, owner)
            except BaseException:
                self._values.release(owner)
                raise
            self.work.completed[task.work_key] = physical
            self.work.cache_bytes += amount


    def _complete_acceptance(self, run, task):
        task_id = task.spec.task_id
        owner = 'output:' + run.run_id + ':' + task_id
        candidate = None
        token = None
        fact = None
        effective_outcome = None
        self._release_claims(task)
        try:
            candidate = task.future.result()
            findings = self._findings(run, candidate.findings, task)
            if run.deadline is not None and monotonic() >= run.deadline:
                run.request_cancel()
            # Diagnostic retention can release the condition. Select the final
            # candidate only after it returns, before reserving exact members.
            effective_outcome = ('cancelled' if (run.cancel.is_set() or task.cancelled)
                and candidate.outcome != 'unknown' and task.physical_outcome != 'unknown'
                else candidate.outcome)
            if run.journal_failed:
                effective_outcome = 'unknown' if effective_outcome == 'unknown' else 'failed'
                run.finish_task(task_id, effective_outcome, reason='operation_failure', findings=findings)
                return
            selected = candidate.select(task, effective_outcome)
            publication = self.acceptance.build_publication(run, task, selected, findings)
            if publication is None:
                run.finish_task(task_id, selected.outcome, reason='validated_empty', findings=findings)
            else:
                self._pin(selected.outputs, owner)
                token = run.reserve_commit(task_id, publication.commit_id)
                fact = self.acceptance.publish(run, task, publication)
                confirmed = self.acceptance.confirmed(publication, fact)
                if not run.commit_is_current(task_id, token):
                    raise StateProtocolError('Confirmed acceptance lost its reservation')
                self.acceptance.apply(confirmed)
                run.finish_task(task_id, selected.outcome, reason='confirmed', token=token,
                    findings=findings, outputs=confirmed.outputs, output_uses=confirmed.output_uses,
                    output_records=confirmed.output_records, accepted_keys=confirmed.accepted_keys)
        except StateProtocolError:
            raise
        except Exception as error:
            if fact is not None or is_terminal(task.state):
                raise
            self._release(owner)
            if token is None:
                self._terminal_error(run, task, error,
                    outcome='unknown' if effective_outcome == 'unknown' else None)
            else:
                unknown = getattr(error, 'outcome', None) == 'unknown'
                finding = self._record_failure(run, error, task)
                if unknown:
                    run.mark_acceptance_unknown()
                outcome = 'unknown' if unknown or effective_outcome == 'unknown' or task.physical_outcome == 'unknown' else 'failed'
                run.finish_task(task_id, outcome, reason='commit_unknown' if unknown else 'commit_refused',
                    token=token, findings=(finding,))
        finally:
            if is_terminal(task.state):
                try:
                    self.acceptance.release_prepared(run, task)
                except Exception as error:
                    self._record_failure(run, error, task, stage='acceptance.cleanup', emergency=True, emit=False)
                try:
                    if candidate is not None and not run.journal_failed:
                        self._cache_completion(task, candidate)
                except Exception as error:
                    self._record_failure(run, error, task, stage='cache', emergency=True, emit=False)
                self._settled_task(run, task)


    def _settle(self):
        for run in tuple(self._runs.values()):
            if run.future.done():
                continue
            for task in tuple(run.tasks.values()):
                if task.state not in {'preparing_inputs', 'running', 'waiting_shared',
                                      'awaiting_acceptance', 'accepting'}:
                    continue
                runtime = task.runtime
                task_id = task.spec.task_id
                if task.state == 'preparing_inputs':
                    future = task.future
                    if not future.done():
                        continue
                    self._release_claims(task)
                    try:
                        prepared = future.result()
                    except Exception as error:
                        self._terminal_error(run, task, error)
                        self._settled_task(run, task)
                    else:
                        run.inputs_prepared(task_id, future, prepared)
                    continue
                if task.state in {'running', 'waiting_shared'} and task.future.done():
                    self._observe_work(run, task)
                if task.state == 'awaiting_acceptance':
                    if self.scheduler.used.get('worker', 0) >= self.settings.max_workers:
                        continue
                    try:
                        future = self._submit_worker(task, 'acceptance', {'worker': 1},
                            self.acceptance.prepare, run, task, runtime.physical_completion,
                            self.acceptance.snapshot_for(run, task))
                    except Exception as error:
                        self._terminal_error(run, task, error)
                        self._settled_task(run, task)
                    else:
                        run.begin_acceptance(task_id, future)
                    continue
                if task.state == 'accepting' and task.future.done():
                    self._complete_acceptance(run, task)


    def _finish(self, run):
        run.begin_finish()
        effects, unresolved = self._result_effects(run)
        roots = [run.tasks[key] for key in run.root_ids]
        required_roots = [task for task in roots if task.descriptor.required]
        if self._uncertain(run, effects, unresolved) or any(task.state == 'unknown' for task in required_roots):
            outcome = 'unknown'
        elif run.cancel.is_set():
            outcome = 'cancelled'
        elif any(not is_usable_completion(task.state) and task.state != 'skipped' for task in required_roots):
            outcome = 'failed'
        else:
            outcome = 'partial' if any(task.state == 'partial' for task in required_roots) else 'succeeded'
        scopes = {scope.scope_id: scope for scope in (*getattr(run.plan, "scopes", ()), *run.extra_scopes)}
        available = {}
        visiting = set()
        def settle_scope(scope):
            if scope.scope_id in run.scopes: return run.scopes[scope.scope_id]
            if scope.scope_id in visiting: raise ExecutionFailure("scope.cycle")
            visiting.add(scope.scope_id)
            child_states = tuple(settle_scope(scopes[key]) for key in scope.required_scopes)
            children_ok = all(is_usable_completion(state) for state in child_states)
            required = [run.tasks[key] for key in scope.required_tasks if key in run.tasks]
            values, errors, pending = self.scopes.assess(run, scope)
            waiting, findings = self.scopes.obligations(run, scope, scope.required_effects)
            accepted = {name: value for name, value in values.items() if name not in errors and name not in pending}
            published = self.scopes.publish(run, scope, tuple(accepted))
            available[scope.scope_id] = {} if published is False else accepted
            partial = any(t.state == "partial" for t in required) or "partial" in child_states
            good_tasks = all(is_usable_completion(t.state) for t in required)
            state = ("partial" if partial else "succeeded") if children_ok and good_tasks and not errors and not pending and not waiting and not findings and (not partial or scope.acceptance.partial_allowed) else "failed"
            if published is False:
                state = 'unknown' if run.acceptance_unknown else 'failed'
            elif state == 'failed':
                state = unsuccessful((*child_states, *(task.state for task in required), 'failed'))
            own = self._findings(run,
                (*[item for codes in errors.values() for item in codes], *findings), scope=scope)
            causes = tuple(dict.fromkeys((
                *(item.diagnostic_id for item in own),
                *(ref for key in scope.required_scopes for ref in run.scope_failure_refs.get(key, ())),
                *(item.diagnostic_id for task in required if not is_usable_completion(task.state)
                    for item in task.findings))))[:32]
            causes = () if is_usable_completion(state) else causes
            self._fact(run, "scope.completed", scope_id=scope.scope_id, action_id=scope.action_id,
                action_kind=scope.kind, parent_scope_id=scope.parent_id, required_scopes=scope.required_scopes, outcome=state,
                origin=scope_origin(run,scope), diagnostic_refs=causes,
                action_stage=scope.action_stage)
            run.record_scope_outcome(scope.scope_id, state, causes)
            visiting.remove(scope.scope_id)
            return state
        for scope in scopes.values(): settle_scope(scope)
        root_scopes = [scope for scope in scopes.values() if scope.parent_id is None and scope.required]
        if any(not is_usable_completion(run.scopes[scope.scope_id]) for scope in root_scopes) and outcome not in {"unknown", "cancelled"}:
            outcome = "failed"
        if outcome != 'succeeded':
            run.record_failure_refs(tuple(dict.fromkeys((
                *(ref for scope in root_scopes for ref in run.scope_failure_refs.get(scope.scope_id, ())),
                *(item.diagnostic_id for task in roots
                    if task.spec.required and task.state not in {'succeeded', 'skipped'}
                    for item in task.findings))))[:32])
        outputs = {}
        accepted_names = set().union(*(available[scope.scope_id].keys() for scope in root_scopes)) if root_scopes else set(run.plan.outputs)
        for name, reference in run.plan.outputs.items():
            if name in accepted_names:
                try: outputs[name] = resolve(run, reference)
                except (KeyError, AttributeError): pass
        if self._uncertain(run, effects, unresolved):
            outcome = 'unknown'
        if run.journal_failed:
            outcome = self._journal_failure(run, outcome)
            outputs = {}
        amount = self._values.size(outputs)
        if self.work.retained_bytes + self.work.cache_bytes + amount > self.settings.max_retained_bytes:
            for key in self.work.completed:
                self._values.release('cache:' + key)
            self.work.completed.clear()
            self.work.cache_bytes = 0
        if self.work.retained_bytes + amount > self.settings.max_retained_bytes:
            outputs, amount = {}, 0
            if outcome != 'unknown':
                outcome = 'failed'
            occurrence = self._diagnostic(run, 'value.retention_capacity_exhausted', stage='retention')
            self._retain_diagnostic(run, occurrence)
            run.record_failure_refs((occurrence.diagnostic_id,))
        try:
            result = self._make_result(run, outcome, outputs, amount, effects, unresolved)
        except Exception as error:
            self._release('result:' + run.run_id)
            failure = self._record_failure(run, error, stage='retention', emergency=True, emit=False)
            run.record_failure_refs((failure.diagnostic_id,))
            if outcome != 'unknown':
                outcome = 'failed'
            amount = 0
            result = self._make_result(run, outcome, {}, amount, effects, unresolved)
        run.runtime.result_keys = frozenset(result._accepted_keys)
        try:
            self._retire_run(run)
            self._fact(run, 'run.finished', outcome=outcome, diagnostic_refs=run.failure_refs,
                diagnostic_count=len(run.diagnostics) + getattr(run.diagnostics, 'omitted_count', 0))
            if run.journal_failed:
                self._release('result:' + run.run_id)
                outcome = self._journal_failure(run, outcome)
                amount = 0
                result = self._make_result(run, outcome, {}, amount, effects, unresolved)
        except BaseException:
            run.runtime.result_keys = frozenset()
            self._release('result:' + run.run_id)
            raise
        try:
            self.admission.release_plan(run)
        except Exception as error:
            self._record_failure(run, error, stage='retention.cleanup', emergency=True, emit=False)
        self.work.retained_bytes += amount
        run.finish(result)
        run.runtime.result_keys = frozenset()
        self._condition.notify_all()


    def _journal_failure(self, run, outcome):
        refs = tuple(item.diagnostic_id for item in run.diagnostics if item.code == 'journal.publication_failed')[-32:]
        if refs:
            run.record_failure_refs(refs)
        return 'unknown' if outcome == 'unknown' or run.acceptance_unknown else 'failed'


    @staticmethod
    def _uncertain(run, effects, unresolved):
        return run.acceptance_unknown or unresolved or any(receipt.status == 'unknown' for receipt in effects.values())


    def _retire_run(self, run, *, emergency=False):
        from stratbox.core.execution.inputs.canonical import release_restored_inputs

        for task in run.tasks.values():
            try:
                self.admission.release_completion(run, task)
            except Exception as error:
                if not emergency:
                    raise
                self._record_failure(run, error, task, stage='drain', emergency=True, emit=False)
            owner = run.run_id + ':' + task.spec.task_id
            for prefix in ('output:', 'input:', 'acceptance:', 'plan-input:'):
                self._release(prefix + owner)
            release_restored_inputs(task, condition=self._condition)
            runtime = task.runtime
            runtime.owned_inputs = runtime.bound_parameters = runtime.accepted_snapshot = None
            runtime.physical_completion = None
            run.release_task_future(task.spec.task_id)
            runtime.input_keys.clear()
            runtime.authority_queries.clear()
            run.compact_task(task.spec.task_id, final=True)
        self.admission.compact(run)
        self._release('admission:' + run.run_id)
        run.compact_run()


    def _refresh_deadline(self, run):
        if run.deadline is not None and monotonic() >= run.deadline:
            run.request_cancel()


    def _pending(self, run, task, *, allow_cancelled=False):
        if task.state != 'pending':
            return False
        self._refresh_deadline(run)
        task_id = task.spec.task_id
        if self._state == 'failed' or run.journal_failed:
            run.finish_task(task_id, 'blocked', reason='readiness')
            return False
        if not allow_cancelled and not run.requests_execution(task_id):
            run.finish_task(task_id, 'cancelled', reason='cancelled')
            return False
        return True


    def _settle_structure_after_journal_failure(self, run, task):
        task_id = task.spec.task_id
        outcome = self.graph.registered_outcome(run, task) if task.state == 'expanding' else 'blocked'
        if outcome is not None:
            run.finish_task(task_id, outcome, reason='graph' if outcome == 'unknown' else 'readiness')


    def _advance_structure(self, run, task):
        task_id = task.spec.task_id
        owner = 'output:' + run.run_id + ':' + task_id
        result = None
        token = None
        try:
            result = self.graph.advance(run, task)
            if is_terminal(task.state):
                self._release(owner)
                return
            if run.journal_failed:
                self._release(owner)
                if result is not None and result.outcome == 'unknown':
                    run.finish_task(task_id, 'unknown', reason='graph', findings=result.findings)
                else:
                    self._settle_structure_after_journal_failure(run, task)
                return
            if result is None:
                return
            uses = self.graph.output_uses(run, task, result)
            if result.outputs:
                self._pin(result.outputs, owner)
            if result.fact is not None:
                kind, data = result.fact
                token = run.reserve_structural_completion(task_id)
                if self._fact(run, kind, raise_on_failure=True, **data) is None:
                    raise ExecutionFailure('journal.publication_failed')
            run.finish_task(task_id, result.outcome, reason='graph', token=token,
                findings=result.findings, outputs=result.outputs, output_uses=uses,
                output_bindings=result.output_bindings)
        except StateProtocolError:
            raise
        except Exception as error:
            self._release(owner)
            if is_terminal(task.state):
                return
            finding = self._record_failure(run, error, task)
            if task.state in {'pending', 'expanding'}:
                outcome = getattr(error, 'outcome', 'failed')
                if result is None and run.journal_failed and outcome != 'unknown':
                    self._settle_structure_after_journal_failure(run, task)
                    return
                if result is not None and result.outcome == 'unknown':
                    outcome = 'unknown'
                elif outcome not in {'failed', 'cancelled', 'unknown'}:
                    outcome = 'failed'
                run.finish_task(task_id, outcome, reason='graph', token=token, findings=(finding,))


    def _pin_inputs(self, run, task, inputs, accepted_snapshot):
        owner = run.run_id + ':' + task.spec.task_id
        runtime = task.runtime
        self._pin((inputs, runtime.bound_parameters), 'input:' + owner)
        self._release('plan-input:' + owner)
        runtime.owned_inputs = inputs
        runtime.accepted_snapshot = accepted_snapshot
        runtime.input_keys = self.acceptance.input_keys(run, task, inputs)


    def _start_work(self, run, task, inputs, accepted_snapshot, key, claims, implementation=None):
        task_id = task.spec.task_id
        physical_id = uuid4().hex
        token = run.reserve_work_start(task_id, physical_id, physical_id, key)
        confirmed = False
        dispatched = False
        command = task.spec.command
        try:
            try:
                self._values.reserve_working(physical_id,
                    self._values.size(inputs) + self._values.size(command.settings)
                    + self._values.size(task.runtime.bound_parameters)
                    + self._values.size(command.target if command.target is not None else run.plan.target))
                self._pin_inputs(run, task, inputs, accepted_snapshot)
            except (ValueError, ExecutionFailure) as error:
                run.abandon_work_start(task_id, token)
                self._terminal_error(run, task, error)
                self._settled_task(run, task)
                return False
            # If a required start append fails before any physical work, keep
            # the service's existing failure-and-drain behavior.
            confirmed = self._fact(run, 'work.started', task, physical_id=physical_id) is not None
            self._refresh_deadline(run)
            if (not confirmed or run.journal_failed or self._state == 'failed'
                    or run.cancel.is_set() or task.cancelled or not run.work_start_current(task_id, token)):
                run.abandon_work_start(task_id, token, confirmed=confirmed)
                self._pending(run, task)
                if task.state == 'pending':
                    run.finish_task(task_id, 'failed', reason='operation_failure')
                self._settled_task(run, task)
                return False
            demand = (run.run_id, task_id)
            generation = _WorkGeneration(physical_id, key, {demand: (run, task)}, consumers={demand})
            try:
                future = self._submit_worker(task, command.action_stage, claims,
                    self.runner.execute, run, task, task.runtime.owned_inputs, implementation)
            except Exception as error:
                run.abandon_work_start(task_id, token, confirmed=True)
                self._terminal_error(run, task, error)
                self._settled_task(run, task)
                return False
            generation.future = future
            self.work.generations[physical_id] = generation
            if key is not None:
                self.work.inflight[key] = generation
            run.start_work(task_id, token, future)
            dispatched = True
            return True
        finally:
            if not dispatched:
                self._values.release_working(physical_id)
                if run.work_start_current(task_id, token):
                    run.abandon_work_start(task_id, token, confirmed=confirmed)


    def _coordinate_command(self, run, task):
        spec = task.spec
        runtime = task.runtime
        if spec.command.scientific_limitations:
            finding = self._diagnostic(run, 'scientific.binding_unavailable', task,
                stage='binding', context={'subject': spec.command.scientific_limitations[0]})
            findings = self._findings(run, (finding,), task)
            if self._pending(run, task):
                run.finish_task(spec.task_id, 'failed', reason='operation_failure', findings=findings)
            return False
        try:
            inputs = runtime.owned_inputs if task.inputs_prepared else resolve(run, spec.inputs)
            if not task.inputs_prepared:
                runtime.bound_parameters = resolve(run, spec.command.parameters)
            for name, port in spec.command.inputs.items():
                if name in inputs:
                    from stratbox.actions.model.contracts import canonical_input_refs
                    if task.inputs_prepared or not canonical_input_refs(inputs[name], port):
                        _validate(port, inputs[name])
                elif port.required:
                    raise ExecutionFailure('input.required', context={'subject': name})
        except (KeyError, ValueError, TypeError, ExecutionFailure) as error:
            finding = self._record_failure(run, error, task)
            if self._pending(run, task):
                run.finish_task(spec.task_id, 'blocked', reason='readiness', findings=(finding,))
            return False
        http_provider = None
        try:
            for role in spec.command.required_providers:
                selected = self.admission.resolve_bound(run, role, task,
                    still_current=lambda: self._pending(run, task))
                if selected is None:
                    return False
                if role == 'http':
                    http_provider = selected.adapter
                if not self._pending(run, task):
                    return False
        except ExecutionFailure as error:
            self._terminal_error(run, task, error)
            return False
        from stratbox.core.execution.inputs.canonical import canonical_references
        if (not task.inputs_prepared and canonical_references(task, inputs, run)
                or not self._values.described((inputs, runtime.bound_parameters))):
            if self.scheduler.used.get('worker', 0) < self.settings.max_workers:
                try:
                    future = self._submit_worker(task, 'input_preparation', {'worker': 1},
                        self.runner.prepare_inputs, run, task, inputs, runtime.bound_parameters)
                except Exception as error:
                    self._terminal_error(run, task, error)
                    self._settled_task(run, task)
                else:
                    run.begin_input_preparation(spec.task_id, future)
            return False

        accepted_snapshot = self.acceptance.snapshot_for(run, task, inputs)
        try:
            self.admission.reserve_completion(run, task, accepted_snapshot, inputs=inputs)
            if not self._pending(run, task):
                return False
            with outside(self._condition):
                basis_cut = self.evidence.knowledge_cut()
        except Exception as error:
            self._terminal_error(run, task, error, stage='admission.completion')
            return False
        if not self._pending(run, task):
            return False
        # Each logical consumer owns a temporal capture, including cache
        # hits and joins that do not construct a fresh physical context.
        runtime.basis_cut = basis_cut
        key, implementation = None, None
        if self.work.allows_reuse(spec.command):
            try:
                with outside(self._condition):
                    parameters = prepare_parameters(spec.command, runtime.bound_parameters)
                    implementation = self.work.resolve_implementation(spec.command.method)
            except (StratboxError, TypeError, ValueError):
                # The worker owns normalization and applicability failures.
                pass
            if not self._pending(run, task):
                return False
            if implementation is not None:
                key = self.work.key(run, task, inputs, accepted_snapshot, parameters=parameters,
                    implementation=implementation, http_provider=http_provider)
                if key is not None:
                    runtime.bound_parameters = parameters
                else:
                    implementation = None
        if key is not None and spec.command.reuse.completed_eligible and key in self.work.completed:
            self._pin_inputs(run, task, inputs, accepted_snapshot)
            completion = self.work.completed[key]
            future = Future()
            future.set_result(completion)
            run.reuse_work(spec.task_id, None, key, future, completion.outcome, completion)
            return False

        generation = self.work.inflight.get(key) if key is not None else None
        if generation is not None:
            self.work.active_demands(generation)
        if (generation is not None and generation.state == 'running' and generation.joinable
                and not generation.future.done()):
            self._pin_inputs(run, task, inputs, accepted_snapshot)
            joined = run.join_work(spec.task_id, generation.generation_id, generation.generation_id,
                                   key, generation.future)
            if joined:
                demand = (run.run_id, spec.task_id)
                generation.demands[demand] = (run, task)
                generation.consumers.add(demand)
                self._fact(run, 'work.joined', task)
                return False
            # A completed generation won the race with this join. Its
            # producer will settle before the next dispatch pass.
            return False

        claims = self.scheduler.claims(spec)
        waiter = self.scheduler.reservation_waiter(self._runs)
        reserved = self.scheduler.claims(waiter.spec) if waiter is not None and waiter is not task else {}
        if any(self.scheduler.used.get(resource, 0) + amount + reserved.get(resource, 0)
                > self.scheduler.capacity(resource) for resource, amount in claims.items() if amount):
            if task.wait_ticket is None:
                run.set_wait_ticket(spec.task_id, self.scheduler.issue_ticket())
            return False
        return self._start_work(run, task, inputs, accepted_snapshot, key, claims, implementation)


    def _coordinate(self):
        try:
            while True:
                with self._condition:
                    self._settle()
                    self.graph.compact_unused_outputs(self._runs)
                    remaining = [run for run in self._runs.values() if not run.future.done()]
                    if self._closing and not remaining and not self._admission_commits:
                        return
                    for run_id in tuple(self._order):
                        run = self._runs.get(run_id)
                        if run is None:
                            continue
                        # Result release can remove a completed queue member
                        # while a required append temporarily unlocks the state.
                        self._order.remove(run_id)
                        self._order.append(run_id)
                        if run.future.done():
                            continue
                        if not run.started:
                            active = sum(r.started and not r.future.done() for r in self._runs.values())
                            if active >= self.settings.active_runs:
                                continue
                            run.start_run()
                            self._fact(run, 'run.started')
                        self._refresh_deadline(run)
                        for task in tuple(run.tasks.values()):
                            if task.state == 'expanding':
                                if run.journal_failed:
                                    self._settle_structure_after_journal_failure(run, task)
                                else:
                                    self._advance_structure(run, task)
                                continue
                            if task.state != 'pending':
                                continue
                            structural_report = task.descriptor.kind in {'map', 'collect'}
                            if not self._pending(run, task, allow_cancelled=structural_report):
                                continue
                            readiness = self.graph.ready(run, task)
                            if not self._pending(run, task, allow_cancelled=structural_report):
                                continue
                            if readiness.status == 'waiting':
                                continue
                            if readiness.status != 'ready':
                                run.finish_task(task.spec.task_id, readiness.status, reason='readiness',
                                    findings=readiness.findings)
                                continue
                            if task.descriptor.kind != 'command':
                                self._advance_structure(run, task)
                            elif self._coordinate_command(run, task):
                                # One new producer per run per fair pass.
                                break
                        for task in run.tasks.values():
                            if is_terminal(task.state):
                                self.admission.release_completion(run, task)
                        if not any(is_active(task.state) for task in run.tasks.values()):
                            self._finish(run)
                    self._condition.wait(0.01)
        except BaseException as error:
            self._begin_failure(error)
            self._drain_failure()
        finally:
            self._finish_close()


    def _finish_close(self):
        # Only the coordinator owns pool shutdown. No accepted dependency
        # chain loses its executor when close(wait=False) begins draining.
        failures = []

        def finish(callback, subject):
            try:
                reported = callback()
            except BaseException:
                reported = (ExecutionFailure('execution.cleanup_failed', context={'subject': subject}),)
            if reported:
                failures.extend(reported[:max(0, 16 - len(failures))])

        def clear_caches():
            with self._condition:
                for key in self.work.completed:
                    self._values.release('cache:' + key)
                self.work.completed.clear()
                self.acceptance.records.clear()
                self.work.cache_bytes = 0

        finish(self.scheduler.pool.shutdown, 'worker_pool')
        if self._observer_dispatcher is not None:
            finish(self._observer_dispatcher.close, 'observer')
        finish(clear_caches, 'execution_values')
        finish(self.staging.close, 'staging')
        with self._condition:
            while self._resource_users:
                self._condition.wait()
        finish(self._cleanup, 'runtime')
        with self._condition:
            self._cleanup_failures = tuple(normalize_exception(error, catalog=self.error_catalog,
                location=DiagnosticLocation(stage='cleanup'))[-1] for error in failures)
            if self._failure is None and self._cleanup_failures:
                self._failure = self._cleanup_failures[0]
            self._state = 'failed' if self._failure is not None else 'closed'
            self._closed_event.set()
            self._condition.notify_all()


    def _begin_failure(self,error):
        with self._condition:
            self._state = 'failed'
            self._failure = normalize_exception(error,catalog=self.error_catalog,
                location=DiagnosticLocation(stage='coordinator'))[-1]
            for run in self._runs.values():
                if run.future.done(): continue
                # A failed coordinator cannot rely on its publication path.
                # This emergency boundary remains independent of the journal.
                cause = self._record_failure(run, error, stage='coordinator', emergency=True, emit=False)
                occurrence = self._diagnostic(run,'execution.coordinator_failed',
                    stage='coordinator',cause_refs=(cause.diagnostic_id,))
                self._retain_diagnostic(run, occurrence, emergency=True, emit=False)
                run.record_failure_refs((occurrence.diagnostic_id,))
                for task in run.tasks.values():
                    if task.state in {'pending', 'expanding'}:
                        run.finish_task(task.spec.task_id, 'blocked', reason='drain')
            self._condition.notify_all()


    def _drain_failure(self):
        """Observe every already-dispatched physical future before ending its run."""
        while True:
            with self._condition:
                remaining = []
                for run in tuple(self._runs.values()):
                    if run.future.done():
                        continue
                    live = False
                    for task in run.tasks.values():
                        if not is_active(task.state):
                            continue
                        future = task.future
                        if future is not None and not future.done():
                            live = True
                            continue
                        self._release_claims(task)
                        outcome = 'unknown' if task.physical_outcome == 'unknown' else 'failed'
                        if future is not None:
                            try:
                                completed = future.result()
                                if task.state == 'preparing_inputs' and completed[-1] is not None:
                                    with outside(self._condition):
                                        completed[-1].close()
                                if getattr(completed, 'outcome', None) == 'unknown':
                                    outcome = 'unknown'
                                if task.state in {'running', 'waiting_shared'}:
                                    run.observe_physical_completion(task.spec.task_id, future,
                                        completed.outcome, completed)
                            except BaseException as error:
                                if getattr(error, 'outcome', None) == 'unknown':
                                    outcome = 'unknown'
                                self._record_failure(run, error, task, stage='drain', emergency=True, emit=False)
                        if task.state in {'accepting', 'committing'}:
                            try:
                                self.acceptance.release_prepared(run, task)
                            except Exception as error:
                                self._record_failure(run, error, task, stage='drain', emergency=True, emit=False)
                        if task.state == 'committing':
                            outcome = 'unknown'
                        run.finish_task(task.spec.task_id, outcome, reason='drain')
                        run.release_task_future(task.spec.task_id)
                    if live:
                        remaining.append(run)
                    else:
                        self._finish_failed(run)
                if not remaining and not self._admission_commits:
                    self.work.inflight.clear()
                    for generation in self.work.generations.values():
                        self._release('producer:' + generation.generation_id)
                        self._values.release_working(generation.generation_id)
                    self.work.generations.clear()
                    return
                self._condition.wait(0.01)


    def _finish_failed(self, run):
        if not run.finishing:
            run.begin_finish()
        effects, unresolved = self._result_effects(run)
        uncertain = self._uncertain(run, effects, unresolved) or any(
            task.state == 'unknown' for task in run.tasks.values())
        self._retire_run(run, emergency=True)
        try:
            self.admission.release_plan(run)
        except Exception as error:
            self._record_failure(run, error, stage='drain', emergency=True, emit=False)
        run.finish(self._make_result(run, 'unknown' if uncertain else 'failed', {}, 0, effects, unresolved))
        self._condition.notify_all()


    def _wake(self):
        with self._condition:
            self._condition.notify_all()


    def close(self, *, wait=True, cancel=False):
        with self._condition:
            if self._state == "running": self._state = "draining"
            if cancel:
                for run in (*self._runs.values(), *self._admission_commits.values()):
                    run.request_cancel()
            wait = wait and not self._reentrant_close()
            self._condition.notify_all()
        if wait:
            self._closed_event.wait()



    @staticmethod
    def _checked_accepted_uses(refs):
        from itertools import islice
        from stratbox.shared.data.state_evidence import AcceptedUseRef
        from stratbox.shared.errors import StratboxValueError
        try:
            refs = tuple(islice(refs, 1001))
        except TypeError as error:
            raise StratboxValueError('evidence.query_invalid') from error
        if len(refs) > 1000:
            raise StratboxValueError('evidence.query_invalid')
        if any(not isinstance(ref, AcceptedUseRef) for ref in refs):
            raise StratboxValueError('evidence.accepted_use_invalid')
        return tuple(dict.fromkeys(refs))

    def protected_accepted_uses(self, refs):
        """Check a bounded exact-ref set against the live runtime roots."""
        refs = self._checked_accepted_uses(refs)
        with self._condition:
            pinned = self._pinned_accepted()
            external = {query.accepted_use for run in self._runs.values() for task in run.tasks.values()
                for query in task.authority_queries.values()}
            external.update(query.accepted_use for generation in self.work.generations.values()
                for query in generation.authority_queries.values())
            return tuple(ref for ref in refs
                if ref in external or ref.accepted_value_id in pinned and
                self.acceptance.records.get(ref.accepted_value_id, {}).get('accepted_use_ref') == ref)

    def invalidate_accepted_uses(self, refs):
        """Drop retired derivative qualifications while admission is paused."""
        from stratbox.shared.errors import StratboxValueError
        refs = self._checked_accepted_uses(refs)
        with self._condition:
            if not self._admission_pauses or not self.quiescent or self.protected_accepted_uses(refs):
                raise StratboxValueError('evidence.retention_protected')
            removed = 0
            for ref in refs:
                record = self.acceptance.records.get(ref.accepted_value_id)
                if record is not None and record.get('accepted_use_ref') == ref:
                    self.acceptance.records.pop(ref.accepted_value_id)
                    removed += 1
            if refs:
                for key in self.work.completed:
                    self._values.release('cache:' + key)
                self.work.completed.clear()
                self.work.cache_bytes = 0
            return removed

    def _pinned_accepted(self):
        pinned = set()
        for run in self._runs.values():
            pinned.update(run.runtime.result_keys)
            for task in run.tasks.values():
                pinned.update(task.accepted_keys | task.runtime.input_keys)
            if run.future.done() and not run.future.exception():
                pinned.update(run.future.result()._accepted_keys)
        return pinned

    def _context(self, run, task, inputs):
        return make_context(self, run, task, inputs)

    def _diagnostic_scope(self, run, task=None, *, stage='execution', scope=None, location=None):
        command = getattr(getattr(task, 'spec', None), 'command', None)
        location = location or DiagnosticLocation(
            action_id=getattr(command, 'id', None) or getattr(scope, 'action_id', None) or run.action_id,
            run_id=run.run_id,
            scope_id=getattr(scope, 'scope_id', None) or getattr(getattr(task, 'spec', None), 'scope_id', None),
            task_id=getattr(getattr(task, 'spec', None), 'task_id', None),
            physical_work_id=getattr(task, 'physical_id', None),
            attempt_id=task.physical_id + ':1' if task and task.physical_id else None,
            stage=stage, intent_id=getattr(run.binding, 'intent_id', None))
        contract = (getattr(command, 'diagnostic_contract', None) or getattr(scope, 'diagnostic_contract', None)
                    or run.diagnostic_contracts.get(location.scope_id))
        publish = None if run.journal_failed else lambda scope_id, diagnostic: self._fact(
            run, 'diagnostic.emitted', task, scope_id=scope_id, diagnostic=diagnostic)
        return DiagnosticScope(run.error_catalog if run.error_catalog is not None else self.error_catalog,
            run.diagnostics, location, contract, publish)

    def _handle(self, run):
        return RunHandle(
            run.run_id, run.future,
            cancel=lambda scope_id: self._cancel_run(run, scope_id),
            snapshot=lambda: self._run_snapshot(run),
            workload_snapshot=lambda: self._run_workload_snapshot(run),
            progress=partial(self._run_progress, run),
        )

    @synchronized
    def _cancel_run(self, run, scope_id):
        accepted = run.request_cancel(scope_id)
        if accepted:
            self._condition.notify_all()
        return accepted

    @synchronized
    def _run_snapshot(self, run):
        return run.snapshot().as_dict()

    @synchronized
    def _run_workload_snapshot(self, run: RunState) -> WorkloadSnapshot:
        return run.workload_snapshot()

    def _run_progress(
        self, run: RunState, *, group_by: ProgressGroup | None, key: str | None,
        offset: int, limit: int,
    ) -> ProgressSnapshot:
        validate_progress_query(group_by, key, offset, limit)
        with self._condition:
            captured = run.capture_progress(group_by, key, offset, limit)
        return project_progress(captured)

    def _result_effects(self, run):
        effects, unresolved = {}, []
        for key in tuple(run.effect_ids):
            try:
                receipt = self.effects.cached(key)
                if receipt is None:
                    with outside(self._condition):
                        receipt = self.effects.lookup(key)
            except Exception as error:
                receipt = self.effects.cached(key)
                cause = self._record_failure(run, error, stage='effect_lookup', emergency=True, emit=False)
                self._retain_diagnostic(run, self._diagnostic(run, 'effect.lookup_unavailable',
                    stage='effect_lookup', cause_refs=(cause.diagnostic_id,)), emergency=True, emit=False)
            if receipt is None:
                unresolved.append(key)
            else:
                effects[key] = receipt
        return effects, unresolved

    def _make_result(self, run, outcome, outputs, amount, effects, unresolved):
        accepted_keys = self.acceptance.result_keys(run, outputs)
        if outputs:
            self._pin(outputs, 'result:' + run.run_id)
        return RunResult(run_id=run.run_id, action_id=run.action_id, binding=run.binding,
            error_catalog=run.error_catalog, outcome=outcome, outputs=outputs,
            diagnostics=tuple({value.diagnostic_id: value for value in run.diagnostics}.values()),
            scopes=run.scopes, effects=effects, effect_ids=run.effect_ids, unresolved_effect_ids=unresolved,
            resources=run.meter.usage(), failure_refs=run.failure_refs,
            diagnostics_omitted_count=getattr(run.diagnostics, 'omitted_count', 0),
            accepted_keys=accepted_keys, accepted_uses=self.acceptance.result_uses(run, outputs),
            release=lambda: self._release_result(run, amount))

    @synchronized
    def _release_result(self, run, amount):
        self.work.retained_bytes -= amount
        self._release('result:' + run.run_id)
        self._runs.pop(run.run_id, None)
        run.release_result_metadata()
        self.admission.release(run)
        try:
            self._order.remove(run.run_id)
        except ValueError:
            pass
        self._condition.notify_all()
        try:
            self.admission.release_plan(run)
        finally:
            with outside(self._condition):
                self.effects.release_scopes(run.run_id + ':')

    @synchronized
    def statistics(self):
        return {'open_runs': len(self._runs), 'admitting': self._admitting,
            'admitted_nodes': self.admission.plan_nodes, 'admitted_plan_bytes': self.admission.plan_bytes,
            'active_physical_work': self.active_physical_count, 'resource_claims': dict(self.scheduler.used),
            'retained_bytes': self.work.retained_bytes, 'cache_bytes': self.work.cache_bytes,
            'accepted_values': len(self.acceptance.records), 'completed_work': len(self.work.completed),
            'effects': self.effects.statistics(), 'journal': dict(self.facts.statistics),
            'parallelism': self.scheduler.statistics()}
