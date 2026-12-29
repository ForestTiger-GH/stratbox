"""rosstat / common / documents."""
from __future__ import annotations
from stratbox.shared.errors import StratboxValueError
from dataclasses import dataclass
from datetime import date
from decimal import Decimal
from stratbox.shared.identity import ByteIdentity


@dataclass(frozen=True)
class TextRegion:
    __semantic_type_id__ = 'domain.rosstat.methods.documents.text_region'
    block_ordinal: int
    table_id: str
    first_line: int
    last_line: int
    columns: int
    separator: str | None = None
    column_starts: tuple[int, ...] = ()

    def __post_init__(self):
        if self.block_ordinal < 0 or not self.table_id or self.first_line < 1 or self.last_line < self.first_line or self.columns < 1:
            raise StratboxValueError("rosstat.document_region_invalid")
        if bool(self.separator) == bool(self.column_starts):
            raise StratboxValueError("rosstat.document_geometry_required")
        if self.column_starts and (self.column_starts[0] != 0 or len(self.column_starts) != self.columns
                or tuple(sorted(set(self.column_starts))) != self.column_starts):
            raise StratboxValueError("rosstat.document_columns_invalid")


@dataclass(frozen=True)
class DocumentCell:
    __semantic_type_id__ = 'domain.rosstat.methods.documents.document_cell'
    table_id: str
    row: int
    column: int
    metric: str
    subject: str
    subject_namespace: str
    period: str | tuple[str, str]
    frequency: str
    unit: str
    measure_kind: str
    perimeter: str
    scale: Decimal = Decimal(1)
    dimensions: tuple[tuple[str, str], ...] = ()

    def __post_init__(self):
        if not all((self.table_id, self.metric, self.subject, self.subject_namespace,
                self.frequency, self.unit, self.perimeter)) or min(self.row, self.column) < 1:
            raise StratboxValueError("rosstat.document_cell_semantics_required")
        if self.measure_kind not in {"stock", "flow", "count", "ratio", "index"}:
            raise StratboxValueError("rosstat.document_measure_required")
        if not isinstance(self.scale, Decimal) or not self.scale.is_finite() or self.scale <= 0:
            raise StratboxValueError("rosstat.document_scale_invalid")
        if isinstance(self.period, tuple):
            if len(self.period) != 2 or date.fromisoformat(self.period[0]) > date.fromisoformat(self.period[1]):
                raise StratboxValueError("rosstat.document_interval_invalid")
            if self.measure_kind == "stock":
                raise StratboxValueError("rosstat.document_period_semantics_conflict")
        else:
            date.fromisoformat(self.period)
            if self.measure_kind == "flow":
                raise StratboxValueError("rosstat.document_period_semantics_conflict")
        if len(dict(self.dimensions)) != len(self.dimensions):
            raise StratboxValueError("rosstat.document_dimensions_invalid")


@dataclass(frozen=True)
class DocumentRules:
    __semantic_type_id__ = 'domain.rosstat.methods.documents.document_rules'
    source_id: str
    material_identity: ByteIdentity
    review_evidence: str
    regions: tuple[TextRegion, ...]
    cells: tuple[DocumentCell, ...]


@dataclass(frozen=True)
class DocumentTable:
    __semantic_type_id__ = 'domain.rosstat.methods.documents.document_table'
    id: str
    rows: tuple[tuple[str, ...], ...]
    page: int | None
    source_block: int
