"""Explicit source coordinate mappings and interpretation diagnostics."""
from dataclasses import dataclass
from stratbox.shared.data.observations import MetricRef, PeriodRef, SubjectRef


@dataclass(frozen=True, slots=True)
class RowBinding:
    __semantic_type_id__ = 'domain.cbr.common.semantics.row_binding'
    series_id: str
    sheet: str
    source_row: int
    metric: MetricRef
    subject: SubjectRef
    dimensions: tuple[tuple[str, str], ...] = ()
    perimeter: str | None = None


@dataclass(frozen=True, slots=True)
class ColumnPeriodBinding:
    __semantic_type_id__ = 'domain.cbr.common.semantics.column_period_binding'
    series_id: str
    sheet: str
    column: int
    period: PeriodRef


@dataclass(frozen=True, slots=True)
class TableDiagnostic:
    __semantic_type_id__ = 'domain.cbr.common.semantics.table_diagnostic'
    code: str
    sheet: str
    coordinate: str | None = None
    detail: str | None = None
