"""Quantitative progress of logical commands in one execution revision."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Literal

from stratbox.core.execution.state.hierarchy import ScopeProgressInput
from stratbox.core.execution.state.obligations import ObligationProgress
from stratbox.core.execution.state.snapshots import (
    CommandWorkload,
    FinalizationStatus,
    ProgressGroup,
    ProgressInput,
)
from stratbox.shared.errors import StratboxValueError


@dataclass(frozen=True, slots=True)
class ProgressCounts:
    """Known workload and fractions when the total is exact and nonzero."""

    workload: CommandWorkload
    remaining_known_commands: int
    settled_fraction: float | None
    succeeded_fraction: float | None


@dataclass(frozen=True, slots=True)
class ProgressRow:
    """One group of logical commands in the selected dimension."""

    key: str | None
    counts: ProgressCounts


@dataclass(frozen=True, slots=True)
class ProgressSnapshot:
    """Detached run summary and one page of groups from the same revision."""

    run_id: str
    revision: int
    phase: str
    run_outcome: str | None
    cancel_requested: bool
    finalization_status: FinalizationStatus
    unit: Literal['logical_commands']
    total: ProgressCounts
    group_by: ProgressGroup | None
    rows: tuple[ProgressRow, ...]
    offset: int
    group_count: int
    next_offset: int | None

    def as_dict(self) -> dict:
        """Return fresh JSON-ready data for the summary and its page."""
        data = asdict(self)
        data['rows'] = list(data['rows'])
        return data


def validate_progress_query(
    group_by: ProgressGroup | None, key: str | None, offset: int, limit: int,
) -> None:
    if type(offset) is not int or offset < 0 or type(limit) is not int or not 1 <= limit <= 200:
        raise StratboxValueError('sdk.page_invalid')
    if group_by is not None and (
        not isinstance(group_by, str) or group_by not in ('stage', 'family', 'command', 'scope')
    ):
        raise ValueError('group_by must be stage, family, command, scope or None')
    if key is not None and (not isinstance(key, str) or group_by is None):
        raise ValueError('key must be a string in a selected grouping')
    if offset and (group_by is None or key is not None):
        raise StratboxValueError('sdk.page_invalid')


def _progress_counts(workload: CommandWorkload) -> ProgressCounts:
    remaining = workload.pending + workload.active + workload.known_unregistered_commands
    denominator = workload.total_commands
    return ProgressCounts(
        workload=workload,
        remaining_known_commands=remaining,
        settled_fraction=workload.settled / denominator if denominator else None,
        succeeded_fraction=workload.outcomes.succeeded / denominator if denominator else None,
    )


def project_progress(captured: ProgressInput) -> ProgressSnapshot:
    """Project one captured revision independently of the executor."""
    run = captured.run
    return ProgressSnapshot(
        run_id=run.run_id,
        revision=run.revision,
        phase=run.phase,
        run_outcome=run.run_outcome,
        cancel_requested=run.cancel_requested,
        finalization_status=run.finalization_status,
        unit='logical_commands',
        total=_progress_counts(run.workload),
        group_by=captured.group_by,
        rows=tuple(ProgressRow(row.key, _progress_counts(row.workload)) for row in captured.rows),
        offset=captured.offset,
        group_count=captured.group_count,
        next_offset=captured.next_offset,
    )


@dataclass(frozen=True, slots=True)
class ScopeProgressRow:
    scope_id: str
    parent_id: str | None
    kind: str
    action_id: str | None
    required: bool
    task_id: str | None
    task_state: str | None
    children_known: int
    open_horizon: bool
    phase: str
    confirmed_outcome: str | None
    counts: ProgressCounts

    @classmethod
    def from_capture(cls, row: ScopeProgressInput):
        return cls(row.scope_id, row.parent_id, row.kind, row.action_id, row.required,
                   row.task_id, row.task_state, row.children_known, row.open_horizon, row.phase,
                   row.confirmed_outcome, _progress_counts(row.workload))


@dataclass(frozen=True, slots=True)
class ScopeProgressSnapshot:
    run_id: str
    state_revision: int
    parent_id: str | None
    rows: tuple[ScopeProgressRow, ...]
    offset: int
    next_offset: int | None


@dataclass(frozen=True, slots=True)
class ObligationProgressSnapshot:
    run_id: str
    state_revision: int
    scope_id: str | None
    rows: tuple[ObligationProgress, ...]
    offset: int
    next_offset: int | None


def validate_progress_page(selector, offset, limit):
    if (selector is not None and not isinstance(selector, str)
            or type(offset) is not int or offset < 0 or type(limit) is not int or not 1 <= limit <= 200):
        raise StratboxValueError('sdk.page_invalid')
