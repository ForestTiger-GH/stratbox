"""The registered task descriptor, lifecycle and separate working context."""

from __future__ import annotations

from concurrent.futures import Future
from dataclasses import dataclass, field
from types import MappingProxyType

from .snapshots import TaskStateSnapshot
from .transitions import TaskStage, is_terminal


def command_classification(spec) -> tuple[str | None, str | None]:
    """Read the action stage and ID shared by templates and registered tasks."""
    command = getattr(spec, 'command', None)
    return getattr(command, 'action_stage', None), getattr(command, 'id', None)


def workload_scope_ids(scope_id: str, parent_ids: tuple[str, ...]) -> tuple[str, ...]:
    """Combine the task's path prefixes with its expansion parent's membership."""
    prefixes = (scope_id[:index] for index, character in enumerate(scope_id) if character == '/')
    return tuple(dict.fromkeys((scope_id, *prefixes, *parent_ids)))


def spec_origin(spec, memo=None):
    """Classify static origin using the task and any admitted template shape."""
    if memo is None:
        memo = {}
    key = id(spec)
    if key in memo:
        return memo[key]
    command = getattr(spec, 'command', None)
    if command is not None:
        effects = command.effects
        origin = 'notification' if effects and effects <= {'notification.state', 'notification.deliver'} else 'data'
    else:
        templates = (getattr(spec, 'template', None),)
        if getattr(spec, 'kind', None) == 'dispatch':
            templates = tuple(spec.alternatives.values())
        children = [child for template in templates if template is not None for child in template.tasks]
        origin = 'notification' if children and all(spec_origin(child, memo) == 'notification'
                                                   for child in children) else getattr(spec, 'origin', 'data')
    memo[key] = origin
    return origin


@dataclass(frozen=True, slots=True)
class TaskDescriptor:
    task_id: str
    scope_id: str
    required: bool
    kind: str
    origin: str
    parent_task_id: str | None = None
    command_id: str | None = None
    action_stage: str | None = None
    workload_scope_ids: tuple[str, ...] = ()
    expansion_ancestors: tuple[str, ...] = ()

    @classmethod
    def from_spec(cls, spec, parent_task_id=None, *, origins=None, scope_membership=(), expansion_ancestors=()):
        action_stage, command_id = command_classification(spec)
        return cls(spec.task_id, spec.scope_id, spec.required, getattr(spec, 'kind', 'command'),
                   spec_origin(spec, origins), parent_task_id, command_id, action_stage, scope_membership, expansion_ancestors)


@dataclass(slots=True)
class TaskRuntime:
    """Operational objects owned by the mechanisms preparing and using them."""

    claims: dict = field(default_factory=dict)
    expansion: dict | None = None
    owned_inputs: object = None
    bound_parameters: object = None
    accepted_snapshot: object = None
    input_reliance: object = None
    input_keys: set = field(default_factory=set)
    restored_input_records: dict = field(default_factory=dict)
    restored_input_values: dict = field(default_factory=dict)
    restored_input_pins: object = None
    control_bodies: dict | None = None
    authority_queries: dict = field(default_factory=dict)
    persistent_authority_read: bool = False
    basis_cut: object = None
    effect_ids: set = field(default_factory=set)
    capacity_reserved: bool = False
    settlement_only: bool = False
    physical_completion: object = None
    work_wait: tuple[str, int] | None = None
    first_active_ns: int | None = None
    invocation_ns: int | None = None
    invocation_ended_ns: int | None = None


@dataclass(frozen=True, slots=True)
class TaskOperation:
    run_id: str
    task_id: str


@dataclass(frozen=True, slots=True)
class WorkStart(TaskOperation):
    physical_id: str
    generation_id: str
    work_key: str | None


@dataclass(frozen=True, slots=True)
class AcceptanceCommit(TaskOperation):
    commit_id: str


_EMPTY = MappingProxyType({})


