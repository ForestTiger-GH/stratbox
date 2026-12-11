"""Incremental counts of registered commands and established graph work."""

from __future__ import annotations

from collections import Counter
from collections.abc import Iterable, Mapping
from dataclasses import dataclass, field, replace
from types import MappingProxyType
from typing import Literal

from .snapshots import CommandOutcomes, CommandWorkload, ExpansionWorkload, ProgressGroup, WorkloadGroupSnapshot
from .task import TaskDescriptor, TaskState
from .transitions import Outcome, TaskStage, require


ExpansionKind = Literal['map', 'dispatch', 'repeat']
EXPANSION_KINDS = frozenset({'map', 'dispatch', 'repeat'})
_Classification = tuple[str | None, str]
_ScopeKey = str | tuple[str, str]


def _hierarchy_scope_key(task_id: str) -> _ScopeKey:
    return 'expansion', task_id


def _counter_scopes(descriptor: TaskDescriptor) -> tuple[_ScopeKey, ...]:
    return (*descriptor.workload_scope_ids, *map(_hierarchy_scope_key, descriptor.expansion_ancestors))


_TotalStatus = Literal['open', 'incomplete', 'exact']

_OUTCOME_BUCKETS = tuple(outcome.value for outcome in Outcome)
_COMMAND_BUCKET = {
    **{stage.value: 'active' for stage in TaskStage if stage is not TaskStage.EXPANDING},
    **{outcome: outcome for outcome in _OUTCOME_BUCKETS},
    TaskStage.PENDING.value: 'pending',
}


@dataclass(frozen=True, slots=True)
class TemplateShape:
    command_counts: Mapping[_Classification, int]
    has_dynamic_children: bool
    commands: int = field(init=False, compare=False)

    def __post_init__(self):
        require(isinstance(self.command_counts, Mapping) and type(self.has_dynamic_children) is bool,
                'Invalid expansion workload shape')
        counts = dict(self.command_counts)
        for key, count in counts.items():
            require(type(key) is tuple and len(key) == 2 and isinstance(key[1], str)
                    and (key[0] is None or isinstance(key[0], str))
                    and type(count) is int and count > 0, 'Invalid expansion workload shape')
        object.__setattr__(self, 'command_counts', MappingProxyType(counts))
        object.__setattr__(self, 'commands', sum(counts.values()))


_EMPTY_SHAPE = TemplateShape({}, False)


@dataclass(frozen=True, slots=True)
class ExpansionStep:
    """The member ordinal, branch key, or pass number being registered."""

    kind: ExpansionKind
    key: int | str


@dataclass(frozen=True, slots=True)
class _Structure:
    kind: ExpansionKind
    scope_ids: tuple[_ScopeKey, ...]
    # Map stores its size, dispatch its chosen key, and repeat its latest pass.
    declared: int | str | None = None
    remaining_units: int = 0
    shape: TemplateShape = _EMPTY_SHAPE
    horizon_open: bool = True

    @property
    def open(self) -> bool:
        return self.horizon_open or self.remaining_units > 0

    @property
    def unresolved(self) -> bool:
        return self.horizon_open or (self.remaining_units > 0 and self.shape.has_dynamic_children)


@dataclass(slots=True)
class _Registration:
    command_counts: Counter[_Classification] = field(default_factory=Counter)
    scope_commands: Counter[_ScopeKey] = field(default_factory=Counter)
    scope_structures: Counter[_ScopeKey] = field(default_factory=Counter)
    scope_ids: dict[str, None] = field(default_factory=dict)
    structures: dict[str, _Structure] = field(default_factory=dict)


