"""One registered execution and the authoritative application of lifecycle changes."""

from __future__ import annotations

from concurrent.futures import Future
from contextlib import contextmanager
from dataclasses import dataclass, field
from hashlib import sha256
from threading import Event
from time import monotonic_ns
from types import MappingProxyType
from typing import Callable, Literal

from stratbox.shared.errors.failures import DiagnosticReference, ExecutionFailure

from .delivery import DeliveryIndex
from .hierarchy import ScopeHierarchy
from .obligations import ObligationIndex
from .snapshots import ProgressGroup, ProgressInput, RunStateSnapshot, WorkloadSnapshot
from .task import AcceptanceCommit, TaskOperation, TaskState, WorkStart, workload_scope_ids
from .transitions import RESULT_OUTCOMES, RunPhase, TaskStage, is_active, is_terminal, require, validate_finish
from .workload import EXPANSION_KINDS, ExpansionStep, TemplateShape, _WorkloadIndex
from .work_accounting import _WorkAccountingIndex


_FINALIZATION_STATUS: dict[str, Literal['pending', 'in_progress', 'finished']] = {
    RunPhase.ADMITTED.value: 'pending',
    RunPhase.ACTIVE.value: 'pending',
    RunPhase.FINISHING.value: 'in_progress',
    RunPhase.FINISHED.value: 'finished',
}


def _timing_key(*parts):
    return sha256(repr(parts).encode('utf-8')).hexdigest()


@dataclass(slots=True)
class RunRuntime:
    """Working objects and resource bookkeeping owned by execution mechanisms."""

    plan: object
    future: Future = field(default_factory=Future)
    diagnostics: object = None
    meter: object = None
    effect_ids: set = field(default_factory=set)
    capacity_reserved: bool = False
    admission_bytes: int = 0
    admission_nodes: int = 0
    catalog_snapshot: object = None
    error_catalog: object = None
    scope_failures: dict = field(default_factory=dict)
    result_keys: frozenset = frozenset()


@dataclass(frozen=True, slots=True)
class _CancelSignal:
    _read: Callable[[], bool]

    def is_set(self) -> bool:
        return self._read()


@dataclass(frozen=True, slots=True)
class _ControlAttempt:
    task_id: str | None
    scope_id: str | None


@dataclass(slots=True)
class _ControlUsage:
    """Bound the per-consumer audit metadata in ordinary lifecycle facts."""

    identities: dict[str, None] = field(default_factory=dict)
    truncated: bool = False

    def note(self, identity):
        if identity in self.identities:
            return
        if len(self.identities) >= 32:
            self.truncated = True
        else:
            self.identities[identity] = None

    def fact(self):
        if not self.identities:
            return {}
        result = {'control_decision_ids': tuple(self.identities)}
        if self.truncated:
            result['control_decision_ids_truncated'] = True
        return result


@dataclass(frozen=True, slots=True)
class _TaskFinish:
    outcome: str
    reason: str
    cancel_requested: bool
    findings: tuple
    diagnostic_refs: tuple
    outputs: dict
    output_uses: dict
    output_records: dict
    accepted_keys: frozenset
    output_bindings: dict | None