class TaskState:
    """One logical occurrence. Lifecycle writes go through its registered run."""

    __slots__ = (
        '_spec', '_descriptor', '_runtime', '_state', '_cancelled', '_binding', '_future',
        '_work_start', '_structural_completion', '_acceptance_commit', '_acceptance_commit_id',
        '_execution_mode', '_physical_id', '_generation_id', '_work_key', '_physical_outcome',
        '_start_confirmed', '_wait_ticket', '_inputs_prepared', '_findings', '_diagnostic_refs',
        '_outputs', '_output_records', '_output_uses', '_accepted_keys', '_terminal_snapshot',
        '_terminal_cancel_requested',
    )

    def __init__(self, spec, *, binding=None, parent_task_id=None, origins=None, scope_membership=(), expansion_ancestors=()):
        self._spec = spec
        self._descriptor = TaskDescriptor.from_spec(
            spec, parent_task_id, origins=origins, scope_membership=scope_membership, expansion_ancestors=expansion_ancestors)
        self._runtime = TaskRuntime()
        self._state = TaskStage.PENDING.value
        self._cancelled = False
        self._binding = binding
        self._future: Future | None = None
        self._work_start = self._structural_completion = self._acceptance_commit = None
        self._acceptance_commit_id = None
        self._execution_mode = self._physical_id = self._generation_id = self._work_key = None
        self._physical_outcome = None
        self._start_confirmed = False
        self._wait_ticket = None
        self._inputs_prepared = False
        self._findings = self._diagnostic_refs = ()
        self._outputs = self._output_records = self._output_uses = _EMPTY
        self._accepted_keys = frozenset()
        self._terminal_snapshot = None
        self._terminal_cancel_requested = False

    def __getattr__(self, name):
        if name in TaskRuntime.__dataclass_fields__:
            return getattr(self._runtime, name)
        raise AttributeError(name)

    @property
    def runtime(self):
        return self._runtime

    @property
    def spec(self):
        return self._spec

    @property
    def descriptor(self):
        return self._descriptor

    @property
    def state(self):
        return self._state

    @property
    def future(self) -> Future | None:
        return self._future

    @property
    def cancelled(self):
        return self._cancelled

    @property
    def binding(self):
        return self._binding

    @property
    def work_key(self):
        return self._work_key

    @property
    def physical_id(self):
        return self._work_start.physical_id if self._work_start is not None else self._physical_id

    @property
    def generation_id(self):
        return self._generation_id

    @property
    def physical_outcome(self):
        return self._physical_outcome

    @property
    def execution_mode(self):
        return self._execution_mode

    @property
    def physical_producer(self):
        return self._execution_mode == 'producer'

    @property
    def start_confirmed(self):
        return self._start_confirmed

    @property
    def reused(self):
        return self._execution_mode == 'reused'

    @property
    def wait_ticket(self):
        return self._wait_ticket

    @property
    def inputs_prepared(self):
        return self._inputs_prepared

    @property
    def acceptance_commit_id(self):
        return self._acceptance_commit_id

    @property
    def findings(self):
        return self._findings

    @property
    def diagnostic_refs(self):
        return self._diagnostic_refs

    @property
    def outputs(self):
        return self._outputs

    @property
    def output_uses(self):
        return self._output_uses

    @property
    def output_records(self):
        return self._output_records

    @property
    def accepted_keys(self):
        return self._accepted_keys

    def _snapshot(self, *, run_cancelled: bool):
        if self._terminal_snapshot is not None:
            return self._terminal_snapshot
        spec = self._descriptor
        terminal = is_terminal(self._state)
        cancel_requested = self._terminal_cancel_requested if terminal else self._cancelled or run_cancelled
        snapshot = TaskStateSnapshot(spec.task_id, spec.scope_id, spec.parent_task_id, spec.kind,
            spec.required, spec.origin, spec.command_id, spec.action_stage, self._state,
            self._state if terminal else None, cancel_requested,
            self._execution_mode, self._physical_id, self._physical_outcome, self._wait_ticket,
            self._diagnostic_refs)
        if terminal:
            self._terminal_snapshot = snapshot
        return snapshot
