"""Order execution decisions, external I/O, settlement and failure drain."""
from __future__ import annotations
from collections import Counter, deque
from concurrent.futures import Future
from dataclasses import replace
from functools import partial
from threading import Condition, Event, RLock, Thread, current_thread, local
from time import monotonic, monotonic_ns
from typing import Mapping
from uuid import uuid4
from contextlib import contextmanager
from stratbox.shared.errors import DiagnosticBuffer, DiagnosticLocation, StratboxError, StratboxValueError
from stratbox.shared.errors.failures import ExecutionFailure, DiagnosticReference as _DiagnosticReference, error_code
from stratbox.core.observability.diagnostics import normalize_exception
from stratbox.core.execution.admission.binding import AdmissionContext
from stratbox.core.execution.admission.plans import inspect_plan, snapshot_plan, replace_record, AdmissionRejected
from stratbox.core.execution.values.owned import seal_plan_inputs
from stratbox.core.execution.acceptance.uses import unsuccessful
from stratbox.core.limits import BudgetMeter
from stratbox.shared.data.materials.carriers import staged_references

from stratbox.core.execution.state.run import RunState
from stratbox.core.execution.estimation import EstimateJob, RunEstimate, schedule_duration
from stratbox.core.observability.timing_history import TimingHistory
from stratbox.core.execution.state.snapshots import ProgressGroup, WorkloadSnapshot
from stratbox.core.execution.progress import (
    ObligationProgressSnapshot, ProgressSnapshot, ScopeProgressRow, ScopeProgressSnapshot, project_progress,
    validate_progress_page, validate_progress_query,
)
from stratbox.core.execution.activity import ActivitySnapshot, validate_activity_query
from stratbox.core.execution.work_accounting import validate_work_accounting_query
from stratbox.core.execution.state.transitions import StateProtocolError, is_active, is_terminal, is_usable_completion
from stratbox.core.execution.runner.invocation import prepare_parameters
from stratbox.core.execution.runner.methods import BoundMethod, MethodBinding, bind_for_reuse
from stratbox.core.execution.acceptance.validation import validate as _validate
from stratbox.core.execution.graph.expressions import resolve, scope_origin
from stratbox.core.execution.results import RunHandle, RunResult
from stratbox.core.observability.diagnostics.registry import DiagnosticScope
from stratbox.core.observability.journal.envelope import FactContext, fact_data
from stratbox.core.execution.coordinator.context import make_context
from stratbox.core.execution.coordinator.synchronization import synchronized, outside


