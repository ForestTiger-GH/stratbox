"""Physical work counts and elapsed phases of an action execution."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Literal

from .progress import validate_progress_query as validate_work_accounting_query
from .state.snapshots import ProgressGroup


WorkPhase = Literal[
    'preparation', 'admission', 'waiting', 'input_preparation',
    'invocation', 'acceptance', 'commitment', 'finalization',
]


@dataclass(frozen=True, slots=True)
class WorkAccountingCounts:
    """Registered logical commands and their confirmed ways of obtaining work."""

    logical_commands_registered: int = 0
    producer_handoffs: int = 0
    invocations_started: int = 0
    invocations_finished: int = 0
    backend_raised: int = 0
    joined_consumers: int = 0
    joined_with_invocation: int = 0
    cache_hits: int = 0

    def __post_init__(self) -> None:
        if not (0 <= self.backend_raised <= self.invocations_finished
                <= self.invocations_started <= self.producer_handoffs
                and 0 <= self.joined_with_invocation <= self.joined_consumers
                and self.logical_commands_registered >= 0 and self.cache_hits >= 0):
            raise ValueError('Inconsistent work accounting counts')

    @property
    def backend_returned(self) -> int:
        return self.invocations_finished - self.backend_raised

    @property
    def invocations_active(self) -> int:
        return self.invocations_started - self.invocations_finished

    @property
    def invocations_avoided(self) -> int:
        return self.joined_with_invocation + self.cache_hits

    @property
    def avoided_fraction(self) -> float | None:
        denominator = self.invocations_started + self.invocations_avoided
        return self.invocations_avoided / denominator if denominator else None

    def as_dict(self) -> dict:
        return {
            **asdict(self),
            'backend_returned': self.backend_returned,
            'invocations_active': self.invocations_active,
            'invocations_avoided': self.invocations_avoided,
            'avoided_fraction': self.avoided_fraction,
        }


@dataclass(frozen=True, slots=True)
class WorkPhaseTotals:
    """Closed interval totals in nanoseconds and the number still active."""

    samples: int = 0
    sum_ns: int = 0
    max_ns: int | None = None
    active: int = 0

    def __post_init__(self) -> None:
        if (self.samples < 0 or self.active < 0
                or (self.samples == 0 and (self.sum_ns != 0 or self.max_ns is not None))
                or (self.samples > 0 and (self.max_ns is None or not 0 <= self.max_ns <= self.sum_ns))):
            raise ValueError('Inconsistent work interval totals')


_EMPTY_PHASE = WorkPhaseTotals()


@dataclass(frozen=True, slots=True)
class WorkPhases:
    """Observed intervals by boundary, with overlapping work counted separately."""

    preparation: WorkPhaseTotals = _EMPTY_PHASE
    admission: WorkPhaseTotals = _EMPTY_PHASE
    waiting: WorkPhaseTotals = _EMPTY_PHASE
    input_preparation: WorkPhaseTotals = _EMPTY_PHASE
    invocation: WorkPhaseTotals = _EMPTY_PHASE
    acceptance: WorkPhaseTotals = _EMPTY_PHASE
    commitment: WorkPhaseTotals = _EMPTY_PHASE
    finalization: WorkPhaseTotals = _EMPTY_PHASE


@dataclass(frozen=True, slots=True)
class WorkTimingDetail:
    """One of the fixed reasons or routes within a phase."""

    phase: WorkPhase
    kind: str
    totals: WorkPhaseTotals


@dataclass(frozen=True, slots=True)
class WorkAccountingRow:
    key: str | None
    counts: WorkAccountingCounts
    phases: WorkPhases
    details: tuple[WorkTimingDetail, ...] = ()

    def as_dict(self) -> dict:
        return {
            'key': self.key,
            'counts': self.counts.as_dict(),
            'phases': asdict(self.phases),
            'details': [asdict(detail) for detail in self.details],
        }


@dataclass(frozen=True, slots=True)
class WorkAccountingSnapshot:
    """A run total and one bounded page from the same accounting and run revisions."""

    run_id: str
    revision: int
    state_revision: int
    phase: str
    run_outcome: str | None
    cancel_requested: bool
    elapsed_ns: int
    total: WorkAccountingRow
    group_by: ProgressGroup | None
    rows: tuple[WorkAccountingRow, ...]
    offset: int
    group_count: int
    next_offset: int | None

    def as_dict(self) -> dict:
        """Return fresh JSON-ready data for the summary and its page."""
        return {
            'run_id': self.run_id,
            'revision': self.revision,
            'state_revision': self.state_revision,
            'phase': self.phase,
            'run_outcome': self.run_outcome,
            'cancel_requested': self.cancel_requested,
            'elapsed_ns': self.elapsed_ns,
            'total': self.total.as_dict(),
            'group_by': self.group_by,
            'rows': [row.as_dict() for row in self.rows],
            'offset': self.offset,
            'group_count': self.group_count,
            'next_offset': self.next_offset,
        }


@dataclass(frozen=True, slots=True)
class SessionWorkAccountingSnapshot:
    """Unique physical work accumulated during the life of one execution service."""

    state: Literal['open', 'closed']
    revision: int
    producer_handoffs: int
    invocations_started: int
    invocations_finished: int
    backend_raised: int
    invocation: WorkPhaseTotals

    def __post_init__(self) -> None:
        if (not 0 <= self.backend_raised <= self.invocations_finished
                <= self.invocations_started <= self.producer_handoffs
                or self.invocation.samples != self.invocations_finished
                or self.invocation.active != self.invocations_active):
            raise ValueError('Inconsistent session invocation counts')

    @property
    def backend_returned(self) -> int:
        return self.invocations_finished - self.backend_raised

    @property
    def invocations_active(self) -> int:
        return self.invocations_started - self.invocations_finished

    def as_dict(self) -> dict:
        return {
            **asdict(self),
            'backend_returned': self.backend_returned,
            'invocations_active': self.invocations_active,
        }
