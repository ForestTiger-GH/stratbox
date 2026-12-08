"""Incremental counts of registered commands and established graph work."""

from __future__ import annotations

from dataclasses import dataclass, field, replace
from typing import Literal

from .snapshots import CommandOutcomes, CommandWorkload, ExpansionWorkload
from .transitions import Outcome, TaskStage, require


ExpansionKind = Literal['map', 'dispatch', 'repeat']
EXPANSION_KINDS = frozenset({'map', 'dispatch', 'repeat'})
TemplateShape = tuple[int, bool]

_OUTCOME_BUCKETS = tuple(outcome.value for outcome in Outcome)
_COMMAND_BUCKET = {
    **{stage.value: 'active' for stage in TaskStage if stage is not TaskStage.EXPANDING},
    **{outcome: outcome for outcome in _OUTCOME_BUCKETS},
    TaskStage.PENDING.value: 'pending',
}


@dataclass(frozen=True, slots=True)
class ExpansionStep:
    """The member ordinal, branch key, or pass number being registered."""

    kind: ExpansionKind
    key: int | str


@dataclass(frozen=True, slots=True)
class _Structure:
    kind: ExpansionKind
    # Map stores its size, dispatch its chosen key, and repeat its latest pass.
    declared: int | str | None = None
    remaining_units: int = 0
    shape: TemplateShape = (0, False)
    horizon_open: bool = True

    @property
    def open(self) -> bool:
        return self.horizon_open or self.remaining_units > 0

    @property
    def unresolved(self) -> bool:
        return self.horizon_open or (self.remaining_units > 0 and self.shape[1])

    @property
    def remaining_commands(self) -> int:
        return self.remaining_units * self.shape[0]


@dataclass(slots=True)
class _Registration:
    commands: int = 0
    structures: dict[str, _Structure] = field(default_factory=dict)

    @property
    def shape(self) -> TemplateShape:
        return self.commands, bool(self.structures)


@dataclass(slots=True)
class _WorkloadIndex:
    """A per-run index written only through RunState's lifecycle transitions."""

    _command_counts: dict[str, int] = field(default_factory=lambda: dict.fromkeys(
        ('pending', 'active', *_OUTCOME_BUCKETS), 0))
    _structures: dict[str, _Structure] = field(default_factory=dict)
    _registered_commands: int = 0
    _known_unregistered_commands: int = 0
    _closed_unregistered_commands: int = 0
    _open_structures: int = 0
    _unresolved_structures: int = 0
    _closed_unresolved_structures: int = 0
    _known_map_members: int = 0
    _registered_map_members: int = 0
    _closed_unregistered_map_members: int = 0
    _registered_dispatch_branches: int = 0
    _registered_repeat_passes: int = 0

    @staticmethod
    def prepare_registration(tasks) -> _Registration:
        registration = _Registration()
        for task in tasks:
            kind = task.descriptor.kind
            if kind == 'command':
                registration.commands += 1
            elif kind in EXPANSION_KINDS:
                registration.structures[task.descriptor.task_id] = _Structure(kind)
        return registration

    def apply_registration(self, registration: _Registration) -> None:
        self._registered_commands += registration.commands
        self._command_counts['pending'] += registration.commands
        self._structures.update(registration.structures)
        self._open_structures += len(registration.structures)
        self._unresolved_structures += len(registration.structures)

    def change_command_stage(self, previous: str, current: str) -> None:
        before, after = _COMMAND_BUCKET[previous], _COMMAND_BUCKET[current]
        if before != after:
            self._command_counts[before] -= 1
            self._command_counts[after] += 1

    @staticmethod
    def _validate_shape(shape) -> None:
        require(type(shape) is tuple and len(shape) == 2 and type(shape[0]) is int
                and shape[0] >= 0 and type(shape[1]) is bool, 'Invalid expansion workload shape')

    def _replace_structure(self, task_id: str, previous: _Structure, current: _Structure | None) -> None:
        self._known_unregistered_commands -= previous.remaining_commands
        self._open_structures -= previous.open
        self._unresolved_structures -= previous.unresolved
        if current is None:
            del self._structures[task_id]
        else:
            self._structures[task_id] = current
            self._known_unregistered_commands += current.remaining_commands
            self._open_structures += current.open
            self._unresolved_structures += current.unresolved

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
        require(registration.shape == previous.shape, 'Expansion children differ from the declared workload shape')
        return replace(previous, remaining_units=previous.remaining_units - 1)

    def apply_step(self, task_id: str, updated: _Structure) -> None:
        self._replace_structure(task_id, self._structures[task_id], updated)
        if updated.kind == 'map':
            self._registered_map_members += 1
        elif updated.kind == 'dispatch':
            self._registered_dispatch_branches += 1
        else:
            self._registered_repeat_passes += 1

    def close_structure(self, task_id: str, *, condition_skipped: bool) -> None:
        previous = self._structures[task_id]
        self._closed_unregistered_commands += previous.remaining_commands
        self._closed_unresolved_structures += previous.unresolved and not (
            condition_skipped and previous.declared is None)
        if previous.kind == 'map':
            self._closed_unregistered_map_members += previous.remaining_units
        self._replace_structure(task_id, previous, None)

    def command_snapshot(self) -> CommandWorkload:
        outcomes = {name: self._command_counts[name] for name in _OUTCOME_BUCKETS}
        known_commands = (self._registered_commands + self._known_unregistered_commands
                          + self._closed_unregistered_commands)
        total_status: Literal['open', 'incomplete', 'exact']
        if self._unresolved_structures:
            total_status = 'open'
        elif self._closed_unresolved_structures:
            total_status = 'incomplete'
        else:
            total_status = 'exact'
        return CommandWorkload(
            registered_commands=self._registered_commands,
            pending=self._command_counts['pending'],
            active=self._command_counts['active'],
            settled=sum(outcomes.values()),
            outcomes=CommandOutcomes(**outcomes),
            known_unregistered_commands=self._known_unregistered_commands,
            closed_unregistered_commands=self._closed_unregistered_commands,
            known_commands=known_commands,
            total_status=total_status,
            total_commands=known_commands if total_status == 'exact' else None,
        )

    def expansion_snapshot(self) -> ExpansionWorkload:
        return ExpansionWorkload(
            open_structures=self._open_structures,
            unresolved_structures=self._unresolved_structures,
            closed_unresolved_structures=self._closed_unresolved_structures,
            known_map_members=self._known_map_members,
            registered_map_members=self._registered_map_members,
            closed_unregistered_map_members=self._closed_unregistered_map_members,
            registered_repeat_passes=self._registered_repeat_passes,
            registered_dispatch_branches=self._registered_dispatch_branches,
        )
