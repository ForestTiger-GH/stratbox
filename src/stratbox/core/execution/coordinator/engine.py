"""Single authority for execution transitions, settlement, failure and drain."""
from __future__ import annotations
from collections import deque
from concurrent.futures import Future
from dataclasses import replace
from threading import Condition, Event, RLock, Thread, current_thread, local
from time import monotonic
from typing import Mapping
from uuid import uuid4
from contextlib import contextmanager
from stratbox.shared.errors import DiagnosticBuffer, DiagnosticLocation, StratboxValueError
from stratbox.shared.errors.failures import ExecutionFailure, DiagnosticReference as _DiagnosticReference
from stratbox.core.observability.diagnostics import normalize_exception
from stratbox.core.execution.admission.binding import AdmissionContext
from stratbox.core.execution.admission.plans import inspect_plan, snapshot_plan, replace_record, AdmissionRejected
from stratbox.core.execution.values.owned import seal_plan_inputs
from stratbox.core.execution.acceptance.uses import unsuccessful
from stratbox.core.limits import BudgetMeter
from stratbox.shared.data.materials.carriers import staged_references

from stratbox.core.execution.coordinator.state import _Task, _Run, _TaskSummary
from stratbox.core.execution.values.generations import _WorkGeneration
from stratbox.core.execution.acceptance.validation import validate as _validate
from stratbox.core.execution.graph.expressions import resolve, task_origin, scope_origin
from stratbox.core.execution.results import RunHandle, RunResult
from stratbox.core.observability.diagnostics.registry import DiagnosticScope
from stratbox.core.observability.facts import FactContext
from stratbox.core.execution.coordinator.context import make_context
from stratbox.core.execution.coordinator.synchronization import synchronized, outside