@dataclass(slots=True)
class _Counter:
    pending: int = 0
    active: int = 0
    succeeded: int = 0
    partial: int = 0
    failed: int = 0
    skipped: int = 0
    blocked: int = 0
    cancelled: int = 0
    unknown: int = 0
    known_unregistered: int = 0
    closed_unregistered: int = 0
    unresolved: int = 0
    closed_unresolved: int = 0
    open_structures: int = 0
    listed: bool = False

    @property
    def total_status(self) -> _TotalStatus:
        if self.unresolved:
            return 'open'
        if self.closed_unresolved:
            return 'incomplete'
        return 'exact'

    def change_bucket(self, before: str, after: str) -> None:
        setattr(self, before, getattr(self, before) - 1)
        setattr(self, after, getattr(self, after) + 1)

    def registered_commands(self) -> int:
        return self.pending + self.active + sum(getattr(self, name) for name in _OUTCOME_BUCKETS)

    def snapshot(self, status: _TotalStatus | None = None) -> CommandWorkload:
        outcomes = {name: getattr(self, name) for name in _OUTCOME_BUCKETS}
        settled = sum(outcomes.values())
        registered = self.pending + self.active + settled
        known = registered + self.known_unregistered + self.closed_unregistered
        total_status = self.total_status if status is None else status
        return CommandWorkload(
            registered_commands=registered,
            pending=self.pending,
            active=self.active,
            settled=settled,
            outcomes=CommandOutcomes(**outcomes),
            known_unregistered_commands=self.known_unregistered,
            closed_unregistered_commands=self.closed_unregistered,
            known_commands=known,
            total_status=total_status,
            total_commands=known if total_status == 'exact' else None,
        )


_EMPTY_COUNTER = _Counter()


@dataclass(slots=True)
class _GroupIndex:
    values: dict[_ScopeKey | None, _Counter] = field(default_factory=dict)
    keys: list[str | None] = field(default_factory=list)

    def add(self, key: _ScopeKey | None, *, listed: bool = True) -> _Counter:
        counts = self.values.get(key)
        if counts is None:
            counts = self.values[key] = _Counter()
        if listed and not counts.listed:
            self.keys.append(key)
            counts.listed = True
        return counts


def command_family(command_id: str) -> str | None:
    parts = command_id.split('.')
    if len(parts) >= 3 and parts[0] == 'command' and all(parts):
        return '.'.join(parts[1:-1])
    return None


