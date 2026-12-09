"""Incremental numeric accounting serialized by the coordinator condition."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Literal

from ..work_accounting import (
    SessionWorkAccountingSnapshot,
    WorkAccountingCounts,
    WorkAccountingRow,
    WorkAccountingSnapshot,
    WorkPhase,
    WorkPhases,
    WorkPhaseTotals,
    WorkTimingDetail,
)
from .snapshots import ProgressGroup
from .task import TaskDescriptor
from .transitions import require
from .workload import _WorkloadIndex, command_family


_TimingToken = int
_CapturedPhase = tuple[int, int, int | None, int]
_Count = Literal[
    'producer_handoffs', 'invocations_started', 'invocations_finished', 'backend_raised',
    'joined_consumers', 'joined_with_invocation', 'cache_hits',
]
_KINDS: dict[WorkPhase, tuple[str, ...]] = {
    'preparation': ('sdk_compile', 'plan', 'expansion'),
    'admission': ('plan', 'expansion', 'command'),
    'waiting': ('run_slot', 'dependencies', 'scope_obligations', 'input_worker', 'claims',
                'worker_handoff', 'shared_completion', 'acceptance_worker'),
    'input_preparation': ('logical', 'producer'),
    'invocation': ('backend',),
    'acceptance': ('runner_output', 'command', 'scope'),
    'commitment': ('confirmed', 'failed', 'unknown'),
    'finalization': ('run',),
}
_DETAIL_ORDER = {pair: index for index, pair in enumerate(
    (phase, kind) for phase, kinds in _KINDS.items() for kind in kinds
)}


def _check_kind(phase: WorkPhase, kind: str | None) -> None:
    require(phase in _KINDS and (kind is None or (phase, kind) in _DETAIL_ORDER),
            'Unknown work accounting interval kind')


@dataclass(slots=True)
class _PhaseTotals:
    samples: int = 0
    sum_ns: int = 0
    max_ns: int = 0
    active: int = 0

    def observe(self, duration_ns: int) -> None:
        self.samples += 1
        self.sum_ns += duration_ns
        self.max_ns = max(self.max_ns, duration_ns)

    def capture(self) -> _CapturedPhase:
        return self.samples, self.sum_ns, self.max_ns if self.samples else None, self.active


@dataclass(frozen=True, slots=True)
class _CapturedRow:
    key: str | None
    registered: int
    counts: tuple[tuple[_Count, int], ...]
    phases: tuple[tuple[WorkPhase, _CapturedPhase], ...]
    details: tuple[tuple[tuple[WorkPhase, str], _CapturedPhase], ...]

    def project(self) -> WorkAccountingRow:
        return WorkAccountingRow(
            key=self.key,
            counts=WorkAccountingCounts(logical_commands_registered=self.registered, **dict(self.counts)),
            phases=WorkPhases(**{phase: WorkPhaseTotals(*totals) for phase, totals in self.phases}),
            details=tuple(
                WorkTimingDetail(phase, kind, WorkPhaseTotals(*totals))
                for (phase, kind), totals in sorted(self.details, key=lambda item: _DETAIL_ORDER[item[0]])
            ),
        )


@dataclass(frozen=True, slots=True)
class _CapturedWorkAccounting:
    run_id: str
    revision: int
    state_revision: int
    phase: str
    run_outcome: str | None
    cancel_requested: bool
    elapsed_ns: int
    total: _CapturedRow
    group_by: ProgressGroup | None
    rows: tuple[_CapturedRow, ...]
    offset: int
    group_count: int
    next_offset: int | None

    def project(self) -> WorkAccountingSnapshot:
        return WorkAccountingSnapshot(
            self.run_id, self.revision, self.state_revision, self.phase, self.run_outcome, self.cancel_requested,
            self.elapsed_ns, self.total.project(), self.group_by, tuple(row.project() for row in self.rows),
            self.offset, self.group_count, self.next_offset,
        )


@dataclass(slots=True)
class _Accumulator:
    counts: dict[_Count, int] = field(default_factory=dict)
    phases: dict[WorkPhase, _PhaseTotals] = field(default_factory=dict)
    details: dict[tuple[WorkPhase, str], _PhaseTotals] = field(default_factory=dict)

    def phase(self, phase: WorkPhase) -> _PhaseTotals:
        totals = self.phases.get(phase)
        if totals is None:
            totals = self.phases[phase] = _PhaseTotals()
        return totals

    def detail(self, phase: WorkPhase, kind: str) -> _PhaseTotals:
        key = (phase, kind)
        totals = self.details.get(key)
        if totals is None:
            totals = self.details[key] = _PhaseTotals()
        return totals

    def capture(self, key: str | None, registered: int) -> _CapturedRow:
        return _CapturedRow(
            key, registered, tuple(self.counts.items()),
            tuple((phase, totals.capture()) for phase, totals in self.phases.items()),
            tuple((kind, totals.capture()) for kind, totals in self.details.items()
                  if totals.samples or totals.active),
        )


_EMPTY_ACCUMULATOR = _Accumulator()


@dataclass(slots=True)
class _Interval:
    phase: WorkPhase
    kind: str | None
    started_ns: int
    accumulators: tuple[_Accumulator, ...]


class _WorkAccountingIndex:
    """One aggregate and sparse group metrics, with tokens only for open intervals."""

    __slots__ = ('_started_ns', '_ended_ns', '_revision', '_total', '_groups', '_active')

    def __init__(self, started_ns: int):
        self._started_ns = started_ns
        self._ended_ns: int | None = None
        self._revision = 0
        self._total = _Accumulator()
        self._groups: dict[ProgressGroup, dict[str | None, _Accumulator]] = {
            group: {} for group in ('stage', 'family', 'command', 'scope')
        }
        self._active: dict[_TimingToken, _Interval] = {}

    @property
    def finished(self) -> bool:
        return self._ended_ns is not None

    def _group(self, group: ProgressGroup, key: str | None) -> _Accumulator:
        lookup = self._groups[group]
        accumulator = lookup.get(key)
        if accumulator is None:
            accumulator = lookup[key] = _Accumulator()
        return accumulator

    def _classified(self, descriptor: TaskDescriptor | None, scope_id: str | None,
                    action_stage: str | None) -> tuple[_Accumulator, ...]:
        if descriptor is not None:
            action_stage = descriptor.action_stage
            command_id = descriptor.command_id
            scopes = descriptor.workload_scope_ids
        else:
            command_id = None
            scopes = (scope_id,) if scope_id is not None else ()
        classified = [self._total]
        if command_id is not None:
            classified.extend((self._group('family', command_family(command_id)), self._group('command', command_id)))
        if command_id is not None or action_stage is not None:
            classified.append(self._group('stage', action_stage))
        classified.extend(self._group('scope', scope) for scope in scopes)
        return tuple(classified)

    def record_count(self, counter: _Count, *, descriptor: TaskDescriptor | None = None) -> None:
        require(not self.finished, 'Work accounting has finished')
        for accumulator in self._classified(descriptor, None, None):
            counts = accumulator.counts
            counts[counter] = counts.get(counter, 0) + 1
        self._revision += 1

    def record_timing(self, phase: WorkPhase, kind: str | None, elapsed_ns: int, *,
                      descriptor: TaskDescriptor | None = None, scope_id: str | None = None,
                      action_stage: str | None = None) -> None:
        require(not self.finished and elapsed_ns >= 0, 'Invalid closed work interval')
        _check_kind(phase, kind)
        for accumulator in self._classified(descriptor, scope_id, action_stage):
            accumulator.phase(phase).observe(elapsed_ns)
            if kind is not None:
                accumulator.detail(phase, kind).observe(elapsed_ns)
        self._revision += 1

    def begin(self, phase: WorkPhase, kind: str | None, started_ns: int, *,
              descriptor: TaskDescriptor | None = None, scope_id: str | None = None,
              action_stage: str | None = None) -> _TimingToken:
        require(not self.finished, 'Work accounting has finished')
        _check_kind(phase, kind)
        accumulators = self._classified(descriptor, scope_id, action_stage)
        for accumulator in accumulators:
            accumulator.phase(phase).active += 1
            if kind is not None:
                accumulator.detail(phase, kind).active += 1
        self._revision += 1
        self._active[self._revision] = _Interval(phase, kind, started_ns, accumulators)
        return self._revision

    def close(self, token: _TimingToken | None, ended_ns: int, *, kind: str | None = None,
              started_ns: int | None = None) -> bool:
        interval = self._active.get(token)
        if interval is None:
            return False
        duration_ns = ended_ns - (interval.started_ns if started_ns is None else started_ns)
        require(duration_ns >= 0, 'Work interval ended before it started')
        phase = interval.phase
        outcome = interval.kind if kind is None else kind
        _check_kind(phase, outcome)
        for accumulator in interval.accumulators:
            totals = accumulator.phase(phase)
            totals.active -= 1
            totals.observe(duration_ns)
            if interval.kind is not None:
                accumulator.detail(phase, interval.kind).active -= 1
            if outcome is not None:
                accumulator.detail(phase, outcome).observe(duration_ns)
        del self._active[token]
        self._revision += 1
        return True

    def freeze(self, ended_ns: int) -> None:
        require(not self._active and ended_ns >= self._started_ns, 'Work accounting has an unresolved interval')
        if not self.finished:
            self._ended_ns = ended_ns

    def capture(self, workload: _WorkloadIndex, *, run_id: str, state_revision: int, phase: str,
                run_outcome: str | None, cancel_requested: bool, now_ns: int | None,
                group_by: ProgressGroup | None, key: str | None, offset: int, limit: int,
                ) -> _CapturedWorkAccounting:
        rows, group_count, next_offset = (), 0, None
        if group_by is not None:
            selected, group_count, next_offset = workload.accounting_group_counts(group_by, key, offset, limit)
            groups = self._groups[group_by]
            rows = tuple(groups.get(group_key, _EMPTY_ACCUMULATOR).capture(group_key, registered)
                         for group_key, registered in selected)
        end = self._ended_ns if self.finished else now_ns
        require(end is not None and end >= self._started_ns, 'Work accounting has no valid clock sample')
        return _CapturedWorkAccounting(
            run_id, self._revision, state_revision, phase, run_outcome, cancel_requested, end - self._started_ns,
            self._total.capture(None, workload.accounting_command_count()), group_by, rows, offset, group_count,
            next_offset,
        )


class _SessionWorkAccounting:
    """Unique physical counts without retaining completed generations."""

    __slots__ = ('_revision', '_producer_handoffs', '_backend_raised', '_invocation')

    def __init__(self):
        self._revision = self._producer_handoffs = self._backend_raised = 0
        self._invocation = _PhaseTotals()

    def record_handoff(self) -> None:
        self._producer_handoffs += 1
        self._revision += 1

    def begin_invocation(self) -> None:
        self._invocation.active += 1
        self._revision += 1

    def finish_invocation(self, duration_ns: int, *, raised: bool) -> None:
        require(self._invocation.active > 0 and duration_ns >= 0, 'Session invocation is not open')
        self._invocation.active -= 1
        self._invocation.observe(duration_ns)
        self._backend_raised += raised
        self._revision += 1

    def snapshot(self, *, state: Literal['open', 'closed'] = 'open') -> SessionWorkAccountingSnapshot:
        invocation = WorkPhaseTotals(*self._invocation.capture())
        return SessionWorkAccountingSnapshot(
            state, self._revision, self._producer_handoffs, invocation.samples + invocation.active,
            invocation.samples, self._backend_raised, invocation,
        )