class Coordinator:
    def __init__(self, *, providers, settings, journal, values, staging, scheduler,
                 build_identity, error_catalog, catalog_identity):
        self.providers, self.settings, self.journal = providers, settings, journal
        self.error_catalog, self.catalog_identity = error_catalog, catalog_identity
        self.build_identity = build_identity
        self._condition = Condition(RLock())
        self._state, self._failure = 'running', None
        self._closed_event, self._worker_local = Event(), local()
        self._admitting = self._admission_pauses = 0
        self._admission_commits = {}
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
              acceptance_records=None, commit_id=None, reservation_id=None, **data):
        terminal = kind in {'run.finished', 'work.finished', 'work.reused', 'work.consumer_finished'}
        service_fact = terminal or kind in {'run.admitted', 'run.started', 'work.started', 'work.joined'}
        protected_terminal = terminal and (task.capacity_reserved if task is not None else run.capacity_reserved)
        if run.journal_failed and not protected_terminal:
            return None
        command = getattr(getattr(task, 'spec', None), 'command', None)
        metadata = {'catalog_identity': getattr(run.binding, 'catalog_identity', None)}
        if task is not None:
            if output_name in task.output_uses:
                data.update(task.output_uses[output_name].fact())
            metadata.update(action_id=getattr(command, 'id', None),
                action_kind='command' if command else getattr(task.spec, 'kind', 'command'),
                origin=task_origin(task))
            dependencies = tuple(getattr(task.spec, 'deps', ()))
            metadata['dependency_count' if service_fact else 'dependencies'] = (
                len(dependencies) if service_fact else dependencies)
            if task.binding is not None:
                metadata['binding_id'] = task.binding.binding_id
            if command is not None:
                metadata['action_stage'] = command.action_stage
                if output_name is not None:
                    metadata['data_stage'] = command.data_stages.get(output_name)
        if 'origin' not in metadata and 'origin' not in data:
            tasks = [run.tasks[key] for key in run.root_ids] if run.root_ids else list(run.tasks.values())
            metadata['origin'] = 'notification' if tasks and all(task_origin(item) == 'notification' for item in tasks) else 'data'
        physical_id = getattr(task, 'physical_id', None)
        context = FactContext(run.run_id,
            scope_id if scope_id is not None else getattr(getattr(task, 'spec', None), 'scope_id', ''),
            getattr(command, 'id', None), physical_id, physical_id + ':1' if physical_id else None,
            metadata, run.error_catalog)
        if reservation_id is None:
            if task is not None and task.capacity_reserved:
                reservation_id = run.run_id + ':' + task.spec.task_id
            elif run.capacity_reserved:
                reservation_id = 'plan:' + run.run_id
        if terminal:
            data['journal_failed'] = run.journal_failed
            data['diagnostic_details_status'] = 'publication_failed' if run.journal_failed else 'retained'
        try:
            with outside(self._condition):
                fact = (self.facts.append(context, kind, output_name=output_name,
                        reservation_id=reservation_id, **data)
                    if acceptance_records is None else self.facts.commit_acceptance(context,
                        commit_id=commit_id, records=acceptance_records, kind=kind,
                        reservation_id=reservation_id, **data))
            return fact if protected_terminal or not run.journal_failed else None
        except Exception as error:
            active = any(item.state in {'running', 'waiting_shared'} for item in run.tasks.values())
            if not active and not run.effect_ids and not run.started_work:
                raise
            run.journal_failed = True
            run.acceptance_unknown |= acceptance_records is not None and getattr(error, 'outcome', None) == 'unknown'
            cause = self._record_failure(run, error, task, stage='journal', emergency=True, emit=False)
            statuses = tuple(getattr(self.effects.cached(key), 'status', 'unknown') for key in run.effect_ids)
            status = 'unknown' if 'unknown' in statuses else 'confirmed' if 'confirmed' in statuses else 'rejected' if statuses else 'none'
            self._retain_diagnostic(run, self._diagnostic(run, 'journal.publication_failed', task, stage='journal',
                context={'event_kind': kind, 'stage': 'append', 'effect_status': status},
                cause_refs=(cause.diagnostic_id,), outcome='unknown'
                    if status == 'unknown' or run.acceptance_unknown else 'failed'),
                task, emergency=True, emit=False)
            return None


    @property
    def state(self):
        with self._condition: return self._state


    @property
    def failure(self):
        with self._condition: return self._failure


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
        if current_thread() is self._thread or getattr(self._worker_local,"active",False):
            raise ExecutionFailure("execution.reentrant_wait")
        return self._closed_event.wait(timeout)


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
                    remaining = None if deadline is None else deadline - monotonic()
                    if remaining is not None and remaining <= 0:
                        raise ExecutionFailure('execution.quiescence_timeout')
                    self._condition.wait(remaining)
                if self._state != 'running':
                    raise ExecutionFailure('execution.service_closed')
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
            binding = self.admission.bind(owned)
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
                run = _Run(value_owner.split(':', 1)[1],owned,{task.task_id:_Task(task, binding=binding) for task in owned.tasks},
                    deadline=monotonic()+min(durations) if durations else None,
                    binding=binding, provider_references={item.role: item for item in binding.providers},
                    catalog_snapshot=catalog_snapshot, error_catalog=selected_errors)
                run.diagnostics = DiagnosticBuffer(capacity=self.settings.diagnostic_capacity,
                    max_bytes=self.settings.max_diagnostic_bytes,factory=lambda value:self._diagnostic(run,value))
                run.action_id = owned.action_id
                run.diagnostic_contracts = {scope.scope_id: scope.diagnostic_contract for scope in owned.scopes}
                self.admission.verify_providers(run)
                # Deadline belongs to active logical demand. A producer's run
                # clock cannot terminate another consumer of its generation.
                run.meter = BudgetMeter(replace(self.settings.run_limits, seconds=None))
                for task in run.tasks.values():
                    if set(getattr(task.spec,"deps",()))-run.tasks.keys(): raise ExecutionFailure("plan.unknown_dependency")
                    for resource,amount in self.scheduler.claims(task).items():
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
                    catalog_identity=owned.catalog_identity)
                run.root_ids = tuple(ids)
                run.plan = replace_record(owned,tasks=())
                run.admission_nodes,run.admission_bytes = reservation.nodes,reservation.bytes
                self._runs[run.run_id] = run
                if self._state == 'failed':
                    cause = self._record_failure(run, ExecutionFailure(self._failure),
                        stage='coordinator', emergency=True, emit=False)
                    run.failure_refs = (cause.diagnostic_id,)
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


    def status(self, run_id):
        return self._handle(self._runs[run_id]).snapshot()


    def cancel(self, run_id, scope_id=None):
        return self._handle(self._runs[run_id]).cancel(scope_id)


    def result(self, run_id, timeout=None):
        return self._runs[run_id].future.result(timeout)


    def _settled_task(self, run, task):
        from stratbox.core.execution.inputs.canonical import release_restored_inputs
        release_restored_inputs(task)
        self.acceptance.release_prepared(run, task)
        task.findings = self._findings(run, task.findings, task)
        self._fact(run, 'work.reused' if task.reused else 'work.finished' if task.physical_producer
            else 'work.consumer_finished', task, outcome=task.state,
            physical_outcome=task.physical_outcome,
            diagnostic_refs=tuple(item.diagnostic_id for item in task.findings[:32]),
            diagnostic_count=len(task.findings), diagnostic_refs_truncated=len(task.findings) > 32)
        self.admission.release_completion(run, task)
        task.owned_inputs = None
        task.accepted_snapshot = None
        task.authority_queries.clear()
        task.bound_parameters = None
        task.consumed_basis = ()
        task.qualification_evaluations = ()
        owner = run.run_id + ':' + task.spec.task_id
        self.staging.release('input:' + owner)
        self._values.release('input:' + owner)
        self._values.release('acceptance:' + owner)
        self.staging.release('plan-input:' + owner)
        self._values.release('plan-input:' + owner)
        task.input_keys.clear()
        task.future = None
        generation = self.work.generations.get(task.generation_id)
        if generation is not None:
            generation.demands.pop((run.run_id, task.spec.task_id), None)
            generation.consumers.discard((run.run_id, task.spec.task_id))
            if not generation.consumers and generation.future.done():
                self.staging.release('producer:' + generation.generation_id)
                self._values.release('producer:' + generation.generation_id)
                self.work.generations.pop(generation.generation_id, None)


    def _settle(self):
        for run in tuple(self._runs.values()):
            if run.future.done():
                continue
            for task in tuple(run.tasks.values()):
                if task.state == 'preparing_inputs':
                    if not task.future.done():
                        continue
                    self.scheduler.release(task)
                    try:
                        (task.owned_inputs, task.bound_parameters, task.restored_input_records,
                            task.restored_input_values, task.restored_input_pins) = task.future.result()
                        task.inputs_prepared = True
                        task.state = 'pending'
                    except Exception as error:
                        task.state, task.findings = 'failed', (self._record_failure(run,error,task),)
                        self._values.release('input:' + run.run_id + ':' + task.spec.task_id)
                    task.future = None
                    continue
                if task.state in {'running', 'waiting_shared'} and task.future.done():
                    if task.physical_producer:
                        self.scheduler.release(task)
                        generation = self.work.generations.get(task.generation_id)
                        if generation is not None:
                            generation.state = 'settling'
                        if self.work.inflight.get(task.work_key) is generation:
                            self.work.inflight.pop(task.work_key, None)
                    task.state = 'awaiting_acceptance'
                if task.state == 'awaiting_acceptance':
                    try:
                        completion = task.future.result()
                        task.physical_outcome = completion.outcome
                        generation = self.work.generations.get(task.generation_id)
                        if generation is not None:
                            task.authority_queries.update(generation.authority_queries)
                            task.persistent_authority_read |= generation.persistent_authority_read
                    except Exception as error:
                        task.state, task.findings = getattr(error, 'outcome', 'failed'), (self._record_failure(run,error,task),)
                        self._settled_task(run, task)
                        continue
                    if self.scheduler.used.get('worker', 0) >= self.settings.max_workers:
                        continue
                    self.scheduler.used['worker'] = self.scheduler.used.get('worker', 0) + 1
                    task.claims = {'worker': 1}
                    task.state = 'accepting'
                    task.future = self.scheduler.submit('acceptance', task.claims, self.acceptance.prepare, run, task,
                        completion, self.acceptance.snapshot_for(run, task))
                    task.future.add_done_callback(lambda _future: self._wake())
                    continue
                if task.state != 'accepting' or not task.future.done():
                    continue
                self.scheduler.release(task)
                effective_outcome = None
                try:
                    selected, outcome, findings, records = task.future.result()
                    cancelled = run.cancel.is_set() or task.cancelled
                    effective_outcome = 'cancelled' if cancelled and outcome != 'unknown' else outcome
                    if effective_outcome != outcome:
                        selected = {name: value for name, value in selected.items()
                            if effective_outcome in task.spec.command.outputs[name].outcomes}
                    task.outputs, task.state = dict(selected), effective_outcome
                    task.findings = self._findings(run, findings, task)
                    task.output_records = records
                    if run.journal_failed:
                        task.outputs, task.state = {}, 'failed'
                    else:
                        owner = 'output:' + run.run_id + ':' + task.spec.task_id
                        self.staging.pin(self._values.references(task.outputs), owner)
                        self._values.pin_graph(task.outputs, owner)
                        self.acceptance.commit(run, task)
                    generation = self.work.generations.get(task.generation_id)
                    reuse = task.spec.command.reuse
                    if (task.physical_producer and task.work_key and outcome == 'succeeded'
                            and not findings and reuse.completed_eligible and not task.persistent_authority_read):
                        physical = generation.future.result()
                        cached_values = (physical.outputs, physical.consumed_basis, physical.qualifications)
                        if not self._values.references(cached_values):
                            amount = self._values.size(cached_values)
                            if self.work.cache_bytes + self.work.retained_bytes + amount <= self.settings.max_retained_bytes:
                                self.work.completed[task.work_key] = physical
                                self._values.pin_graph(cached_values, 'cache:' + task.work_key)
                                self.work.cache_bytes += amount
                except Exception as error:
                    owner = 'output:' + run.run_id + ':' + task.spec.task_id
                    self.staging.release(owner)
                    self._values.release(owner)
                    task.state = 'unknown' if effective_outcome == 'unknown' or task.physical_outcome == 'unknown' else getattr(error, 'outcome', 'failed')
                    task.outputs, task.findings = {}, (self._record_failure(run,error,task),)
                self._settled_task(run, task)


    def _finish(self, run):
        # Freeze terminal demand before any required publication releases the
        # condition. A later cancellation reports False instead of promising a
        # transition after the terminal outcome has already been selected.
        run.finishing = True
        roots = [run.tasks[key] for key in run.root_ids]
        good = all(task.state in {"succeeded", "partial", "skipped"} for task in roots if getattr(task.spec, "required", True))
        uncertain = run.acceptance_unknown or any(task.state == "unknown" for task in roots if getattr(task.spec, "required", True))
        uncertain |= any(self.effects.cached(key) is None or self.effects.cached(key).status == "unknown" for key in run.effect_ids)
        outcome = "cancelled" if run.cancel.is_set() else ("partial" if any(task.state == "partial" for task in roots if task.spec.required) else "succeeded") if good else "unknown" if uncertain else "failed"
        if uncertain: outcome = "unknown"
        scopes = {scope.scope_id: scope for scope in (*getattr(run.plan, "scopes", ()), *run.extra_scopes)}
        available = {}
        visiting = set()
        def settle_scope(scope):
            if scope.scope_id in run.scopes: return run.scopes[scope.scope_id]
            if scope.scope_id in visiting: raise ExecutionFailure("scope.cycle")
            visiting.add(scope.scope_id)
            child_states = tuple(settle_scope(scopes[key]) for key in scope.required_scopes)
            children_ok = all(state in {"succeeded", "partial"} for state in child_states)
            required = [run.tasks[key] for key in scope.required_tasks if key in run.tasks]
            values, errors, pending = self.scopes.assess(run, scope)
            waiting, findings = self.scopes.obligations(run, scope, scope.required_effects)
            accepted = {name: value for name, value in values.items() if name not in errors and name not in pending}
            available[scope.scope_id] = accepted
            self.scopes.publish(run, scope, tuple(accepted))
            partial = any(t.state == "partial" for t in required) or "partial" in child_states
            good_tasks = all(t.state in {"succeeded", "partial"} for t in required)
            state = ("partial" if partial else "succeeded") if children_ok and good_tasks and not errors and not pending and not waiting and not findings and (not partial or scope.acceptance.partial_allowed) else "failed"
            if state == 'failed':
                state = unsuccessful((*child_states, *(task.state for task in required), 'failed'))
            run.scopes[scope.scope_id] = state
            own = self._findings(run,
                (*[item for codes in errors.values() for item in codes], *findings), scope=scope)
            causes = tuple(dict.fromkeys((
                *(item.diagnostic_id for item in own),
                *(ref for key in scope.required_scopes for ref in run.scope_failure_refs.get(key, ())),
                *(item.diagnostic_id for task in required if task.state not in {'succeeded', 'partial'}
                    for item in task.findings))))[:32]
            run.scope_failure_refs[scope.scope_id] = causes if state not in {'succeeded', 'partial'} else ()
            self._fact(run, "scope.completed", scope_id=scope.scope_id, action_id=scope.action_id,
                action_kind=scope.kind, parent_scope_id=scope.parent_id, required_scopes=scope.required_scopes, outcome=state,
                origin=scope_origin(run,scope), diagnostic_refs=run.scope_failure_refs[scope.scope_id],
                action_stage=scope.action_stage)
            visiting.remove(scope.scope_id)
            return state
        for scope in scopes.values(): settle_scope(scope)
        root_scopes = [scope for scope in scopes.values() if scope.parent_id is None and scope.required]
        if any(run.scopes[scope.scope_id] not in {"succeeded", "partial"} for scope in root_scopes) and outcome not in {"unknown", "cancelled"}:
            outcome = "failed"
        if outcome != 'succeeded':
            run.failure_refs = tuple(dict.fromkeys((
                *(ref for scope in root_scopes for ref in run.scope_failure_refs.get(scope.scope_id, ())),
                *(item.diagnostic_id for task in roots
                    if task.spec.required and task.state not in {'succeeded', 'skipped'}
                    for item in task.findings))))[:32]
        outputs = {}
        accepted_names = set().union(*(available[scope.scope_id].keys() for scope in root_scopes)) if root_scopes else set(run.plan.outputs)
        for name, reference in run.plan.outputs.items():
            if name in accepted_names:
                try: outputs[name] = resolve(run, reference)
                except (KeyError, AttributeError): pass
        amount = self._values.size(outputs)
        if run.journal_failed:
            outputs, amount = {}, 0
            if outcome != "unknown": outcome = "failed"
            run.failure_refs = tuple(item.diagnostic_id for item in run.diagnostics
                if item.code == 'journal.publication_failed')[-32:] or run.failure_refs
        if self.work.retained_bytes + self.work.cache_bytes + amount > self.settings.max_retained_bytes:
            for key in self.work.completed:
                self._values.release('cache:' + key)
            self.work.completed.clear()
            self.work.cache_bytes = 0
        if self.work.retained_bytes + amount > self.settings.max_retained_bytes:
            outputs, outcome = {}, "failed"
            occurrence = self._diagnostic(run, 'value.retention_capacity_exhausted', stage='retention')
            self._retain_diagnostic(run, occurrence)
            run.failure_refs = (occurrence.diagnostic_id,)
            amount = 0
        self.work.retained_bytes += amount
        self._fact(run, "run.finished", outcome=outcome, diagnostic_refs=run.failure_refs,
            diagnostic_count=len(run.diagnostics) + getattr(run.diagnostics, 'omitted_count', 0))
        self.admission.release_plan(run)
        if run.journal_failed:
            self.work.retained_bytes -= amount
            outputs, amount = {}, 0
            if outcome != "unknown": outcome = "failed"
            run.failure_refs = tuple(item.diagnostic_id for item in run.diagnostics
                if item.code == 'journal.publication_failed')[-32:] or run.failure_refs
        # A completed run keeps its result owner and diagnostics, not every
        # intermediate or worker Future that happened to produce that result.
        result = self._make_result(run, outcome, outputs, amount)
        for task in run.tasks.values():
            self.admission.release_completion(run, task)
            self.staging.release("output:" + run.run_id + ":" + task.spec.task_id)
            self.staging.release("input:" + run.run_id + ":" + task.spec.task_id)
            self._values.release("output:" + run.run_id + ":" + task.spec.task_id)
            self._values.release("input:" + run.run_id + ":" + task.spec.task_id)
            self._values.release('plan-input:' + run.run_id + ':' + task.spec.task_id)
            self.staging.release('plan-input:' + run.run_id + ':' + task.spec.task_id)
            task.outputs = {}
            task.future = None
            from stratbox.core.execution.inputs.canonical import release_restored_inputs
            release_restored_inputs(task)
            task.owned_inputs = task.bound_parameters = None
            task.accepted_snapshot = None
            task.authority_queries.clear()
            task.spec = _TaskSummary(task.spec.task_id, task.spec.scope_id, task.spec.required, task_origin(task))
            task.expansion = None
            task.accepted_keys.clear()
            task.input_keys.clear()
            task.output_records.clear()
            task.output_uses.clear()
        run.plan = None
        run.scope_failures.clear()
        run.extra_scopes.clear()
        self.admission.compact(run)
        self.staging.release("admission:" + run.run_id)
        self._values.release("admission:" + run.run_id)
        run.future.set_result(result)
        self._condition.notify_all()


    def _coordinate(self):
        try:
            while True:
                with self._condition:
                    self._settle()
                    self.work.release_unused(self._runs)
                    remaining = [run for run in self._runs.values() if not run.future.done()]
                    if self._closing and not remaining and not self._admission_commits:
                        return
                    for run_id in tuple(self._order):
                        run = self._runs.get(run_id)
                        if run is None:
                            continue
                        # Result release can remove any completed queue member
                        # while a required append temporarily unlocks the state.
                        self._order.remove(run_id)
                        self._order.append(run_id)
                        if run.future.done():
                            continue
                        if not run.started:
                            active = sum(r.started and not r.future.done() for r in self._runs.values())
                            if active >= self.settings.active_runs:
                                continue
                            run.started = True
                            self._fact(run, "run.started")
                        if run.deadline is not None and monotonic() >= run.deadline:
                            run.cancel.set()
                        for task in tuple(run.tasks.values()):
                            if task.state == "expanding":
                                if run.journal_failed:
                                    task.state = "blocked"; continue
                                try:
                                    self.graph.advance(run, task)
                                    self.graph.output_uses(run, task)
                                    owner = 'output:' + run.run_id + ':' + task.spec.task_id
                                    if task.outputs:
                                        self.staging.pin(self._values.references(task.outputs), owner)
                                        self._values.pin_graph(task.outputs, owner)
                                except Exception as error:
                                    task.state, task.findings = "failed", (self._record_failure(run,error,task),)
                                continue
                            if task.state != "pending":
                                continue
                            if run.journal_failed:
                                task.state = "blocked"; continue
                            if (run.cancel.is_set() or task.cancelled) and getattr(task.spec, 'kind', 'command') not in {'map', 'collect'}:
                                task.state = "cancelled"
                                continue
                            if not self.graph.ready(run, task):
                                continue
                            if getattr(task.spec, "kind", "command") != "command":
                                try:
                                    self.graph.advance(run, task)
                                    self.graph.output_uses(run, task)
                                    owner = 'output:' + run.run_id + ':' + task.spec.task_id
                                    if task.outputs:
                                        self.staging.pin(self._values.references(task.outputs), owner)
                                        self._values.pin_graph(task.outputs, owner)
                                except Exception as error:
                                    task.state, task.findings = "failed", (self._record_failure(run,error,task),)
                                continue
                            condition = getattr(task.spec, "condition", None)
                            if condition is not None:
                                conditions = condition if isinstance(condition, tuple) else (condition,)
                                matched = True
                                for clause in conditions:
                                    value = resolve(run, clause.value)
                                    for part in clause.path.split(".") if clause.path else ():
                                        value = value[part] if isinstance(value, Mapping) else getattr(value, part)
                                    matched &= value == clause.equals
                                if not matched:
                                    task.state = "skipped"
                                    continue
                            if task.spec.command.scientific_limitations:
                                # Competence belongs to this selected logical
                                # use; an existing physical result cannot waive it.
                                task.state = 'failed'
                                task.findings = (self._diagnostic(run,'scientific.binding_unavailable',task,
                                    stage='binding',context={'subject':task.spec.command.scientific_limitations[0]}),)
                                task.findings = self._findings(run, task.findings, task)
                                continue
                            try:
                                inputs = task.owned_inputs if task.inputs_prepared else resolve(run, task.spec.inputs)
                                if not task.inputs_prepared:
                                    task.bound_parameters = resolve(run, task.spec.command.parameters)
                                for name, port in task.spec.command.inputs.items():
                                    if name in inputs:
                                        from stratbox.actions.model.contracts import canonical_input_refs
                                        if task.inputs_prepared or not canonical_input_refs(inputs[name], port):
                                            _validate(port, inputs[name])
                                    elif port.required: raise ExecutionFailure('input.required', context={"subject":name})
                            except (KeyError, ValueError, TypeError, ExecutionFailure) as error:
                                task.state, task.findings = "blocked", (self._record_failure(run,error,task),)
                                continue
                            try:
                                for role in getattr(task.spec.command, "required_providers", ()):
                                    self.admission.resolve_bound(run, role, task)
                            except ExecutionFailure as error:
                                task.state, task.findings = "failed", (self._record_failure(run,error,task),)
                                continue
                            from stratbox.core.execution.inputs.canonical import canonical_references
                            if (not task.inputs_prepared and canonical_references(task, inputs, run)
                                    or not self._values.described((inputs, task.bound_parameters))):
                                if self.scheduler.used.get('worker', 0) >= self.settings.max_workers:
                                    continue
                                self.scheduler.used['worker'] = self.scheduler.used.get('worker', 0) + 1
                                task.claims, task.state = {'worker': 1}, 'preparing_inputs'
                                task.future = self.scheduler.submit('input_preparation', task.claims,
                                    self.runner.prepare_inputs, run, task, inputs, task.bound_parameters)
                                task.future.add_done_callback(lambda _future: self._wake())
                                continue
                            accepted_snapshot = self.acceptance.snapshot_for(run, task, inputs)
                            try:
                                self.admission.reserve_completion(run, task, accepted_snapshot,
                                    inputs=inputs)
                                # A durable writer can delay this read. Keep
                                # cancellation and status independent of it.
                                with outside(self._condition):
                                    basis_cut = self.journal.knowledge_cut()
                            except Exception as error:
                                task.state, task.findings = 'failed', (self._record_failure(
                                    run, error, task, stage='admission.completion'),)
                                continue
                            # Reservation I/O releases the condition. A cancel
                            # or service failure can win before any handler,
                            # cached use, or shared-generation join starts.
                            if run.cancel.is_set() or task.cancelled:
                                task.state = 'cancelled'
                                self.admission.release_completion(run, task)
                                continue
                            if self._state == 'failed' or run.journal_failed:
                                task.state = 'blocked'
                                self.admission.release_completion(run, task)
                                continue
                            # Every logical consumer owns a temporal capture,
                            # including completed reuse and shared-work joins.
                            # Physical handler context is absent on those paths.
                            task.basis_cut = basis_cut
                            key = self.work.key(run, task, inputs, accepted_snapshot)
                            if key in self.work.completed and task.spec.command.reuse.completed_eligible:
                                task.owned_inputs = inputs
                                task.accepted_snapshot = accepted_snapshot
                                owner = 'input:' + run.run_id + ':' + task.spec.task_id
                                self._values.pin_graph((inputs, task.bound_parameters), owner)
                                self.staging.pin(self._values.references((inputs, task.bound_parameters)), owner)
                                task.input_keys = self.acceptance.input_keys(run, task, inputs)
                                task.future = Future()
                                task.future.set_result(self.work.completed[key])
                                task.state, task.reused = 'awaiting_acceptance', True
                                continue
                            if key is not None and key in self.work.inflight:
                                generation = self.work.inflight[key]
                                self.work.active_demands(generation)
                            else:
                                generation = None
                            if (generation is not None and generation.state == 'running'
                                    and generation.joinable and not generation.future.done()):
                                self.staging.pin(self._values.references((inputs, task.bound_parameters)), "input:" + run.run_id + ":" + task.spec.task_id)
                                self._values.pin_graph((inputs, task.bound_parameters), "input:" + run.run_id + ":" + task.spec.task_id)
                                task.future, task.physical_id = generation.future, generation.generation_id
                                task.generation_id = generation.generation_id
                                generation.demands[(run.run_id, task.spec.task_id)] = (run, task)
                                generation.consumers.add((run.run_id, task.spec.task_id))
                                task.state, task.work_key = "waiting_shared", key
                                task.owned_inputs = inputs
                                task.accepted_snapshot = accepted_snapshot
                                task.input_keys = self.acceptance.input_keys(run, task, inputs)
                                self._fact(run, "work.joined", task)
                                continue
                            claims = self.scheduler.claims(task)
                            waiter = self.scheduler.reservation_waiter(self._runs)
                            reserved = self.scheduler.claims(waiter) if waiter is not None and waiter is not task else {}
                            if any(claims.get(r,0) > 0 and self.scheduler.used.get(r, 0) + claims[r] + n > self.scheduler.capacity(r) for r,n in reserved.items()) or any(self.scheduler.used.get(r, 0) + n > self.scheduler.capacity(r) for r, n in claims.items()):
                                if task.wait_ticket is None:
                                    task.wait_ticket = self.scheduler.next_ticket
                                    self.scheduler.next_ticket += 1
                                continue
                            task.physical_id = uuid4().hex
                            task.generation_id = task.physical_id
                            try:
                                self._values.reserve_working(task.physical_id,
                                    self._values.size(inputs) + self._values.size(task.spec.command.settings)
                                    + self._values.size(task.bound_parameters) + self._values.size(task.spec.command.target
                                        if task.spec.command.target is not None else run.plan.target))
                            except ValueError as error:
                                task.state, task.findings = 'failed', (self._record_failure(run,error,task),)
                                continue
                            self._fact(run, "work.started", task)
                            if run.journal_failed:
                                self._values.release_working(task.physical_id)
                                task.state = "blocked"; continue
                            owned_inputs = inputs
                            self.staging.pin(self._values.references((inputs, task.bound_parameters)), "input:" + run.run_id + ":" + task.spec.task_id)
                            self._values.pin_graph((inputs, task.bound_parameters), "input:" + run.run_id + ":" + task.spec.task_id)
                            self._values.release('plan-input:' + run.run_id + ':' + task.spec.task_id)
                            self.staging.release('plan-input:' + run.run_id + ':' + task.spec.task_id)
                            for r, n in claims.items(): self.scheduler.used[r] = self.scheduler.used.get(r, 0) + n
                            task.state, task.claims, task.work_key = "running", claims, key
                            run.started_work = True
                            task.wait_ticket = None
                            task.owned_inputs = owned_inputs
                            task.accepted_snapshot = accepted_snapshot
                            task.input_keys = self.acceptance.input_keys(run, task, inputs)
                            generation = _WorkGeneration(task.physical_id, key, {(run.run_id, task.spec.task_id): (run, task)},
                                consumers={(run.run_id, task.spec.task_id)})
                            task.physical_producer = True
                            self.work.generations[task.physical_id] = generation
                            task.future = self.scheduler.submit(task.spec.command.action_stage, task.claims,
                                self.runner.execute, run, task, task.owned_inputs)
                            generation.future = task.future
                            task.future.add_done_callback(lambda _future: self._wake())
                            if key is not None:
                                self.work.inflight[key] = generation
                            # One newly admitted producer per run per fair pass.
                            break
                        active_states = {"pending", "running", "waiting_shared", "expanding",
                            "awaiting_acceptance", "accepting", "committing", "preparing_inputs"}
                        for task in run.tasks.values():
                            if task.state not in active_states:
                                self.admission.release_completion(run, task)
                        if all(t.state not in active_states for t in run.tasks.values()):
                            self._finish(run)
                    self._condition.wait(0.01)
        except BaseException as error:
            self._begin_failure(error)
            self._drain_failure()
        finally:
            # Only the coordinator owns pool shutdown. No accepted dependency
            # chain loses its executor when close(wait=False) begins draining.
            self.scheduler.pool.shutdown(wait=True)
            try:
                self.admission.close()
            except Exception as error:
                self._begin_failure(error)
            if self._observer_dispatcher is not None: self._observer_dispatcher.close()
            with self._condition:
                for key in self.work.completed:
                    self._values.release('cache:' + key)
                self.work.completed.clear(); self.acceptance.records.clear()
                self.work.cache_bytes = 0
                if self._state != "failed": self._state = "closed"
                self._closed_event.set()
                self._condition.notify_all()
                self.staging.close()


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
                run.failure_refs = (occurrence.diagnostic_id,)
                for task in run.tasks.values():
                    if task.state in {"pending","expanding"}: task.state = "blocked"
            self._condition.notify_all()


    def _drain_failure(self):
        """Observe every already-dispatched physical future before ending its run."""
        while True:
            with self._condition:
                remaining = []
                for run in tuple(self._runs.values()):
                    if run.future.done(): continue
                    live = False
                    for task in run.tasks.values():
                        if task.state not in {"running","waiting_shared", "awaiting_acceptance", "accepting", "committing", "preparing_inputs"}: continue
                        future = task.future
                        if future is not None and not future.done(): live = True; continue
                        self.scheduler.release(task)
                        if future is not None:
                            try:
                                completed = future.result()
                                if task.state == 'preparing_inputs' and completed[-1] is not None:
                                    completed[-1].close()
                            except BaseException as error:
                                self._record_failure(run,error,stage="drain",emergency=True,emit=False)
                        self.acceptance.release_prepared(run, task)
                        self.admission.release_completion(run, task)
                        self.staging.release("input:" + run.run_id + ":" + task.spec.task_id)
                        self._values.release("input:" + run.run_id + ":" + task.spec.task_id)
                        self._values.release("acceptance:" + run.run_id + ":" + task.spec.task_id)
                        from stratbox.core.execution.inputs.canonical import release_restored_inputs
                        release_restored_inputs(task)
                        task.state,task.outputs,task.future,task.owned_inputs,task.bound_parameters = "failed",{},None,None,None
                        task.accepted_snapshot = None
                        task.input_keys.clear(); task.accepted_keys.clear()
                    if live: remaining.append(run)
                    else: self._finish_failed(run)
                if not remaining and not self._admission_commits:
                    self.work.inflight.clear()
                    for generation in self.work.generations.values():
                        self.staging.release('producer:' + generation.generation_id)
                        self._values.release('producer:' + generation.generation_id)
                        self._values.release_working(generation.generation_id)
                    self.work.generations.clear()
                    return
                self._condition.wait(0.01)


    def _finish_failed(self,run):
        run.finishing = True
        uncertain = any(self.effects.cached(key) is None or self.effects.cached(key).status == "unknown" for key in run.effect_ids)
        for task in run.tasks.values():
            self.admission.release_completion(run, task)
            if task.physical_id is not None:
                self._values.release_working(task.physical_id)
            self.staging.release("output:" + run.run_id + ":" + task.spec.task_id)
            self.staging.release("input:" + run.run_id + ":" + task.spec.task_id)
            for prefix in ('output:', 'input:', 'acceptance:', 'plan-input:'):
                self._values.release(prefix + run.run_id + ':' + task.spec.task_id)
                self.staging.release(prefix + run.run_id + ':' + task.spec.task_id)
            from stratbox.core.execution.inputs.canonical import release_restored_inputs
            release_restored_inputs(task)
            task.outputs,task.future,task.owned_inputs,task.expansion,task.bound_parameters = {},None,None,None,None
            task.accepted_snapshot = None
            task.authority_queries.clear()
            task.spec = _TaskSummary(task.spec.task_id,task.spec.scope_id,task.spec.required,task_origin(task))
            task.accepted_keys.clear(); task.input_keys.clear()
            task.output_records.clear(); task.output_uses.clear()
        run.plan = None
        self.admission.release_plan(run)
        run.scope_failures.clear()
        run.extra_scopes.clear()
        self.admission.compact(run)
        self.staging.release("admission:" + run.run_id)
        self._values.release('admission:' + run.run_id)
        run.future.set_result(self._make_result(run,"unknown" if uncertain else "failed",{},0))
        self._condition.notify_all()


    def _wake(self):
        with self._condition:
            self._condition.notify_all()


    def close(self, *, wait=True, cancel=False):
        with self._condition:
            if self._state == "running": self._state = "draining"
            if cancel:
                for run in (*self._runs.values(), *self._admission_commits.values()):
                    if not run.future.done() and not run.finishing: run.cancel.set()
            self._condition.notify_all()
        if wait and current_thread() is not self._thread and not getattr(self._worker_local,"active",False):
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
            for task in run.tasks.values():
                pinned.update(task.accepted_keys | task.input_keys)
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
        return RunHandle(run.run_id, run.future,
            cancel=lambda scope_id: self._cancel_run(run, scope_id), snapshot=lambda: self._run_snapshot(run))

    @synchronized
    def _cancel_run(self, run, scope_id):
        if run.future.done() or run.finishing:
            return False
        if scope_id is None:
            run.cancel.set()
        else:
            matches = [task for task in run.tasks.values()
                if task.spec.scope_id == scope_id or task.spec.scope_id.startswith(scope_id + '/')]
            if not matches:
                raise ExecutionFailure('execution.unknown_scope')
            for task in matches:
                task.cancelled = True
                if task.state in {'pending', 'expanding'} and getattr(task.spec, 'kind', 'command') not in {'map', 'collect'}:
                    task.state = 'cancelled'
        self._condition.notify_all()
        return True

    @synchronized
    def _run_snapshot(self, run):
        return {'run_id': run.run_id, 'tasks': {key: task.state for key, task in run.tasks.items()},
            'scopes': dict(run.scopes), 'done': run.future.done(), 'action_id': run.action_id,
            'intent_id': run.binding.intent_id, 'plan_identity': run.binding.plan_identity,
            'catalog_identity': run.binding.catalog_identity, 'binding_id': run.binding.binding_id,
            'resources': dict(run.meter.usage()),
            'waiting_tickets': {key: task.wait_ticket for key, task in run.tasks.items() if task.wait_ticket is not None}}

    def _make_result(self, run, outcome, outputs, amount):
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
        accepted_keys = self.acceptance.result_keys(run, outputs)
        self.staging.pin(self._values.references(outputs), 'result:' + run.run_id)
        self._values.pin_graph(outputs, 'result:' + run.run_id)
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
        self.staging.release('result:' + run.run_id)
        self._values.release('result:' + run.run_id)
        for task in run.tasks.values():
            task.outputs.clear()
            task.accepted_keys.clear()
        self._runs.pop(run.run_id, None)
        run.catalog_snapshot = None
        self.admission.release(run)
        try:
            self._order.remove(run.run_id)
        except ValueError:
            pass
        self._condition.notify_all()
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