class Coordinator:
    def __init__(self, *, settings, journal, evidence, values, staging, scheduler,
                 input_reliance_admission, build_identity, error_catalog, catalog_identity, cleanup,
                 clock_ns=monotonic_ns, timing_history=None):
        self.settings = settings
        self.journal, self.evidence = journal, evidence
        self.error_catalog, self.catalog_identity = error_catalog, catalog_identity
        self.build_identity = build_identity
        self.input_reliance_admission = input_reliance_admission
        self.clock_ns = clock_ns
        self.timing_history = timing_history if timing_history is not None else TimingHistory()
        self._condition = Condition(RLock())
        self.execution_domain_id = uuid4().hex
        self._state, self._failure = 'running', None
        self._closed_event, self._worker_local = Event(), local()
        self._admitting = self._admission_pauses = 0
        self._admission_commits = {}
        self._resource_users = {}
        self._cleanup = cleanup
        self._cleanup_failures = ()
        self._runs, self._order = {}, deque()
        self._retained_result_bytes = 0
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
                occurrence = self._record_failure(run, value, scope=scope,
                    stage=getattr(value, 'control_stage', 'acceptance'))
            else:
                occurrence = self._diagnostic(run, value, scope=scope, stage='acceptance',
                    context=context, cause_refs=cause_refs)
                self._retain_diagnostic(run, occurrence, scope=scope)
            run.scope_failures[cache_key] = (run.diagnostics.get(occurrence.diagnostic_id) or
                _DiagnosticReference(occurrence.diagnostic_id, occurrence.code))
        return run.scope_failures[cache_key]


    @synchronized
    def _fact(self, run, kind, /, task=None, output_name=None, scope_id=None,
              reservation_id=None, physical_id=None, raise_on_failure=False, **data):
        terminal = kind in {'run.finished', 'work.finished', 'work.reused', 'work.consumer_finished'}
        service_fact = terminal or kind in {'run.admitted', 'run.started', 'work.started', 'work.joined',
            'graph.control_decided', 'map.completed', 'collection.completed', 'iteration.assessed'}
        protected_terminal = terminal and (task.runtime.capacity_reserved if task is not None else run.runtime.capacity_reserved)
        if run.journal_failed and not protected_terminal:
            return None
        if task is not None and output_name in task.output_uses:
            data.update(task.output_uses[output_name].fact())
        if task is not None and kind in {'work.started', 'work.joined', 'work.reused'}:
            usage = run.control_usage(task_id=task.descriptor.task_id)
            if usage:
                data.update(usage, task_id=task.descriptor.task_id)
        if kind == 'scope.completed':
            data.update(run.control_usage(scope_id=scope_id))
        if task is not None and kind in {'map.completed', 'collection.completed', 'iteration.assessed'}:
            data.setdefault('task_id', task.descriptor.task_id)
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
            if kind == 'graph.control_decided' and error_code(error) == 'journal.record_limit':
                size = error.context
                context = {'dimension': 'decision_bytes'}
                limit = size.get('limit_bytes')
                current = size.get('actual_bytes', size.get('observed_minimum_bytes'))
                if limit is not None:
                    context['limit'] = limit
                if current is not None:
                    context['current'] = current
                raise ExecutionFailure('graph.control_limit', context=context) from error
            self._fact_failure(run, kind, task, error, reservation_id=reservation_id,
                raise_on_failure=raise_on_failure)
            return None
        if (kind in {'effect.settled', 'effect.rejected', 'effect.unknown'}
                and data.get('effect_kind') in {'storage.write', 'product.delivery'}):
            run.observe_delivery(self.effects.cached(data['effect_id']))
        confirmed = protected_terminal or kind == 'work.started'
        return fact if confirmed or not run.journal_failed else None

    @synchronized
    def _control_current(self, run, key, token):
        self._refresh_deadline(run)
        return self._state != 'failed' and run.control_current(key, token)


    @synchronized
    def _publish_control(self, run, key, token, *, decision_id, task=None, scope_id=None, **data):
        if not self._control_current(run, key, token):
            return None
        try:
            reservation_id = self.admission.reserve_control(run, decision_id)
        except Exception:
            if self._control_current(run, key, token):
                raise
            return None
        try:
            if not self._control_current(run, key, token):
                return None
            if task is not None:
                data.setdefault('task_id', task.descriptor.task_id)
            fact = self._fact(run, 'graph.control_decided', task, scope_id=scope_id,
                reservation_id=reservation_id, raise_on_failure=True, decision_id=decision_id, **data)
        finally:
            self.admission.release_control(reservation_id)
        return fact if self._control_current(run, key, token) else None

    @synchronized
    def _commit_acceptance(self, run, kind, task=None, *, commit_id, records,
                           scope_id=None, reservation_id=None, **data):
        """Confirm command or scope outputs before offering their group fact."""
        if run.journal_failed:
            return None
        context, reservation_id = self._fact_context(run, task, data,
            scope_id=scope_id, reservation_id=reservation_id)
        payload = fact_data(context, data)
        token = run.begin_timing('commitment', None, self.clock_ns(),
            descriptor=task.descriptor if task is not None else None,
            scope_id=scope_id, action_stage=data.get('action_stage'))
        status = 'failed'
        failure = None
        try:
            with outside(self._condition):
                started = self.clock_ns()
                try:
                    fact = self.acceptance_commit(commit_id=commit_id, records=records, kind=kind,
                        run_id=context.run_id, scope_id=context.scope_id, command_id=context.command_id,
                        physical_work_id=context.physical_work_id, attempt_id=context.attempt_id,
                        data=payload, reservation_id=reservation_id)
                finally:
                    ended = self.clock_ns()
        except Exception as error:
            failure = error
            if getattr(error, 'outcome', None) == 'unknown':
                status = 'unknown'
        else:
            status = 'confirmed'
        finally:
            run.close_timing(token, ended, started_ns=started, kind=status)
        if status == 'confirmed':
            with outside(self._condition):
                self.facts.observe_committed(fact, error_catalog=context.catalog)
            return fact
        self.facts.record_publication_failure()
        self._fact_failure(run, kind, task, failure, reservation_id=reservation_id,
            acceptance_unknown=status == 'unknown')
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
        structural = kind in {'graph.control_decided', 'instance.admitted', 'map.completed',
            'collection.completed', 'iteration.assessed'}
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
            return self.work.active_count()


    @property
    def quiescent(self):
        with self._condition:
            return (not self._admitting and not self._admission_commits and not self.work.has_submissions()
                and all(run.future.done() for run in self._runs.values()))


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


    def submit(self, plan, *, timeout=None, expected_catalog=None, catalog_snapshot=None,
               submitted_ns=None, sdk_preparation=None, service_admission_ns=0):
        started = self.clock_ns()
        if submitted_ns is None:
            submitted_ns = started
        if sdk_preparation is not None:
            submitted_ns = sdk_preparation[0]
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
            preparation_started = self.clock_ns()
            admission_ns = service_admission_ns + preparation_started - started
            footprint = inspect_plan(plan,max_nodes=self.settings.max_plan_nodes,max_bytes=self.settings.max_plan_bytes)
            admission_started = self.clock_ns()
            preparation_ns = admission_started - preparation_started
            with self._condition:
                self._check_accepting()
                self.admission.reserve(footprint.nodes,footprint.bytes)
                reservation = footprint
            # No service lock is held while scientific literals are copied.
            preparation_started = self.clock_ns()
            admission_ns += preparation_started - admission_started
            owned = snapshot_plan(plan, max_bytes=self.settings.max_plan_bytes)
            actual = inspect_plan(owned,max_nodes=self.settings.max_plan_nodes,max_bytes=self.settings.max_plan_bytes)
            admission_started = self.clock_ns()
            preparation_ns += admission_started - preparation_started
            from stratbox.actions.plan.seal import verify_plan
            try:
                owned = verify_plan(owned, expected_build=self.build_identity,
                    expected_catalog=expected_catalog if expected_catalog is not None else self.catalog_identity,
                    capacities={**dict(self.settings.capacities), 'worker': self.settings.max_workers})
                if catalog_snapshot is not None:
                    from stratbox.actions.preparation.verification import validate_catalog_binding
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
            preparation_started = self.clock_ns()
            admission_ns += preparation_started - admission_started
            seal_plan_inputs(self._values, owned, value_owner)
            owned_references = tuple(staged_references(owned))
            actual = inspect_plan(owned,max_nodes=self.settings.max_plan_nodes,max_bytes=self.settings.max_plan_bytes)
            admission_started = self.clock_ns()
            preparation_ns += admission_started - preparation_started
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
                    catalog_snapshot=catalog_snapshot, error_catalog=selected_errors,
                    submitted_ns=submitted_ns, clock_ns=self.clock_ns,
                    timing_observer=self.timing_history.observe)
                preparation_started = self.clock_ns()
                admission_ns += preparation_started - admission_started
                run.register_initial(owned.tasks)
                admission_started = self.clock_ns()
                preparation_ns += admission_started - preparation_started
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
                admitted_ns = self.clock_ns()
                if sdk_preparation is not None:
                    run.record_timing('preparation', 'sdk_compile', sdk_preparation[1] - sdk_preparation[0])
                run.record_timing('preparation', 'plan', preparation_ns)
                run.record_timing('admission', 'plan', admission_ns + admitted_ns - admission_started)
                run.await_run_slot(admitted_ns)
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

    def scope_progress(self, run_id, parent_id, *, offset, limit):
        return self._run_scope_progress(run_id, parent_id, offset=offset, limit=limit)

    def obligation_progress(self, run_id, scope_id, *, offset, limit):
        return self._run_obligation_progress(run_id, scope_id, offset=offset, limit=limit)

    def work_accounting(self, run_id, *, group_by=None, key=None, offset=0, limit=100):
        validate_work_accounting_query(group_by, key, offset, limit)
        with self._condition:
            captured = self._runs[run_id].capture_work_accounting(group_by, key, offset, limit)
        return captured.project()

    def activity(self, run_id, *, offset=0, limit=50):
        return self._run_activity(run_id, offset=offset, limit=limit)

    @synchronized
    def physical_work_accounting(self):
        return self.work.accounting_snapshot(state='closed' if self._stopped else 'open')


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
        """Close the observed attempt and release its logical resources."""
        try:
            if task.reused or task.physical_id is not None:
                self._fact(run, 'work.reused' if task.reused else 'work.finished'
                    if task.physical_producer or task.start_confirmed else 'work.consumer_finished',
                    task, outcome=task.state, physical_outcome=task.physical_outcome,
                    diagnostic_refs=tuple(item.diagnostic_id for item in task.findings[:32]),
                    diagnostic_count=len(task.findings), diagnostic_refs_truncated=len(task.findings) > 32)
        finally:
            self._release_task_resources(run, task)


    def _release_task_resources(self, run, task):
        from stratbox.core.execution.inputs.canonical import release_restored_inputs

        runtime = task.runtime
        task_id, generation_id = task.descriptor.task_id, task.generation_id
        consumer = (run.run_id, task_id)
        owner = ':'.join(consumer)
        try:
            try:
                release_restored_inputs(task, condition=self._condition)
            finally:
                for prefix in ('input:', 'acceptance:', 'plan-input:'):
                    self._release(prefix + owner)
                runtime.owned_inputs = runtime.accepted_snapshot = runtime.bound_parameters = None
                runtime.input_reliance = None
                runtime.physical_completion = None
                runtime.authority_queries.clear()
                runtime.input_keys.clear()
                run.release_task_future(task_id)
        finally:
            try:
                self.work.detach(generation_id, consumer)
            finally:
                self.admission.release_completion(run, task)


    def _submit_worker(self, run, task, phase, claims, operation, *args):
        owned_claims = self.scheduler.acquire(claims)
        task.runtime.claims = owned_claims
        submitted = self.clock_ns()
        try:
            future = self.scheduler.submit(phase, owned_claims, self._after_handoff,
                run, task, phase, operation, args)
        except BaseException:
            self._release_claims(task)
            raise
        run.wait_for(task, 'worker_handoff', submitted)
        future.add_done_callback(lambda _future: self._wake())
        return future


    def _after_handoff(self, run, task, phase, operation, args):
        # The worker may start in the pool immediately. Its first read of the
        # task must follow the coordinator's installation of the handoff.
        with self._condition:
            started = self.clock_ns()
            run.close_wait(task, started, expected='worker_handoff')
            token = (run.begin_timing('acceptance', 'command', started, descriptor=task.descriptor)
                     if phase == 'acceptance' else None)
        try:
            return operation(*args)
        finally:
            if token is not None:
                ended = self.clock_ns()
                with self._condition:
                    run.close_timing(token, ended)


    def _observe_physical(self, run, task, future):
        observed_ns = self.clock_ns()
        observed = self.work.observe_completion(task.generation_id, future)
        run.account_physical_completion(task, future, observed.invocation_started, observed_ns)
        return observed


    def _observe_work(self, run, task):
        runtime = task.runtime
        future = task.future
        observed = self._observe_physical(run, task, future)
        runtime.authority_queries.update(observed.authority_queries)
        runtime.persistent_authority_read |= observed.persistent_authority_read
        error = observed.error
        if error is not None:
            if not isinstance(error, Exception):
                raise error
            if not run.observe_physical_completion(task.descriptor.task_id, future, None):
                raise StateProtocolError('Logical task no longer owns its physical handoff')
            policy = task.spec.command.logical_output
            if task.work_key is not None and not task.physical_producer and policy.kind == 'acquisition':
                from stratbox.core.materials.acquisition import rebind_acquisition_failure
                error = rebind_acquisition_failure(error, task.owned_inputs.get(policy.input_name))
            self._terminal_error(run, task, error)
            self._settled_task(run, task)
        else:
            completion = observed.completion
            if not run.observe_physical_completion(task.descriptor.task_id, future, completion.outcome, completion):
                raise StateProtocolError('Logical task no longer owns its physical handoff')


    def _complete_acceptance(self, run, task):
        task_id = task.spec.task_id
        owner = 'output:' + run.run_id + ':' + task_id
        candidate = None
        token = None
        fact = None
        effective_outcome = None
        run.close_wait(task, expected='worker_handoff')
        self._release_claims(task)
        try:
            with run.measure('acceptance', 'command', descriptor=task.descriptor):
                candidate = task.future.result()
                findings = self._findings(run, candidate.findings, task)
                self._refresh_deadline(run)
                # Retention can release the condition before candidate selection.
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
                    return
                self._pin(selected.outputs, owner)
                token = run.reserve_commit(task_id, publication.commit_id)
            fact = self.acceptance.publish(run, task, publication)
            with run.measure('acceptance', 'command', descriptor=task.descriptor):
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
                    if task.physical_producer and candidate is not None:
                        self.work.maybe_cache(task.generation_id, (run.run_id, task_id),
                            candidate.outcome == 'succeeded' and not candidate.findings and not run.journal_failed,
                            self._retained_result_bytes)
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
                    run.close_wait(task, expected='worker_handoff')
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
                        run.wait_for(task, 'acceptance_worker', self.clock_ns())
                        continue
                    try:
                        future = self._submit_worker(run, task, 'acceptance', {'worker': 1},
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
            waiting, findings = self.scopes.assess_required_work(run, scope, scope.required_effects)
            accepted = {name: value for name, value in values.items() if name not in errors and name not in pending}
            if scope.condition and not run.control_allowed(scope_id=scope.scope_id):
                # Finalization can still return a scope port whose acceptance
                # was confirmed while this scope had demand.
                accepted = {name: resolve(run, reference) for name, reference in scope.outputs.items()
                    if run.scope_output_accepted(scope.scope_id, name)}
                published = True
            else:
                published = self.scopes.publish(run, scope, tuple(accepted))
            available[scope.scope_id] = {} if published is False else accepted
            partial = any(t.state == "partial" for t in required) or "partial" in child_states
            good_tasks = all(is_usable_completion(t.state) for t in required)
            state = ("partial" if partial else "succeeded") if children_ok and good_tasks and not errors and not pending and not waiting and not findings and (not partial or scope.acceptance.partial_allowed) else "failed"
            if published is False:
                state = 'unknown' if run.acceptance_unknown else 'failed'
            elif state == 'failed':
                state = unsuccessful((*child_states, *(task.state for task in required), 'failed'))
            assessments = self.scopes.fulfillment(run, scope, final=True)
            if state == 'succeeded' and any(record.policy == 'allow_known_partial'
                    and record.status == 'partial' and record.admission == 'allowed' for record in assessments):
                state = 'partial'
            fulfillment_ref = self.scopes.publish_fulfillment(run, scope, assessments, state)
            if fulfillment_ref is False:
                state = 'unknown' if run.acceptance_unknown else 'failed'
                available[scope.scope_id] = {}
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
                action_stage=scope.action_stage,
                **({'fulfillment_ref': fulfillment_ref} if fulfillment_ref else {}))
            run.record_scope_outcome(scope.scope_id, state, causes)
            visiting.remove(scope.scope_id)
            return state
        for scope in scopes.values(): settle_scope(scope)
        if run.cancel_requested and outcome != 'unknown':
            outcome = 'cancelled'
        root_scopes = [scope for scope in scopes.values() if scope.parent_id is None and scope.required]
        if any(not is_usable_completion(run.scopes[scope.scope_id]) for scope in root_scopes) and outcome not in {"unknown", "cancelled"}:
            outcome = "failed"
        elif outcome == "succeeded" and any(run.scopes[scope.scope_id] == "partial" for scope in root_scopes):
            outcome = "partial"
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
        self.work.evict_for_results(amount, self._retained_result_bytes)
        if self._retained_result_bytes + amount > self.settings.max_retained_bytes:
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
        self._retained_result_bytes += amount
        run.finish(result, publish_accounting=result._set_work_accounting)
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
        for task in run.tasks.values():
            try:
                try:
                    self._release('output:' + run.run_id + ':' + task.descriptor.task_id)
                finally:
                    if emergency and task.start_confirmed and not task.physical_producer and task.capacity_reserved:
                        # The start was durable, but a rejected handoff has no
                        # logical Future to take the ordinary settlement path.
                        self._settled_task(run, task)
                    else:
                        self._release_task_resources(run, task)
            except Exception as error:
                if not emergency:
                    raise
                self._record_failure(run, error, task, stage='drain', emergency=True, emit=False)
            run.compact_task(task.descriptor.task_id, final=True)
        self.admission.compact(run)
        self._release('admission:' + run.run_id)
        run.compact_run()


    def _refresh_deadline(self, run):
        if run.deadline is not None and not run.cancel_requested and monotonic() >= run.deadline:
            self._cancel_run(run, None)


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
                if self._fact(run, kind, task, raise_on_failure=True, **data) is None:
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
            finding = self._record_failure(run, error, task, stage=getattr(error, 'control_stage', 'execution'))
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


    def _pin_inputs(self, run, task, inputs, accepted_snapshot, input_reliance, basis_cut):
        owner = run.run_id + ':' + task.spec.task_id
        runtime = task.runtime
        self._pin((inputs, runtime.bound_parameters), 'input:' + owner)
        self._release('plan-input:' + owner)
        runtime.owned_inputs = inputs
        runtime.accepted_snapshot = accepted_snapshot
        runtime.input_keys = self.acceptance.input_keys(run, task, inputs)
        runtime.input_reliance = input_reliance
        runtime.basis_cut = basis_cut


    def _start_work(self, run, task, inputs, accepted_snapshot, input_reliance, basis_cut,
                    key, claims, binding: MethodBinding | None):
        task_id = task.spec.task_id
        command = task.spec.command
        admission = run.begin_timing('admission', 'command', self.clock_ns(), descriptor=task.descriptor)
        physical_id = None
        token = None
        confirmed = False
        handed_off = False
        try:
            physical_id = self.work.reserve_start(key, completed_eligible=command.reuse.completed_eligible)
            token = run.reserve_work_start(task_id, physical_id, physical_id, key)
            try:
                self.work.reserve_working(physical_id,
                    self._values.size(inputs) + self._values.size(command.settings)
                    + self._values.size(task.runtime.bound_parameters)
                    + self._values.size(command.target if command.target is not None else run.plan.target))
                self._pin_inputs(run, task, inputs, accepted_snapshot, input_reliance, basis_cut)
            except (ValueError, ExecutionFailure) as error:
                self.work.abort_start(physical_id)
                run.abandon_work_start(task_id, token)
                self._terminal_error(run, task, error)
                self._settled_task(run, task)
                return False
            # If a required start append fails before any physical work, keep
            # the service's existing failure-and-drain behavior.
            confirmed = self._fact(run, 'work.started', task, physical_id=physical_id) is not None
            self._refresh_deadline(run)
            if (not confirmed or run.journal_failed or self._state == 'failed'
                    or not run.requests_execution(task_id) or not run.work_start_current(task_id, token)):
                self.work.abort_start(physical_id)
                run.abandon_work_start(task_id, token, confirmed=confirmed)
                self._pending(run, task)
                if task.state == 'pending':
                    run.finish_task(task_id, 'failed', reason='operation_failure')
                self._settled_task(run, task)
                return False
            invocation = partial(self.runner.execute, run, task, task.runtime.owned_inputs, binding)
            submitted = self.clock_ns()
            run.close_timing(admission, submitted)
            admission = None
            try:
                future, worker_claims = self.work.dispatch(physical_id, command.action_stage, claims,
                    invocation, run=run, task=task, wake=self._wake)
            except Exception as error:
                if self.work.has_submission(physical_id):
                    raise
                run.abandon_work_start(task_id, token, confirmed=True)
                self._terminal_error(run, task, error)
                self._settled_task(run, task)
                return False
            if not run.start_work(task_id, token, future, worker_claims=worker_claims):
                raise StateProtocolError('Physical handoff lost its logical reservation')
            run.wait_for(task, 'worker_handoff', submitted)
            self.work.confirm_handoff(physical_id, (run.run_id, task_id), run, task)
            handed_off = True
            return True
        finally:
            if admission is not None:
                run.close_timing(admission, self.clock_ns())
            if not handed_off and physical_id is not None:
                try:
                    self.work.abort_start(physical_id)
                finally:
                    if token is not None:
                        run.abandon_work_start(task_id, token, confirmed=confirmed)


    def _coordinate_command(self, run, task):
        with run.measure('admission', 'command', descriptor=task.descriptor):
            admitted = self._admit_command(run, task)
        if admitted is None:
            return False
        return self._start_work(run, task, *admitted)


    def _available_work_claims(self, task):
        claims = self.scheduler.claims(task.spec)
        waiter = self.scheduler.reservation_waiter(self._runs)
        reserved = self.scheduler.claims(waiter.spec) if waiter is not None and waiter is not task else {}
        if any(self.scheduler.used.get(resource, 0) + amount + reserved.get(resource, 0)
                > self.scheduler.capacity(resource) for resource, amount in claims.items() if amount):
            return None
        return claims


    def _wait_for_work_claims(self, run, task):
        run.wait_for(task, 'claims', self.clock_ns())
        if task.wait_ticket is None:
            run.set_wait_ticket(task.spec.task_id, self.scheduler.issue_ticket())


    def _admit_command(self, run, task):
        spec = task.spec
        runtime = task.runtime
        if spec.command.scientific_limitations:
            finding = self._diagnostic(run, 'scientific.binding_unavailable', task,
                stage='binding', context={'subject': spec.command.scientific_limitations[0]})
            findings = self._findings(run, (finding,), task)
            if self._pending(run, task):
                run.finish_task(spec.task_id, 'failed', reason='operation_failure', findings=findings)
            return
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
            return
        http_protocol = None
        try:
            for role in spec.command.required_providers:
                selected = self.admission.resolve_bound(run, role, task,
                    still_current=lambda: self._pending(run, task))
                if selected is None:
                    return
                if role == 'http' and selected.http_offer is not None and selected.http_offer.stable_dispatch:
                    http_protocol = selected.http_offer.protocol
                if not self._pending(run, task):
                    return
        except ExecutionFailure as error:
            self._terminal_error(run, task, error)
            return
        from stratbox.core.execution.inputs.canonical import canonical_references
        if (not task.inputs_prepared and canonical_references(task, inputs, run)
                or not self._values.described((inputs, runtime.bound_parameters))):
            if self.scheduler.used.get('worker', 0) < self.settings.max_workers:
                try:
                    future = self._submit_worker(run, task, 'input_preparation', {'worker': 1},
                        self.runner.prepare_inputs, run, task, inputs, runtime.bound_parameters)
                except Exception as error:
                    self._terminal_error(run, task, error)
                    self._settled_task(run, task)
                else:
                    run.begin_input_preparation(spec.task_id, future)
            else:
                run.wait_for(task, 'input_worker', self.clock_ns())
            return

        accepted_snapshot = self.acceptance.snapshot_for(run, task, inputs)
        try:
            self.admission.reserve_completion(run, task, accepted_snapshot, inputs=inputs)
        except Exception as error:
            self._terminal_error(run, task, error, stage='admission.completion')
            return
        if not self._pending(run, task):
            return
        key, binding = None, None
        if self.work.allows_reuse(spec.command):
            with outside(self._condition):
                try:
                    parameters = prepare_parameters(spec.command, runtime.bound_parameters)
                except (StratboxError, TypeError, ValueError):
                    # The worker owns normalization and applicability failures.
                    pass
                else:
                    binding = bind_for_reuse(spec.command.method)
            if not self._pending(run, task):
                return
            if isinstance(binding, BoundMethod) and binding.reuse_basis is not None:
                key = self.work.key(run, task, inputs, accepted_snapshot, parameters=parameters,
                    method_basis=binding.reuse_basis, http_protocol=http_protocol)
                if key is not None:
                    runtime.bound_parameters = parameters

        completed_eligible = spec.command.reuse.completed_eligible
        if (not self.work.has_candidate(key, completed_eligible=completed_eligible)
                and self._available_work_claims(task) is None):
            self._wait_for_work_claims(run, task)
            return

        try:
            input_reliance = self.input_reliance_admission.prepare(spec.command, inputs, accepted_snapshot)
            with outside(self._condition):
                basis_cut = self.input_reliance_admission.admit(input_reliance)
        except Exception as error:
            if self._pending(run, task):
                self._terminal_error(run, task, error, stage='admission.input_reliance')
            self._settled_task(run, task)
            return
        if not self._pending(run, task):
            self._settled_task(run, task)
            return

        # A candidate can change while the canonical reader holds the store.
        # Acquire resources for this consumer only after the actual route is selected.
        consumer = (run.run_id, spec.task_id)
        if key is not None and completed_eligible:
            completion = self.work.acquire_cached(key, consumer)
            if completion is not None:
                try:
                    self._pin_inputs(run, task, inputs, accepted_snapshot, input_reliance, basis_cut)
                    future = Future()
                    future.set_result(completion)
                    run.reuse_work(spec.task_id, None, key, future, completion.outcome, completion)
                except BaseException:
                    self.work.detach(None, consumer)
                    raise
                return

        target = self.work.join_target(key)
        if target is not None:
            generation_id, future = target
            self._pin_inputs(run, task, inputs, accepted_snapshot, input_reliance, basis_cut)
            if run.join_work(spec.task_id, generation_id, generation_id, key, future):
                self.work.attach(generation_id, future, consumer, run)
                run.record_count('joined_consumers', descriptor=task.descriptor)
                run.wait_for(task, 'shared_completion', self.clock_ns())
                self._fact(run, 'work.joined', task)
            else:
                # Keep the input pins, but capture a fresh admission on retry.
                runtime.input_reliance = runtime.basis_cut = runtime.accepted_snapshot = None
            return

        claims = self._available_work_claims(task)
        if claims is None:
            self._wait_for_work_claims(run, task)
            return
        return inputs, accepted_snapshot, input_reliance, basis_cut, key, claims, binding


    def _coordinate(self):
        try:
            while True:
                with self._condition:
                    self._settle()
                    if self.work.reap_unattached():
                        self._condition.notify_all()
                    self.graph.compact_unused_outputs(self._runs)
                    remaining = [run for run in self._runs.values() if not run.future.done()]
                    if (self._closing and not remaining and not self._admission_commits
                            and not self.work.has_submissions()):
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
                            probed = self.clock_ns()
                            readiness = self.graph.ready(run, task)
                            if not self._pending(run, task, allow_cancelled=structural_report):
                                continue
                            if readiness.status == 'waiting':
                                if task.descriptor.kind == 'command':
                                    run.wait_for(task, readiness.wait_reason, probed)
                                continue
                            current_wait = task.runtime.work_wait
                            if current_wait is not None and current_wait[0] in {'dependencies', 'scope_obligations'}:
                                run.close_wait(task, probed)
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
                self.work.evict_cache()
                self.acceptance.records.clear()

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
                            # A denied handoff can have a submitted Future and
                            # a durable start without a logical worker stage.
                            if task.start_confirmed and task.future is None and not task.physical_producer:
                                live |= self.work.has_submission(task.physical_id)
                            continue
                        future = task.future
                        if future is not None and not future.done():
                            live = True
                            continue
                        self._release_claims(task)
                        outcome = 'unknown' if task.physical_outcome == 'unknown' else 'failed'
                        if future is not None:
                            try:
                                if task.state in {'running', 'waiting_shared'}:
                                    observed = self._observe_physical(run, task, future)
                                    if observed.error is not None:
                                        raise observed.error
                                    completed = observed.completion
                                    run.observe_physical_completion(task.spec.task_id, future,
                                        completed.outcome, completed)
                                    if completed.outcome == 'unknown':
                                        outcome = 'unknown'
                                elif task.state != 'awaiting_acceptance':
                                    completed = future.result()
                                    if task.state == 'preparing_inputs' and completed[-1] is not None:
                                        with outside(self._condition):
                                            completed[-1].close()
                                    if getattr(completed, 'outcome', None) == 'unknown':
                                        outcome = 'unknown'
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
                        try:
                            self._settled_task(run, task)
                        except Exception as error:
                            self._record_failure(run, error, task, stage='drain', emergency=True, emit=False)
                    if live:
                        remaining.append(run)
                    else:
                        self._finish_failed(run)
                physical_pending = self.work.drain()
                if not remaining and not self._admission_commits and not physical_pending:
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
        result = self._make_result(run, 'unknown' if uncertain else 'failed', {}, 0, effects, unresolved)
        run.finish(result, publish_accounting=result._set_work_accounting)
        self._condition.notify_all()


    def _wake(self):
        with self._condition:
            self._condition.notify_all()


    def close(self, *, wait=True, cancel=False):
        with self._condition:
            if self._state == "running": self._state = "draining"
            if cancel:
                for run in (*self._runs.values(), *self._admission_commits.values()):
                    self._cancel_run(run, None)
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
            external.update(self.work.protected_accepted_uses())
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
                self.work.evict_cache()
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
            action_id=run.action_id, execution_domain_id=self.execution_domain_id,
            scope_progress=partial(self._run_scope_progress, run),
            obligation_progress=partial(self._run_obligation_progress, run),
            delivery_progress=partial(self._run_delivery_progress, run),
            estimate=partial(self._run_estimate, run),
            fulfillment=partial(self._run_fulfillment, run),
            work_accounting=partial(self._run_work_accounting, run),
            activity=partial(self._run_activity, run),
        )

    @synchronized
    def _cancel_run(self, run, scope_id):
        accepted = run.request_cancel(scope_id)
        if accepted:
            self.work.refresh_demand_for_run(run.run_id)
            self._condition.notify_all()
        return accepted

    @synchronized
    def _run_snapshot(self, run):
        return run.snapshot().as_dict()

    @synchronized
    def _run_workload_snapshot(self, run: RunState) -> WorkloadSnapshot:
        return run.workload_snapshot()

    @synchronized
    def _run_fulfillment(self, run, scope_id):
        return run.fulfillment_snapshot(scope_id)

    def _run_progress(
        self, run: RunState, *, group_by: ProgressGroup | None, key: str | None,
        offset: int, limit: int,
    ) -> ProgressSnapshot:
        validate_progress_query(group_by, key, offset, limit)
        with self._condition:
            captured = run.capture_progress(group_by, key, offset, limit)
        return project_progress(captured)

    @synchronized
    def _run_delivery_progress(self, run):
        return run.delivery_progress()

    def _run_scope_progress(self, run, parent_id, *, offset, limit):
        validate_progress_page(parent_id, offset, limit)
        with self._condition:
            if isinstance(run, str):
                run = self._runs[run]
            run_id, revision, parent_id, rows, offset, next_offset = run.capture_scope_progress(parent_id, offset, limit)
        return ScopeProgressSnapshot(run_id, revision, parent_id,
            tuple(ScopeProgressRow.from_capture(row) for row in rows), offset, next_offset)

    def _run_obligation_progress(self, run, scope_id, *, offset, limit):
        validate_progress_page(scope_id, offset, limit)
        with self._condition:
            if isinstance(run, str):
                run = self._runs[run]
            captured = run.capture_obligation_progress(scope_id, offset, limit)
        return ObligationProgressSnapshot(*captured)

    def _capture_estimate(self, run, now, activity_rows):
        tail = self.timing_history.interval(run.finalization_timing_key())
        if tail is None:
            return None
        rows = {generation: report.row(generation, command, consumers, now, producer) for
                report, generation, command, consumers, producer in activity_rows}
        pending = {key: task for key, task in run.tasks.items() if not is_terminal(task.state)}
        jobs, intervals, capacities = [], [tail], {}
        active_claims = Counter()
        for key, task in pending.items():
            spec, runtime = task.spec, task.runtime
            if (task.descriptor.kind != 'command' or task.cancelled or spec.condition
                    or spec.guards or spec.input_guards or task.state == 'waiting_shared'):
                return None
            active = task.state != 'pending'
            full = self.timing_history.interval(run.command_timing_key(task, 'command'))
            if full is None:
                return None
            intervals.append(full)
            lower, upper = full.p50, full.p90
            if task.state == 'running':
                stage = rows.get(task.physical_id)
                acceptance = self.timing_history.interval(run.command_timing_key(task, 'acceptance_tail'))
                if stage is None or stage.estimate is None or acceptance is None or stage.consumers != 1:
                    return None
                intervals.append(acceptance)
                elapsed = now - runtime.first_active_ns
                lower = max(lower - elapsed, stage.estimate.remaining_ns + acceptance.p50)
                upper = max(upper - elapsed, stage.estimate.remaining_ns + acceptance.p90)
            elif active:
                ended = runtime.invocation_ended_ns
                if ended is not None:
                    acceptance = self.timing_history.interval(run.command_timing_key(task, 'acceptance_tail'))
                    if acceptance is None:
                        return None
                    intervals.append(acceptance)
                    lower, upper, elapsed = acceptance.p50, acceptance.p90, now - ended
                else:
                    elapsed = now - runtime.first_active_ns
                if elapsed >= upper:
                    return None
                lower, upper = max(0, lower - elapsed), upper - elapsed
            claims = task.claims if active else self.scheduler.claims(spec)
            if active:
                active_claims.update(claims)
            capacities.update((resource, self.scheduler.capacity(resource)) for resource in claims)
            jobs.append(EstimateJob(key, frozenset(dep for dep in spec.deps if dep in pending),
                                    tuple(claims.items()), lower, upper, active))
        if any(used > active_claims[resource] for resource, used in self.scheduler.used.items()):
            # Other runs hold a permit and there is no trustworthy release forecast.
            return None
        estimate_age = max(interval.age_ns for interval in intervals)
        sample_count = min(interval.sample_count for interval in intervals)
        if run.finishing:
            elapsed = now - run._finalization_started_ns
            if elapsed >= tail.p90:
                return None
            tail = replace(tail, p50=max(0, tail.p50 - elapsed), p90=tail.p90 - elapsed)
        return tuple(jobs), capacities, tail, sample_count, estimate_age

    def estimate(self, run_id):
        return self._run_estimate(self._lookup(run_id))

    def _run_estimate(self, run):
        """Estimate a small closed graph using separately measured stage intervals."""
        with self._condition:
            now, revision = self.clock_ns(), run.revision
            if (run.cancel_requested or run.journal_failed or run.phase not in {'active', 'finishing'}
                    or len(run.tasks) > 64 or run.workload_snapshot().workload.total_status != 'exact'):
                return None
            activity_revision, _, activity_rows, _ = self.work.capture_activity(run.run_id, 0, 64)
            cached = run.estimate_cache
            if cached is not None and cached[:2] == (revision, activity_revision) and now - cached[2] < 2_000_000_000:
                previous = cached[3]
                return replace(previous, age_ns=now - cached[2]) if previous is not None else None
            captured = self._capture_estimate(run, now, activity_rows)
        estimate = None
        if captured is not None:
            jobs, capacities, finalization, samples, age = captured
            lower = schedule_duration(jobs, capacities, percentile='p50')
            upper = schedule_duration(jobs, capacities, percentile='p90')
            if lower is not None and upper is not None:
                estimate = RunEstimate(lower + finalization.p50, max(lower, upper) + finalization.p90,
                    'provisional', 'comparable_history_and_resource_schedule', revision, samples, 0, age,
                    finalization.p50, finalization.p90)
        with self._condition:
            if run.revision == revision:
                run.estimate_cache = revision, activity_revision, now, estimate
        return estimate

    def _run_work_accounting(self, run, *, group_by=None, key=None, offset=0, limit=100):
        validate_work_accounting_query(group_by, key, offset, limit)
        with self._condition:
            captured = run.capture_work_accounting(group_by, key, offset, limit)
        return captured.project()

    def _run_activity(self, run, *, offset, limit):
        validate_activity_query(offset, limit)
        with self._condition:
            if isinstance(run, str):
                run = self._runs[run]
            state_revision, phase, done = run.revision, run.phase, run.future.done()
            revision, now, rows, next_offset = self.work.capture_activity(run.run_id, offset, limit)
        return ActivitySnapshot(run.run_id, revision, state_revision, phase, done,
            tuple(report.row(generation, command, consumers, now, producer)
                  for report, generation, command, consumers, producer in rows),
            offset, next_offset)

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
                run.observe_delivery(receipt)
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
            release=lambda: self._release_result(run, amount), fulfillment_snapshot=run.fulfillment_snapshot())

    @synchronized
    def _release_result(self, run, amount):
        self._retained_result_bytes -= amount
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
            'retained_bytes': self._retained_result_bytes, **self.work.cache_statistics(),
            'accepted_values': len(self.acceptance.records),
            'effects': self.effects.statistics(), 'journal': dict(self.facts.statistics),
            'parallelism': self.scheduler.statistics()}
