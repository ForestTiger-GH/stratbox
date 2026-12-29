"""frank rg / common / layouts."""
from __future__ import annotations
from stratbox.shared.errors import StratboxValueError
from dataclasses import dataclass
from datetime import date
from decimal import Decimal
from stratbox.shared.identity import ByteIdentity


@dataclass(frozen=True)
class CellRule:
    __semantic_type_id__ = 'domain.frank_rg.methods.tables.cell_rule'
    sheet: str
    row: int
    column: int
    metric: str
    subject: str
    unit: str
    measure_kind: str
    period: str | tuple[str, str]
    frequency: str
    perimeter: str
    subject_namespace: str = "publisher"
    scale: Decimal = Decimal(1)
    dimensions: tuple[tuple[str, str], ...] = ()
    decimal_separator: str = "."
    missing_tokens: tuple[tuple[str, str], ...] = (("", "blank"), ("-", "dash"), ("—", "dash"))

    def __post_init__(self):
        if not all((self.sheet, self.metric, self.subject, self.subject_namespace, self.unit, self.frequency, self.perimeter)):
            raise StratboxValueError("frg.cell_semantics_required")
        if type(self.row) is not int or type(self.column) is not int or min(self.row, self.column) < 1:
            raise StratboxValueError("frg.cell_coordinate_invalid")
        if self.measure_kind not in {"stock", "flow", "index", "ratio", "count"}:
            raise StratboxValueError("frg.measure_kind_required")
        if self.decimal_separator not in {".", ","} or not isinstance(self.scale, Decimal) or self.scale <= 0 or not self.scale.is_finite():
            raise StratboxValueError("frg.numeric_settings_invalid")
        if isinstance(self.period, tuple):
            if len(self.period) != 2 or date.fromisoformat(self.period[0]) > date.fromisoformat(self.period[1]):
                raise StratboxValueError("frg.interval_invalid")
            if self.measure_kind == "stock":
                raise StratboxValueError("frg.stock_date_required")
        else:
            date.fromisoformat(self.period)
            if self.measure_kind == "flow":
                raise StratboxValueError("frg.flow_interval_required")
        if (len(dict(self.missing_tokens)) != len(self.missing_tokens) or any(status not in {"blank", "dash", "missing", "not_applicable", "withheld"} for _, status in self.missing_tokens)):
            raise StratboxValueError("frg.missing_token_settings_invalid")
        if len(dict(self.dimensions)) != len(self.dimensions):
            raise StratboxValueError("frg.dimensions_invalid")


@dataclass(frozen=True)
class CellAnchor:
    __semantic_type_id__ = 'domain.frank_rg.methods.tables.cell_anchor'
    sheet: str
    row: int
    column: int
    value: object
    formula: str | None = None


@dataclass(frozen=True)
class TableRules:
    __semantic_type_id__ = 'domain.frank_rg.methods.tables.table_rules'
    source_id: str
    cells: tuple[CellRule, ...] = ()
    original_identity: ByteIdentity | None = None
    sheet_shapes: tuple[tuple[str, int, int], ...] = ()
    anchors: tuple[CellAnchor, ...] = ()
    reviewed_originals: tuple[ByteIdentity, ...] = ()
    review_evidence: str = ""


def _rules(settings, context):
    supplied = context.parameters.get("table_rules")
    rules = supplied if supplied is not None else settings
    if not isinstance(rules, TableRules) or rules.source_id != settings.source_id:
        raise StratboxValueError("frg.table_rules_source_conflict")
    return rules