@dataclass(slots=True)
class _WorkloadIndex:
    """A per-run index written only through RunState's lifecycle transitions."""

    _total: _Counter = field(default_factory=_Counter)
    _groups: dict[ProgressGroup, _GroupIndex] = field(default_factory=lambda: {
        group: _GroupIndex() for group in ('stage', 'family', 'command', 'scope')
    })
    _accounting_stages: set[str | None] = field(default_factory=set)
    _accounting_stage_keys: list[str | None] = field(default_factory=list)
    _structures: dict[str, _Structure] = field(default_factory=dict)
    _open_structures: int = 0
    _known_map_members: int = 0
    _registered_map_members: int = 0
    _closed_unregistered_map_members: int = 0
    _registered_dispatch_branches: int = 0
    _registered_repeat_passes: int = 0

    @staticmethod
    def prepare_registration(tasks: Iterable[TaskState], prepared_scope_ids: Iterable[str]) -> _Registration:
        registration = _Registration()
        for task in tasks:
            descriptor = task.descriptor
            registration.scope_ids[descriptor.scope_id] = None
            if descriptor.kind == 'command':
                stage, command_id = descriptor.action_stage, descriptor.command_id
                require(isinstance(command_id, str) and (stage is None or isinstance(stage, str)),
                        'Invalid command workload classification')
                registration.command_counts[stage, command_id] += 1
                registration.scope_commands.update(_counter_scopes(descriptor))
            elif descriptor.kind in EXPANSION_KINDS:
                scope_ids = (*_counter_scopes(descriptor), _hierarchy_scope_key(descriptor.task_id))
                registration.structures[descriptor.task_id] = _Structure(descriptor.kind, scope_ids)
                registration.scope_structures.update(scope_ids)
        registration.scope_ids.update(dict.fromkeys(prepared_scope_ids))
        return registration

    def _classified_counters(self, stage: str | None, command_id: str) -> tuple[_Counter, _Counter, _Counter]:
        self._list_accounting_stage(stage)
        return (self._groups['stage'].add(stage), self._groups['family'].add(command_family(command_id)),
                self._groups['command'].add(command_id))

    def _list_accounting_stage(self, stage: str | None) -> None:
        if stage not in self._accounting_stages:
            self._accounting_stages.add(stage)
            self._accounting_stage_keys.append(stage)

    def register_work_accounting_stage(self, stage: str | None) -> None:
        """List a scope's stage in accounting without creating a progress row."""
        if stage is not None:
            self._list_accounting_stage(stage)

    def apply_registration(self, registration: _Registration, *, expanding: bool = False) -> None:
        scopes = self._groups['scope']
        for key in registration.scope_ids:
            scopes.add(key)
        for key, count in registration.scope_commands.items():
            scopes.add(key, listed=False).pending += count
        for key, count in registration.scope_structures.items():
            counters = scopes.add(key, listed=False)
            counters.unresolved += count
            counters.open_structures += count

        for (stage, command_id), count in registration.command_counts.items():
            self._total.pending += count
            for counts in self._classified_counters(stage, command_id):
                counts.pending += count
                if expanding:
                    counts.known_unregistered -= count
        self._structures.update(registration.structures)
        self._open_structures += len(registration.structures)
        self._total.unresolved += len(registration.structures)

    def change_command_stage(self, descriptor: TaskDescriptor, previous: str, current: str) -> None:
        before, after = _COMMAND_BUCKET[previous], _COMMAND_BUCKET[current]
        if before == after:
            return
        self._total.change_bucket(before, after)
        for counts in self._classified_counters(descriptor.action_stage, descriptor.command_id):
            counts.change_bucket(before, after)
        scopes = self._groups['scope'].values
        for key in _counter_scopes(descriptor):
            scopes[key].change_bucket(before, after)

    @staticmethod
    def _validate_shape(shape) -> None:
        require(type(shape) is TemplateShape, 'Invalid expansion workload shape')

    def _replace_structure(self, task_id: str, previous: _Structure, current: _Structure | None, *,
                           transferring: bool = False, closed_unresolved: bool = False) -> None:
        if current is None:
            del self._structures[task_id]
        else:
            self._structures[task_id] = current
        shape = (current or previous).shape
        units_delta = (current.remaining_units if current else 0) - previous.remaining_units
        commands_delta = units_delta * shape.commands
        unresolved_delta = bool(current and current.unresolved) - previous.unresolved
        open_delta = bool(current and current.open) - previous.open
        self._open_structures += open_delta

        scopes = self._groups['scope'].values
        for counts in (self._total, *(scopes[key] for key in previous.scope_ids)):
            counts.known_unregistered += commands_delta
            counts.unresolved += unresolved_delta
            counts.open_structures += open_delta
            counts.closed_unresolved += closed_unresolved
            if current is None:
                counts.closed_unregistered -= commands_delta

        # A registered slice already carries the same classification histogram.
        if commands_delta and not transferring:
            for (stage, command_id), count in shape.command_counts.items():
                delta = units_delta * count
                for counts in self._classified_counters(stage, command_id):
                    counts.known_unregistered += delta
                    if current is None:
                        counts.closed_unregistered -= delta

    def _declare_fixed(self, task_id: str, key: int | str, units: int, shape: TemplateShape) -> bool:
        self._validate_shape(shape)
        previous = self._structures[task_id]
        if previous.declared is not None:
            require(previous.declared == key and previous.shape == shape, 'Expansion workload changed after declaration')
            return False
        declared = replace(previous, declared=key, remaining_units=units, shape=shape, horizon_open=False)
        self._replace_structure(task_id, previous, declared)
        return True

    def declare_map(self, task_id: str, count: int, shape: TemplateShape) -> bool:
        if self._declare_fixed(task_id, count, count, shape):
            self._known_map_members += count
            return True
        return False

    def declare_dispatch(self, task_id: str, key: str, shape: TemplateShape) -> bool:
        return self._declare_fixed(task_id, key, 1, shape)

    def declare_pass(self, task_id: str, pass_number: int, shape: TemplateShape | None, *, last: bool) -> bool:
        previous = self._structures[task_id]
        if previous.declared is None:
            self._validate_shape(shape)
        elif shape is not None:
            self._validate_shape(shape)
            require(shape == previous.shape, 'Repeat workload shape changed after declaration')
        else:
            shape = previous.shape
        if previous.declared == pass_number:
            return False
        require(previous.horizon_open and previous.remaining_units == 0
                and pass_number == (previous.declared or 0) + 1, 'Repeat pass is out of sequence')
        declared = replace(previous, declared=pass_number, remaining_units=1, shape=shape, horizon_open=not last)
        self._replace_structure(task_id, previous, declared)
        return True

    def exhaust_repeat(self, task_id: str) -> bool:
        previous = self._structures[task_id]
        require(previous.declared is not None and previous.remaining_units == 0,
                'Repeat exhaustion requires a registered pass')
        if not previous.horizon_open:
            return False
        self._replace_structure(task_id, previous, replace(previous, horizon_open=False))
        return True

    def prepare_step(self, task_id: str, step: ExpansionStep, registration: _Registration) -> _Structure:
        previous = self._structures[task_id]
        require(previous.kind == step.kind and previous.remaining_units > 0,
                'Expansion step has no matching workload declaration')
        expected = previous.declared - previous.remaining_units if step.kind == 'map' else previous.declared
        require(step.key == expected, 'Expansion step is out of sequence')
        require(registration.command_counts == previous.shape.command_counts
                and bool(registration.structures) == previous.shape.has_dynamic_children,
                'Expansion children differ from the declared workload shape')
        return replace(previous, remaining_units=previous.remaining_units - 1)

    def apply_step(self, task_id: str, updated: _Structure, registration: _Registration) -> None:
        self._replace_structure(task_id, self._structures[task_id], updated, transferring=True)
        if updated.kind == 'map':
            self._registered_map_members += 1
        elif updated.kind == 'dispatch':
            self._registered_dispatch_branches += 1
        else:
            self._registered_repeat_passes += 1
        self.apply_registration(registration, expanding=True)

    def close_structure(self, task_id: str, *, condition_skipped: bool) -> None:
        previous = self._structures[task_id]
        closed_unresolved = previous.unresolved and not (condition_skipped and previous.declared is None)
        if previous.kind == 'map':
            self._closed_unregistered_map_members += previous.remaining_units
        self._replace_structure(task_id, previous, None, closed_unresolved=closed_unresolved)

    def command_snapshot(self) -> CommandWorkload:
        return self._total.snapshot()

    def group_snapshot(self, group_by: ProgressGroup, key: str | None, offset: int, limit: int,
                       total_status: _TotalStatus) -> tuple[tuple[WorkloadGroupSnapshot, ...], int, int | None]:
        rows, count, next_offset = self._group_page(group_by, key, offset, limit)
        status = None if group_by == 'scope' else total_status
        return tuple(WorkloadGroupSnapshot(group_key, counts.snapshot(status))
                     for group_key, counts in rows), count, next_offset

    def scope_summary(self, scope_id: str, *, expansion=False) -> tuple[CommandWorkload, bool]:
        key = _hierarchy_scope_key(scope_id) if expansion else scope_id
        counts = self._groups['scope'].values.get(key, _EMPTY_COUNTER)
        return counts.snapshot(), bool(counts.open_structures)

    def accounting_command_count(self) -> int:
        return self._total.registered_commands()

    def accounting_group_counts(self, group_by: ProgressGroup, key: str | None, offset: int, limit: int,
                                ) -> tuple[tuple[tuple[str | None, int], ...], int, int | None]:
        rows, count, next_offset = self._group_page(group_by, key, offset, limit, work_accounting=True)
        return tuple((group_key, counts.registered_commands()) for group_key, counts in rows), count, next_offset

    def _group_page(self, group_by: ProgressGroup, key: str | None, offset: int, limit: int, *,
                    work_accounting: bool = False) -> tuple[tuple[tuple[str | None, _Counter], ...], int, int | None]:
        groups = self._groups[group_by]
        accounting_stages = work_accounting and group_by == 'stage'
        if key is not None:
            if accounting_stages and key in self._accounting_stages:
                counts = groups.values.get(key, _EMPTY_COUNTER)
            else:
                counts = groups.values[key]
            return ((key, counts),), 1, None
        order = self._accounting_stage_keys if accounting_stages else groups.keys
        keys = order[offset:offset + limit]
        count = len(order)
        rows = tuple((group_key, groups.values.get(group_key, _EMPTY_COUNTER)) for group_key in keys)
        end = offset + len(keys)
        return rows, count, end if end < count else None

    def expansion_snapshot(self) -> ExpansionWorkload:
        return ExpansionWorkload(
            open_structures=self._open_structures,
            unresolved_structures=self._total.unresolved,
            closed_unresolved_structures=self._total.closed_unresolved,
            known_map_members=self._known_map_members,
            registered_map_members=self._registered_map_members,
            closed_unregistered_map_members=self._closed_unregistered_map_members,
            registered_repeat_passes=self._registered_repeat_passes,
            registered_dispatch_branches=self._registered_dispatch_branches,
        )
