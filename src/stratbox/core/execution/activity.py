"""Bounded observations of in-progress physical command invocations."""
from __future__ import annotations

from dataclasses import asdict, dataclass
from statistics import median
from typing import Callable

from stratbox.shared.errors import StratboxValueError


_UNITS = {
    'download': 'decoded_bytes',
    'archive_extract': 'members',
    'archive_pack': 'members',
    'dbf_scan': 'records',
    'workbook_inspect': 'sheets',
    'workbook_read': 'sheets',
    'constraints': 'constraints',
    'quantity_graph': 'quantities',
    'publication_graph': 'partitions',
    'strict_variables': 'quantities',
    'strict_publications': 'publication_rows',
    'strict_region_metrics': 'metric_rows',
    'strict_dominance': 'relations',
    'strict_matrix': 'matrices',
    'strict_targets': 'targets',
    'solver_feasibility': 'calls',
    'propagation': 'passes',
    'optimization': 'targets',
    'render_rows': 'rows',
    'render_sheets': 'sheets',
    'render_finalize': 'files',
}
_NANOSECOND = 1_000_000_000
_REPORT_INTERVAL = _NANOSECOND // 4
_MAX_COUNTER = (1 << 63) - 1


@dataclass(frozen=True, slots=True)
class EtaEstimate:
    """Remaining time of the reported physical stage."""

    remaining_ns: int
    samples: int


@dataclass(frozen=True, slots=True)
class ActivityRow:
    activity_id: str
    command_id: str
    phase: str
    unit: str
    completed: int
    total: int | None
    attempt: int
    state: str
    elapsed_ns: int
    consumers: int
    estimate: EtaEstimate | None
    producer_run_id: str | None = None


@dataclass(frozen=True, slots=True)
class ActivitySnapshot:
    run_id: str
    activity_revision: int
    state_revision: int
    phase: str
    done: bool
    rows: tuple[ActivityRow, ...]
    offset: int
    next_offset: int | None

    def as_dict(self) -> dict:
        data = asdict(self)
        data['rows'] = list(data['rows'])
        return data


@dataclass(frozen=True, slots=True)
class ProgressReporter:
    """An optional command port scoped to one physical producer."""

    _publish: Callable | None = None

    def report(self, *, phase: str, unit: str, completed: int, total: int | None = None,
               attempt: int = 1) -> bool:
        """Offer a counter update. Invalid or unavailable reports are ignored."""
        if (self._publish is None or type(phase) is not str or type(unit) is not str
                or _UNITS.get(phase) != unit or not _counter(completed) or not _counter(attempt)
                or attempt == 0 or (total is not None and (not _counter(total) or completed > total))):
            return False
        return self._publish(phase, unit, completed, total, attempt)


def _counter(value):
    return type(value) is int and 0 <= value <= _MAX_COUNTER


def validate_activity_query(offset, limit):
    if type(offset) is not int or offset < 0 or type(limit) is not int or not 1 <= limit <= 200:
        raise StratboxValueError('sdk.page_invalid')


@dataclass(frozen=True, slots=True)
class _Activity:
    phase: str
    unit: str
    attempt: int
    completed: int
    total: int | None
    started_ns: int
    reported_ns: int
    samples: tuple[tuple[int, int], ...]

    def row(self, generation_id, command_id, consumers, now, producer_run_id=None):
        estimate = None
        if (self.total is not None and self.completed < self.total and len(self.samples) >= 4
                and self.samples[-1][0] - self.samples[0][0] >= 2 * _NANOSECOND
                and now - self.samples[-1][0] <= 5 * _NANOSECOND):
            rates = [(right_value - left_value) / (right - left)
                for (left, left_value), (right, right_value) in zip(self.samples, self.samples[1:])]
            remaining = round((self.total - self.completed) / median(rates))
            if remaining <= _MAX_COUNTER:
                estimate = EtaEstimate(remaining, len(rates))
        return ActivityRow(generation_id, command_id, self.phase, self.unit,
            self.completed, self.total, self.attempt, 'running', max(0, now - self.started_ns),
            consumers, estimate, producer_run_id)


class _ActivityCounter:
    """Track one stage and coalesce repeated reports within it."""

    __slots__ = ('published', 'completed', 'phases')

    def __init__(self):
        self.published = None
        self.completed = 0
        self.phases = set()

    def report(self, phase, unit, completed, total, attempt, now):
        current = self.published
        if current is not None and attempt < current.attempt:
            return False
        if current is None or (current.phase, current.attempt) != (phase, attempt):
            if current is None or attempt != current.attempt:
                self.phases.clear()
            if phase in self.phases:
                return False
            self.phases.add(phase)
            self.published = _Activity(phase, unit, attempt, completed, total, now, now, ((now, completed),))
            self.completed = completed
            return True
        if completed < self.completed or (current.total is not None and total != current.total):
            return False
        self.completed = completed
        if (completed, total) == (current.completed, current.total):
            return False
        if total == current.total and completed != total and now - current.reported_ns < _REPORT_INTERVAL:
            return False
        samples = current.samples
        if completed > current.completed and now > samples[-1][0]:
            samples = (*samples[-7:], (now, completed))
        self.published = _Activity(phase, unit, attempt, completed, total, current.started_ns, now, samples)
        return True
