"""Calculations semantic contracts."""
from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from decimal import ROUND_HALF_EVEN
from stratbox.shared.data.codecs.immutable import immutable
from stratbox.shared.errors import StratboxValueError


@dataclass(frozen=True, slots=True)
class _FormulaArithmeticProfile:
    revision: str
    precision: int = 80
    rounding: str = ROUND_HALF_EVEN
    emin: int = -999999
    emax: int = 999999
    clamp: int = 0


FORMULA_ARITHMETIC_PROFILE = _FormulaArithmeticProfile('formula-decimal-v1')


@dataclass(frozen=True)
class FormulaSpec:
    __semantic_type_id__ = 'data.formula_spec'
    expression: str
    operands: Mapping[str, str]
    output_metric: str
    unit: str
    group_by: tuple[str, ...] = ("period", "subject", "perimeter")
    semantic_profile: str = 'unqualified'

    def __post_init__(self):
        if self.semantic_profile not in {'unqualified', 'scientific', 'numeric_only'}:
            raise StratboxValueError('calculation.semantic_profile_invalid')
        object.__setattr__(self, "operands", immutable(self.operands))