class RunState:
    """A single ordered registry and consistent lifecycle under the coordinator's condition."""

    __slots__ = (
        '_run_id', '_action_id', '_deadline', '_runtime', '_phase', '_outcome', '_revision',
        '_root_ids', '_tasks', '_tasks_view', '_registered', '_extra_scopes', '_diagnostic_contracts',
        '_diagnostic_contracts_view', '_scopes', '_scopes_view', '_scope_failure_refs',
        '_scope_failure_refs_view', '_failure_refs', '_accepted_scopes', '_expansion_steps',
        '_cancel_event', '_cancel_signal', '_binding', '_provider_references',
        '_provider_references_view', '_started_work', '_journal_failed', '_acceptance_unknown',
        '_workload', '_work_accounting', 'clock_ns', '_slot_wait', '_finalization',
        '_control_attempts', '_control_results', '_task_control_uses', '_scope_control_uses',
        '_cancelled_control_scopes', '_fulfillment', '_fulfillment_refs', '_hierarchy', '_obligations', '_delivery', '_observe_timing',
        '_timing_build', '_timing_catalog', '_finalization_started_ns', 'estimate_cache',
    )

    def __init__(self, run_id, plan, *, deadline=None, binding=None, provider_references=None,
                 catalog_snapshot=None, error_catalog=None, submitted_ns=None, clock_ns=monotonic_ns,
                 timing_observer=None):
        self._run_id = run_id
        self._action_id = getattr(plan, 'action_id', None)
        self._deadline = deadline
        self._runtime = RunRuntime(plan, catalog_snapshot=catalog_snapshot, error_catalog=error_catalog)
        self._phase = RunPhase.ADMITTED.value
        self._outcome = None
        self._revision = 0
        self._root_ids = ()
        self._registered = False
        self._tasks = {}
        self._tasks_view = MappingProxyType(self._tasks)
        self._extra_scopes = []
        self._diagnostic_contracts = {}
        self._diagnostic_contracts_view = MappingProxyType(self._diagnostic_contracts)
        self._scopes = {}
        self._scopes_view = MappingProxyType(self._scopes)
        self._scope_failure_refs = {}
        self._scope_failure_refs_view = MappingProxyType(self._scope_failure_refs)
        self._failure_refs = ()
        self._accepted_scopes = set()
        self._expansion_steps = {}
        self._cancel_event = Event()
        self._cancel_signal = _CancelSignal(self._cancel_event.is_set)
        self._binding = binding
        self._provider_references = dict(provider_references or ())
        self._provider_references_view = MappingProxyType(self._provider_references)
        self._started_work = self._journal_failed = self._acceptance_unknown = False
        self._workload = _WorkloadIndex()
        self.clock_ns = clock_ns
        self._work_accounting = _WorkAccountingIndex(clock_ns() if submitted_ns is None else submitted_ns)
        self._slot_wait = self._finalization = None
        self._control_attempts = {}
        self._control_results = {}
        self._task_control_uses = {}
        self._scope_control_uses = {}
        self._cancelled_control_scopes = set()
        self._fulfillment = {}
        self._fulfillment_refs = {}
        self._hierarchy = ScopeHierarchy()
        self._obligations = ObligationIndex()
        self._delivery = DeliveryIndex()
        self._observe_timing = timing_observer
        self._timing_build = getattr(plan, 'build_identity', None)
        self._timing_catalog = getattr(plan, 'catalog_identity', None)
        self._finalization_started_ns = self.estimate_cache = None

    def record_fulfillment(self, scope_id, records, reference):
        self._fulfillment[scope_id] = tuple(records)
        if reference is not None:
            self._fulfillment_refs[scope_id] = reference
            self._obligations.publish(records, reference)
        self._changed()

    def observe_fulfillment(self, record, expectation):
        if self._obligations.observe(record, expectation):
            self._changed()

    def observe_delivery(self, receipt):
        if receipt is not None and self._delivery.observe(receipt):
            self._changed()

    def delivery_progress(self):
        return {'revision': self.revision, **self._delivery.snapshot()}

    def fulfillment_snapshot(self, scope_id=None):
        keys = self._fulfillment.keys() if scope_id is None else (scope_id,)
        return (tuple(record for key in keys for record in self._fulfillment.get(key, ())),
                tuple((key, self._fulfillment_refs[key]) for key in keys if key in self._fulfillment_refs),
                self._revision)

    def record_count(self, counter, *, descriptor=None):
        self._work_accounting.record_count(counter, descriptor=descriptor)

    def record_timing(self, phase, kind, elapsed_ns, **classification):
        self._work_accounting.record_timing(phase, kind, elapsed_ns, **classification)

    def begin_timing(self, phase, kind, started_ns, **classification):
        return self._work_accounting.begin(phase, kind, started_ns, **classification)

    def close_timing(self, token, ended_ns, **options):
        return self._work_accounting.close(token, ended_ns, **options)

    @contextmanager
    def measure(self, phase, kind, **classification):
        """Measure a coordinator segment while its caller owns the condition."""
        token = self.begin_timing(phase, kind, self.clock_ns(), **classification)
        try:
            yield
        finally:
            self.close_timing(token, self.clock_ns())

    def await_run_slot(self, now_ns):
        self._slot_wait = self.begin_timing('waiting', 'run_slot', now_ns)

    def wait_for(self, task, reason, now_ns):
        current = task.runtime.work_wait
        if current is not None and current[0] == reason:
            return
        self.close_wait(task, now_ns)
        token = self.begin_timing('waiting', reason, now_ns, descriptor=task.descriptor)
        task.runtime.work_wait = (reason, token)

    def close_wait(self, task, now_ns=None, *, expected=None):
        current = task.runtime.work_wait
        if current is None or expected is not None and current[0] != expected:
            return
        task.runtime.work_wait = None
        self.close_timing(current[1], self.clock_ns() if now_ns is None else now_ns)

    def __getattr__(self, name):
        if name in RunRuntime.__dataclass_fields__:
            return getattr(self._runtime, name)
        raise AttributeError(name)

    @property
    def run_id(self):
        return self._run_id

    @property
    def action_id(self):
        return self._action_id

    @property
    def deadline(self):
        return self._deadline

    @property
    def runtime(self):
        return self._runtime

    @property
    def phase(self):
        return self._phase

    @property
    def revision(self):
        return self._revision

    @property
    def root_ids(self):
        return self._root_ids

    @property
    def tasks(self):
        return self._tasks_view

    @property
    def extra_scopes(self):
        return tuple(self._extra_scopes)

    @property
    def diagnostic_contracts(self):
        return self._diagnostic_contracts_view

    @property
    def scopes(self):
        return self._scopes_view

    @property
    def scope_failure_refs(self):
        return self._scope_failure_refs_view

    @property
    def failure_refs(self):
        return self._failure_refs

    @property
    def accepted_scopes(self):
        return frozenset(self._accepted_scopes)

    @property
    def started(self):
        return self._phase != RunPhase.ADMITTED.value

    @property
    def finishing(self):
        return self._phase == RunPhase.FINISHING.value

    @property
    def cancel(self):
        return self._cancel_signal

    @property
    def cancel_requested(self):
        return self._cancel_event.is_set()

    @property
    def binding(self):
        return self._binding

    @property
    def provider_references(self):
        return self._provider_references_view

    @property
    def started_work(self):
        return self._started_work

    @property
    def journal_failed(self):
        return self._journal_failed

    @property
    def acceptance_unknown(self):
        return self._acceptance_unknown

    def _changed(self):
        self._revision += 1

    def _task(self, task_id):
        task = self._tasks.get(task_id)
        require(task is not None, f'Task {task_id!r} is not registered')
        return task

    def _set_task_stage(self, task, stage):
        if task.descriptor.kind == 'command':
            if (self._observe_timing is not None and task.runtime.first_active_ns is None
                    and stage != 'pending' and not is_terminal(stage)):
                task.runtime.first_active_ns = self.clock_ns()
            self._workload.change_command_stage(task.descriptor, task.state, stage)
        task._state = stage

    def _new_tasks(self, specs, binding, parent_task_id=None, *, origins=None):
        pending = {}
        memberships = {}
        parent_scopes = expansion_ancestors = ()
        if parent_task_id is not None:
            parent = self._task(parent_task_id).descriptor
            parent_scopes = parent.workload_scope_ids
            expansion_ancestors = (*parent.expansion_ancestors, parent.task_id)
        origins = {} if origins is None else dict(origins)
        for spec in specs:
            require(spec.task_id not in self._tasks and spec.task_id not in pending,
                    f'Task {spec.task_id!r} is already registered')
            membership = memberships.get(spec.scope_id)
            if membership is None:
                membership = memberships[spec.scope_id] = workload_scope_ids(spec.scope_id, parent_scopes)
            pending[spec.task_id] = TaskState(spec, binding=binding, parent_task_id=parent_task_id,
                                             origins=origins, scope_membership=membership,
                                             expansion_ancestors=expansion_ancestors)
        return pending

    def _new_scope_contracts(self, scopes):
        contracts = {}
        for scope in scopes:
            require(scope.scope_id not in self._diagnostic_contracts and scope.scope_id not in contracts,
                    f'Scope {scope.scope_id!r} is already registered')
            contracts[scope.scope_id] = getattr(scope, 'diagnostic_contract', None)
        return contracts

    def register_initial(self, specs=None, *, origins=None):
        require(not self._registered and self.phase == RunPhase.ADMITTED.value,
                'Initial task registration has already finished')
        plan = self._runtime.plan
        tasks = self._new_tasks(plan.tasks if specs is None else specs, self._binding, origins=origins)
        scopes = tuple(getattr(plan, 'scopes', ()))
        contracts = self._new_scope_contracts(scopes)
        workload = self._workload.prepare_registration(tasks.values(), contracts)
        self._root_ids = tuple(tasks)
        self._tasks.update(tasks)
        self._diagnostic_contracts.update(contracts)
        self._workload.apply_registration(workload)
        self._hierarchy.register(scopes, tasks)
        for scope in scopes:
            self._workload.register_work_accounting_stage(getattr(scope, 'action_stage', None))
            self._obligations.register(scope)
        self._registered = True
        self._changed()

    def register_expansion(self, parent_task_id, step: ExpansionStep, specs, scopes, *, binding,
                           expansion, run_binding=None, provider_references=None, origins=None):
        task = self._expanding_task(parent_task_id)
        require(self.requests_execution(parent_task_id) and not self._journal_failed,
                'Expansion has no eligible demand')
        require(isinstance(step, ExpansionStep) and step.kind == task.descriptor.kind, 'Invalid expansion step')
        valid_key = isinstance(step.key, str) if step.kind == 'dispatch' else type(step.key) is int
        require(valid_key, 'Invalid expansion step key')
        steps = self._expansion_steps.get(parent_task_id, frozenset())
        require(step.key not in steps, f'Expansion step {step.key!r} was already registered')
        self._check_binding_activation(binding)
        if run_binding is not None:
            self._check_binding_activation(run_binding)
        scopes = tuple(scopes)
        tasks = self._new_tasks(specs, binding, parent_task_id, origins=origins)
        contracts = self._new_scope_contracts(scopes)
        selected = dict(provider_references) if provider_references is not None else None
        self._check_provider_references(selected)
        workload = self._workload.prepare_registration(tasks.values(), contracts)
        updated_workload = self._workload.prepare_step(parent_task_id, step, workload)

        self._tasks.update(tasks)
        self._extra_scopes.extend(scopes)
        self._diagnostic_contracts.update(contracts)
        self._expansion_steps.setdefault(parent_task_id, set()).add(step.key)
        self._binding = run_binding if run_binding is not None else self._binding
        if selected is not None:
            self._provider_references.update(selected)
        task.runtime.expansion = expansion
        self._set_task_stage(task, TaskStage.EXPANDING.value)
        self._workload.apply_step(parent_task_id, updated_workload, workload)
        self._hierarchy.register(scopes, tasks)
        for scope in scopes:
            self._workload.register_work_accounting_stage(getattr(scope, 'action_stage', None))
            self._obligations.register(scope)
        self._changed()

    def _expanding_task(self, task_id):
        task = self._task(task_id)
        require(self.phase == RunPhase.ACTIVE.value and task.descriptor.kind in EXPANSION_KINDS
                and task.state in {'pending', 'expanding'} and task._structural_completion is None,
                'Task cannot expand in its current stage')
        return task

    def _declaring_structure(self, task_id, kind, *, allow_cancelled=False):
        task = self._expanding_task(task_id)
        require(task.descriptor.kind == kind and (allow_cancelled or self.requests_execution(task_id)),
                'Task cannot declare this expansion workload')
        return task

    def declare_map_membership(self, task_id: str, *, count: int, template_shape: TemplateShape):
        task = self._declaring_structure(task_id, 'map', allow_cancelled=True)
        require(type(count) is int and 0 <= count <= task.spec.max_items, 'Invalid map membership size')
        if self._workload.declare_map(task_id, count, template_shape):
            self._changed()

    def declare_dispatch_branch(self, task_id: str, *, key: str, template_shape: TemplateShape):
        task = self._declaring_structure(task_id, 'dispatch')
        require(isinstance(key, str) and key in task.spec.alternatives, 'Invalid dispatch branch')
        if self._workload.declare_dispatch(task_id, key, template_shape):
            self._changed()

    def declare_repeat_pass(self, task_id: str, *, pass_number: int, template_shape: TemplateShape | None = None):
        task = self._declaring_structure(task_id, 'repeat')
        maximum = task.spec.max_passes
        require(type(pass_number) is int and 1 <= pass_number <= maximum, 'Invalid repeat pass number')
        if self._workload.declare_pass(task_id, pass_number, template_shape, last=pass_number == maximum):
            self._changed()

    def exhaust_repeat(self, task_id: str):
        self._declaring_structure(task_id, 'repeat')
        if self._workload.exhaust_repeat(task_id):
            self._changed()

    def start_run(self):
        require(self._registered and self.phase == RunPhase.ADMITTED.value, 'Run is not admitted')
        self.close_timing(self._slot_wait, self.clock_ns())
        self._slot_wait = None
        self._phase = RunPhase.ACTIVE.value
        self._changed()

    def begin_finish(self):
        require(self._registered and self.phase in {'admitted', 'active'}, 'Run cannot begin finishing')
        require(all(is_terminal(task.state) and (task.future is None or task.future.done())
                    and task._work_start is None for task in self._tasks.values()),
                'Run still has active tasks or unsettled work')
        now = self.clock_ns()
        self.close_timing(self._slot_wait, now)
        self._slot_wait = None
        self._finalization = self.begin_timing('finalization', 'run', now)
        self._finalization_started_ns = now
        self._phase = RunPhase.FINISHING.value
        self._changed()

    def finish(self, result, *, publish_accounting=None):
        require(self.finishing and not self._runtime.future.done(), 'Run has no active finishing reservation')
        require(result.outcome in RESULT_OUTCOMES, 'Invalid run outcome')
        require(not self._acceptance_unknown or result.outcome == 'unknown',
                'Run outcome cannot discard unknown acceptance')
        now = self.clock_ns()
        self.close_timing(self._finalization, now)
        self._finalization = None
        self._work_accounting.freeze(now)
        if self._observe_timing is not None:
            self._observe_timing(self.finalization_timing_key(), self.run_id,
                now - self._finalization_started_ns,
                successful=result.outcome == 'succeeded' and not self.cancel_requested)
        self._outcome = result.outcome
        self._phase = RunPhase.FINISHED.value
        self._changed()
        if publish_accounting is not None:
            publish_accounting(self.capture_work_accounting(None, None, 0, 100).project())
        self._runtime.future.set_result(result)

    def finalization_timing_key(self):
        return _timing_key('finalization', self._timing_build, self._timing_catalog,
                          self.action_id, len(self._tasks).bit_length())

    def command_timing_key(self, task, phase, mode=None):
        command = task.spec.command
        target = command.target
        source = getattr(target, 'source_id', None)
        return _timing_key(phase, self._timing_build, self._timing_catalog,
                          command.id, command.method.locator, source, mode or task.execution_mode or 'producer')

    def _observe_task_timing(self, task, finished):
        if self._observe_timing is None or task.runtime.first_active_ns is None:
            return
        runtime = task.runtime
        ended = self.clock_ns()
        identity = _timing_key(self.run_id, task.descriptor.task_id)
        successful = (finished.outcome == 'succeeded' and not finished.cancel_requested
                      and not self.cancel_requested and not self.journal_failed)
        self._observe_timing(self.command_timing_key(task, 'command'), identity,
            ended - runtime.first_active_ns, successful=successful)
        if runtime.invocation_ns is not None:
            self._observe_timing(self.command_timing_key(task, 'invocation'), identity,
                runtime.invocation_ns, successful=successful)
            self._observe_timing(self.command_timing_key(task, 'acceptance_tail'), identity,
                ended - runtime.invocation_ended_ns, successful=successful)

    def requests_execution(self, task_id):
        task = self._task(task_id)
        return self.phase == RunPhase.ACTIVE.value and is_active(task.state) and not (
            self.cancel_requested or task.cancelled)

    def control_allowed(self, *, task_id=None, scope_id=None):
        if self.cancel_requested or self._journal_failed:
            return False
        if scope_id is not None:
            if (scope_id not in self._diagnostic_contracts or scope_id in self._scopes
                    or any(scope_id == key or scope_id.startswith(key + '/')
                           for key in self._cancelled_control_scopes)):
                return False
        if task_id is not None:
            task = self._task(task_id)
            return task.state in {'pending', 'expanding'} and self.requests_execution(task_id)
        return scope_id is not None and self.phase in {'active', 'finishing'}

    def begin_control(self, key, *, task_id=None, scope_id=None):
        """Claim an eligible control site until its append is acknowledged."""
        token = _ControlAttempt(task_id, scope_id)
        if (key in self._control_attempts or key in self._control_results
                or not self.control_allowed(task_id=task_id, scope_id=scope_id)):
            return None
        self._control_attempts[key] = token
        return token

    def control_current(self, key, token):
        return (token is not None and self._control_attempts.get(key) is token
            and self.control_allowed(task_id=token.task_id, scope_id=token.scope_id))

    def confirm_control(self, key, token, result):
        if not self.control_current(key, token):
            return False
        del self._control_attempts[key]
        self._control_results[key] = result
        return True

    def reject_control(self, key, token, rejection):
        """Share a terminal refusal between consumers without a success receipt."""
        return self.confirm_control(key, token, rejection)

    def abandon_control(self, key, token):
        if self._control_attempts.get(key) is token:
            self._control_attempts.pop(key, None)

    def control_result(self, key):
        return self._control_results.get(key)

    def retain_control_bodies(self, task_id, bodies):
        """Keep exact, already owned bodies available to this expansion."""
        runtime = self._expanding_task(task_id).runtime
        if runtime.control_bodies is None:
            runtime.control_bodies = dict(bodies)
        else:
            runtime.control_bodies.update(bodies)

    def ancestor_control_bodies(self, task_id, references):
        """Use only the expansion ancestry's confirmed historical bindings."""
        remaining, bodies = set(references), {}
        parent_id = self._task(task_id).descriptor.parent_task_id
        while remaining and parent_id is not None:
            parent = self._task(parent_id)
            owned = parent.runtime.control_bodies or {}
            for reference in remaining.intersection(owned):
                bodies[reference] = owned[reference]
                remaining.remove(reference)
            parent_id = parent.descriptor.parent_task_id
        return bodies

    def note_control(self, decision_id, *, task_id=None, scope_id=None):
        if task_id is not None:
            self._task_control_uses.setdefault(task_id, _ControlUsage()).note(decision_id)
        if scope_id is not None:
            self._scope_control_uses.setdefault(scope_id, _ControlUsage()).note(decision_id)

    def control_usage(self, *, task_id=None, scope_id=None):
        usage = self._task_control_uses.get(task_id) if task_id is not None else self._scope_control_uses.get(scope_id)
        return usage.fact() if usage is not None else {}

    def request_cancel(self, scope_id=None):
        if self.phase == 'finished':
            return False
        if self.finishing:
            # Finalization can evaluate a scope-only condition. While that
            # evaluation is outside the coordinator, it remains cancellable.
            scope_control_active = any(attempt.task_id is None and attempt.scope_id is not None and (
                scope_id is None or attempt.scope_id == scope_id or attempt.scope_id.startswith(scope_id + '/'))
                for attempt in self._control_attempts.values())
            if not scope_control_active:
                return False
        if scope_id is None:
            if not self.cancel_requested:
                self._cancel_event.set()
                self._changed()
            return True
        matches = {task.descriptor.task_id for task in self._tasks.values()
                   if task.descriptor.scope_id == scope_id or task.descriptor.scope_id.startswith(scope_id + '/')}
        if not matches and scope_id not in self._diagnostic_contracts:
            raise ExecutionFailure('execution.unknown_scope')
        revision = self.revision
        new_scope = scope_id not in self._cancelled_control_scopes
        self._cancelled_control_scopes.add(scope_id)
        accepted = True if self.finishing else self.request_tasks_cancel(matches)
        if new_scope and self.revision == revision:
            self._changed()
        return accepted

    def request_task_cancel(self, task_id):
        return self.request_tasks_cancel((task_id,))

    def request_tasks_cancel(self, task_ids):
        if self.phase in {'finishing', 'finished'}:
            return False
        selected = set(task_ids)
        require(selected <= self._tasks.keys(), 'Cancellation names an unregistered task')
        affected = []
        # Parents are registered before their descendants.
        for task_id, task in self._tasks.items():
            if task_id not in selected and task.descriptor.parent_task_id not in selected:
                continue
            selected.add(task_id)
            if task.cancelled or not is_active(task.state):
                continue
            finish = None
            if (task.state == 'pending' and task.descriptor.kind not in {'map', 'collect'}
                    and task.future is None and task._work_start is None
                    and task._structural_completion is None and task._acceptance_commit is None):
                finish = self._prepare_task_finish(task, 'cancelled', reason='cancelled', requesting_cancel=True)
            affected.append((task, finish))

        for task, finish in affected:
            task._cancelled = True
            if finish is not None:
                self._apply_task_finish(task, finish)
        if affected:
            self._changed()
        return True

    def _check_provider_references(self, references):
        if references is not None:
            require(all(references.get(role) == previous for role, previous in self._provider_references.items()),
                    'A resolved provider reference cannot be replaced')

    def _check_binding_activation(self, binding):
        require(binding is self._binding or (
            binding is not None and self._binding is not None
            and binding.runtime_activation_id == self._binding.runtime_activation_id),
            'A binding must belong to the run activation')

    def refine_binding(self, binding, provider_references, *, task_id=None, task_binding=None):
        task = self._task(task_id) if task_id is not None else None
        references = dict(provider_references)
        self._check_provider_references(references)
        require(task is not None or task_binding is None, 'Binding refinement requires a task')
        self._check_binding_activation(binding)
        if task_binding is not None:
            self._check_binding_activation(task_binding)
        changed = (binding is not self._binding or references != self._provider_references
                   or task is not None and task_binding is not None and task_binding is not task._binding)
        if changed:
            self._binding = binding
            self._provider_references.update(references)
            if task_binding is not None:
                task._binding = task_binding
            self._changed()

    def accept_scope_outputs(self, scope_id, names):
        selected = {(scope_id, name) for name in names}
        if not selected <= self._accepted_scopes:
            self._accepted_scopes.update(selected)
            self._changed()

    def scope_output_accepted(self, scope_id, name):
        return (scope_id, name) in self._accepted_scopes

    def record_scope_outcome(self, scope_id, outcome, failure_refs=()):
        require(self.finishing and scope_id in self._diagnostic_contracts and scope_id not in self._scopes
                and outcome in RESULT_OUTCOMES, 'Scope outcome cannot be recorded')
        refs = tuple(failure_refs)
        self._scopes[scope_id] = outcome
        self._scope_failure_refs[scope_id] = refs
        self._changed()

    def record_failure_refs(self, refs):
        refs = tuple(refs)
        if refs != self._failure_refs:
            self._failure_refs = refs
            self._changed()

    def mark_journal_failure(self, *, acceptance_unknown=False):
        if not self._journal_failed or acceptance_unknown and not self._acceptance_unknown:
            self._journal_failed = True
            self._acceptance_unknown |= acceptance_unknown
            self._changed()

    def mark_acceptance_unknown(self):
        if not self._acceptance_unknown:
            self._acceptance_unknown = True
            self._changed()

    def set_wait_ticket(self, task_id, ticket):
        task = self._task(task_id)
        require(task.state == 'pending' and type(ticket) is int and ticket >= 0,
                'Only a pending task may take a valid scheduling ticket')
        if task.wait_ticket is None:
            task._wait_ticket = ticket
            self._changed()
        else:
            require(task.wait_ticket == ticket, 'A pending scheduling ticket cannot be replaced')

    def _pending_command(self, task_id, *, requires_capacity=False):
        task = self._task(task_id)
        require(task.state == 'pending' and task.descriptor.kind == 'command'
                and task._work_start is None and not task.start_confirmed and task.future is None
                and self.requests_execution(task_id),
                'Task is not eligible for physical work')
        if requires_capacity:
            require(task.capacity_reserved, 'Task has no completion capacity reservation')
        return task

    def begin_input_preparation(self, task_id, future):
        task = self._pending_command(task_id)
        require(not task.inputs_prepared and isinstance(future, Future) and task.claims.get('worker', 0) > 0,
                'Input preparation requires a new worker handoff')
        task._future = future
        self._set_task_stage(task, TaskStage.PREPARING_INPUTS.value)
        task._wait_ticket = None
        self._changed()

    def inputs_prepared(self, task_id, future, prepared):
        task = self._task(task_id)
        if task.state != 'preparing_inputs' or task.future is not future:
            return False
        require(future.done() and not future.cancelled() and future.exception() is None,
                'Input preparation has no successful result')
        inputs, parameters, records, values, pins = prepared
        working = task.runtime
        working.owned_inputs, working.bound_parameters = inputs, parameters
        working.restored_input_records, working.restored_input_values = records, values
        working.restored_input_pins = pins
        task._future = None
        task._inputs_prepared = True
        self._set_task_stage(task, TaskStage.PENDING.value)
        self._changed()
        return True

    def reserve_work_start(self, task_id, physical_id, generation_id, work_key):
        task = self._pending_command(task_id, requires_capacity=True)
        require(bool(physical_id and generation_id), 'Physical start has no work or generation identity')
        token = WorkStart(self.run_id, task_id, physical_id, generation_id, work_key)
        task._work_start = token
        self._changed()
        return token

    def work_start_current(self, task_id, token):
        task = self._task(task_id)
        return token is not None and task.state == 'pending' and task._work_start is token

    def abandon_work_start(self, task_id, token, *, confirmed=False):
        if not self.work_start_current(task_id, token):
            return False
        task = self._task(task_id)
        if confirmed:
            task._physical_id = token.physical_id
            task._start_confirmed = True
        task._work_start = None
        self._changed()
        return True

    def start_work(self, task_id, token, future, *, worker_claims):
        """Record the logical side of an already dispatched physical handoff."""
        if not self.work_start_current(task_id, token):
            return False
        task = self._task(task_id)
        require(self.requests_execution(task_id) and isinstance(future, Future) and task.capacity_reserved
                and not task.claims and worker_claims.get('worker', 0) > 0,
                'Physical start has no eligible worker handoff')
        self._attach_physical_work(task, 'producer', token.physical_id, token.generation_id, token.work_key,
                                   future, TaskStage.RUNNING.value)
        task._work_start = None
        task._start_confirmed = True
        self._started_work = True
        self._changed()
        return True

    def _attach_physical_work(self, task, mode, physical_id, generation_id, work_key, future, stage):
        self._set_task_stage(task, stage)
        task._future = future
        task._execution_mode = mode
        task._physical_id = physical_id
        task._generation_id = generation_id
        task._work_key = work_key
        task._wait_ticket = None

    def join_work(self, task_id, physical_id, generation_id, work_key, future):
        task = self._pending_command(task_id, requires_capacity=True)
        require(bool(physical_id and generation_id) and isinstance(future, Future),
                'Shared work has no physical handoff')
        if future.done():
            return False
        self._attach_physical_work(task, 'shared', physical_id, generation_id, work_key, future,
                                   TaskStage.WAITING_SHARED.value)
        self._changed()
        return True

    def reuse_work(self, task_id, physical_id, work_key, future, physical_outcome, completion=None):
        task = self._pending_command(task_id, requires_capacity=True)
        require(isinstance(future, Future) and future.done() and not future.cancelled()
                and future.exception() is None and physical_outcome in RESULT_OUTCOMES,
                'Reuse requires a known completed physical result')
        self._attach_physical_work(task, 'reused', physical_id, None, work_key, future,
                                   TaskStage.AWAITING_ACCEPTANCE.value)
        task._physical_outcome = physical_outcome
        task.runtime.physical_completion = completion
        self.close_wait(task)
        self.record_count('cache_hits', descriptor=task.descriptor)
        self._changed()

    def account_physical_completion(self, task, future, invocation_started, observed_ns):
        require(task.state in {'running', 'waiting_shared'} and task.future is future,
                'Logical task no longer owns its physical handoff')
        waiting = task.runtime.work_wait
        if waiting is not None and waiting[0] == 'shared_completion' and invocation_started:
            self.record_count('joined_with_invocation', descriptor=task.descriptor)
        self.close_wait(task, observed_ns)

    def observe_physical_completion(self, task_id, future, physical_outcome, completion=None):
        task = self._task(task_id)
        if task.state not in {'running', 'waiting_shared'} or task.future is not future:
            return False
        require(future.done() and (physical_outcome is None or physical_outcome in RESULT_OUTCOMES),
                'Physical work has no observable completion')
        task._physical_outcome = physical_outcome
        task.runtime.physical_completion = completion
        self._set_task_stage(task, TaskStage.AWAITING_ACCEPTANCE.value)
        self._changed()
        return True

    def begin_acceptance(self, task_id, future):
        task = self._task(task_id)
        require(task.state == 'awaiting_acceptance' and task.physical_outcome is not None
                and isinstance(future, Future) and task.claims.get('worker', 0) > 0,
                'Acceptance needs observed physical work and a worker handoff')
        task._future = future
        self._set_task_stage(task, TaskStage.ACCEPTING.value)
        self._changed()

    def reserve_commit(self, task_id, commit_id):
        task = self._task(task_id)
        require(task.state == 'accepting' and task.future is not None and task.future.done()
                and not task.future.cancelled() and task.future.exception() is None
                and task.capacity_reserved and bool(commit_id), 'Commit requires a prepared exact group')
        token = AcceptanceCommit(self.run_id, task_id, commit_id)
        task._acceptance_commit = token
        task._acceptance_commit_id = commit_id
        self._set_task_stage(task, TaskStage.COMMITTING.value)
        self._changed()
        return token

    def commit_is_current(self, task_id, token):
        task = self._task(task_id)
        return token is not None and task.state == 'committing' and task._acceptance_commit is token

    def reserve_structural_completion(self, task_id):
        task = self._task(task_id)
        require(task.state in {'pending', 'expanding'} and task.descriptor.kind != 'command'
                and task._structural_completion is None, 'Structural completion has no eligible task')
        token = TaskOperation(self.run_id, task_id)
        task._structural_completion = token
        self._changed()
        return token

    def finish_task(self, task_id, outcome, *, reason, token=None, findings=(),
                    outputs=None, output_uses=None, output_records=None, accepted_keys=(),
                    output_bindings=None):
        task = self._task(task_id)
        finish = self._prepare_task_finish(task, outcome, reason=reason, token=token,
            findings=findings, outputs=outputs, output_uses=output_uses, output_records=output_records,
            accepted_keys=accepted_keys, output_bindings=output_bindings)
        if finish is None:
            return False
        self._apply_task_finish(task, finish)
        self._changed()
        return True

    def _prepare_task_finish(self, task, outcome, *, reason, token=None, findings=(),
                             outputs=None, output_uses=None, output_records=None,
                             accepted_keys=(), output_bindings=None, requesting_cancel=False):
        reserved = task._structural_completion if reason == 'graph' else task._acceptance_commit
        if token is not None and token is not reserved:
            return None
        validate_finish(task.descriptor.kind, task.state, outcome, reason)
        require(task._work_start is None, 'Task has an unresolved work start')
        require(task._structural_completion is None or token is task._structural_completion or reason == 'drain',
                'Task has an unresolved structural outcome')
        require(task._acceptance_commit is None or token is task._acceptance_commit or reason == 'drain',
                'Task has an unresolved acceptance group')
        cancel_requested = self.cancel_requested or task.cancelled or requesting_cancel
        require(reason != 'cancelled' or cancel_requested, 'Task cancellation was not requested')
        require(task.physical_outcome != 'unknown' or outcome == 'unknown', 'Task cannot discard unknown physical work')
        require(task.future is None or task.future.done(), 'Task still has an unresolved future')
        require(reason != 'validated_empty' or task.future is not None and not task.future.cancelled()
                and task.future.exception() is None, 'Empty completion must be validated')
        require(task.state != 'committing' or reason != 'drain' or outcome == 'unknown',
                'A drained acceptance reservation has an unknown outcome')

        selected = dict(outputs or ())
        uses = dict(output_uses or ())
        records = dict(output_records or ())
        keys = frozenset(accepted_keys)
        findings = tuple(findings)
        diagnostic_refs = tuple(item.diagnostic_id for item in findings[:32])
        bindings = None if output_bindings is None else dict(output_bindings)
        require(reason in {'graph', 'confirmed'}
                or not (selected or uses or records or keys or bindings is not None),
                'Only an established outcome can publish outputs')
        require(uses.keys() == selected.keys() and records.keys() <= selected.keys(),
                'Outputs and their selected uses must be published together')
        require(not keys or reason == 'confirmed' and is_terminal(outcome),
                'Only confirmed groups can publish acceptance keys')
        return _TaskFinish(outcome, reason, cancel_requested, findings, diagnostic_refs,
                           selected, uses, records, keys, bindings)

    def _apply_task_finish(self, task, finish):
        self.close_wait(task)
        task._findings, task._diagnostic_refs = finish.findings, finish.diagnostic_refs
        task._outputs = MappingProxyType(finish.outputs)
        task._output_uses = MappingProxyType(finish.output_uses)
        task._output_records = MappingProxyType(finish.output_records)
        task._accepted_keys = finish.accepted_keys
        task.runtime.control_bodies = None
        task.runtime.expansion = ({'output_bindings': finish.output_bindings}
            if finish.output_bindings is not None else None)
        if finish.reason == 'confirmed' and not getattr(getattr(task.spec, 'command', None), 'fulfillment', ()):
            self._accepted_scopes.update((task.descriptor.scope_id, name) for name in finish.outputs)
        if finish.reason == 'commit_unknown' or task.state == 'committing' and finish.reason == 'drain':
            self._acceptance_unknown = True
        task._acceptance_commit = task._structural_completion = None
        task._terminal_cancel_requested = finish.cancel_requested
        if task.descriptor.kind in EXPANSION_KINDS:
            self._workload.close_structure(task.descriptor.task_id,
                condition_skipped=finish.reason == 'readiness' and finish.outcome == 'skipped')
        if task.descriptor.kind == 'command':
            self._observe_task_timing(task, finish)
        self._set_task_stage(task, finish.outcome)
        task._wait_ticket = None

    def release_task_future(self, task_id):
        task = self._task(task_id)
        require(is_terminal(task.state) and (task.future is None or task.future.done()),
                'Only a terminal task can release its completed operation')
        task._future = None

    def compact_task(self, task_id, *, final=False):
        task = self._task(task_id)
        require(is_terminal(task.state), 'Active tasks cannot release their registered specification')
        task._spec = task.descriptor
        task._outputs = MappingProxyType({})
        task._accepted_keys = frozenset()
        self._expansion_steps.pop(task_id, None)
        self._task_control_uses.pop(task_id, None)
        if final:
            task._output_records = task._output_uses = MappingProxyType({})
            task.runtime.expansion = None

    def compact_run(self):
        require(self.finishing or self.phase == RunPhase.FINISHED.value,
                'Active runs cannot release their plan')
        self._runtime.plan = None
        self._runtime.scope_failures.clear()
        self._extra_scopes.clear()
        self._control_attempts.clear()
        self._control_results.clear()
        self._scope_control_uses.clear()
        self._cancelled_control_scopes.clear()

    def release_result_metadata(self):
        require(self.phase == RunPhase.FINISHED.value, 'Only finished runs can release their result metadata')
        self._runtime.diagnostics = None
        self._runtime.catalog_snapshot = None
        for task in self._tasks.values():
            task._findings = tuple(
                item if isinstance(item, DiagnosticReference) else DiagnosticReference(item.diagnostic_id, item.code)
                for item in task._findings
            )

    def workload_snapshot(self) -> WorkloadSnapshot:
        return WorkloadSnapshot(
            run_id=self.run_id,
            revision=self.revision,
            phase=self.phase,
            run_outcome=self._outcome,
            cancel_requested=self.cancel_requested,
            finalization_status=_FINALIZATION_STATUS[self.phase],
            workload=self._workload.command_snapshot(),
            expansion=self._workload.expansion_snapshot(),
        )

    def capture_progress(self, group_by: ProgressGroup | None, key: str | None,
                         offset: int, limit: int) -> ProgressInput:
        run = self.workload_snapshot()
        if group_by is None:
            return ProgressInput(run, group_by, (), offset, 0, None)
        rows, group_count, next_offset = self._workload.group_snapshot(
            group_by, key, offset, limit, run.workload.total_status)
        return ProgressInput(run, group_by, rows, offset, group_count, next_offset)

    def capture_scope_progress(self, parent_id, offset, limit):
        rows, next_offset = self._hierarchy.capture(self, self._workload, parent_id, offset, limit)
        return self.run_id, self.revision, parent_id, rows, offset, next_offset

    def capture_obligation_progress(self, scope_id, offset, limit):
        rows, next_offset = self._obligations.capture(scope_id, offset, limit)
        return self.run_id, self.revision, scope_id, rows, offset, next_offset

    def capture_work_accounting(self, group_by, key, offset, limit):
        index = self._work_accounting
        return index.capture(self._workload,
            run_id=self.run_id, state_revision=self.revision, phase=self.phase,
            run_outcome=self._outcome, cancel_requested=self.cancel_requested,
            now_ns=None if index.finished else self.clock_ns(),
            group_by=group_by, key=key, offset=offset, limit=limit)

    def snapshot(self):
        binding = self._binding
        resources = self._runtime.meter.usage() if self._runtime.meter is not None else {}
        return RunStateSnapshot(
            self.run_id, self.action_id, getattr(binding, 'intent_id', None),
            getattr(binding, 'plan_identity', None), getattr(binding, 'catalog_identity', None),
            getattr(binding, 'binding_id', None), self.phase, self._outcome, self.cancel_requested,
            self.root_ids, self.revision,
            tuple(task._snapshot(run_cancelled=self.cancel_requested) for task in self._tasks.values()),
            tuple(self._diagnostic_contracts), tuple(self._scopes.items()), tuple(dict(resources).items()),
            self._failure_refs, tuple(self._scope_failure_refs.items()),
        )
