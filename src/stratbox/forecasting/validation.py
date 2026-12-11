"""Cell-level findings with enough detail to inspect a calculation or patch."""
from dataclasses import dataclass
from decimal import Decimal
from typing import Literal

from stratbox.forecasting.models import CellKey


@dataclass(frozen=True, slots=True)
class ForecastFinding:
    code: str
    severity: Literal['error', 'warning', 'info']
    cell_key: CellKey | None = None
    rule_id: str | None = None
    required_inputs: tuple[CellKey, ...] = ()
    present_inputs: tuple[CellKey, ...] = ()
    difference: Decimal | None = None
    tolerance: Decimal | None = None
    precision: int | None = None
    row: int | None = None
    column: int | None = None

    @property
    def blocking(self) -> bool:
        return self.severity == 'error'
