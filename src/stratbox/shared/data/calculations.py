"""Calculations semantic contracts."""
from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, field, fields, is_dataclass, replace
from stratbox.shared.data.codecs.immutable import immutable




@dataclass(frozen=True)
class FormulaSpec:
    __semantic_type_id__ = 'data.formula_spec'
    expression: str
    operands: Mapping[str, str]
    output_metric: str
    unit: str
    group_by: tuple[str, ...] = ("period", "subject", "perimeter")

    def __post_init__(self):
        object.__setattr__(self, "operands", immutable(self.operands))
