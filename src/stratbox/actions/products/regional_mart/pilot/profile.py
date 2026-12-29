"""Auditable series and display rules for the first regional mart profile."""

from dataclasses import dataclass

from stratbox.domains.russia.fns.methods.products.requirements import PREPARED as REGISTER
from stratbox.shared.time.reporting_dates import DateBasis

from ..contracts import PROFILE_ID, ROLES

MEMBERS = (*ROLES, 'index')


@dataclass(frozen=True, slots=True)
class SheetSpec:
    metric_id: str
    name: str
    series_id: str
    unit: str
    date_basis: DateBasis


SHEETS = (
    SheetSpec('escrow_balance', 'Средства на счетах эскроу', 'cbr.project_finance.escrow',
              'rub_million', 'next_month_start'),
    SheetSpec(REGISTER[1], 'Субъекты МСП', REGISTER[0], REGISTER[2], REGISTER[3]),
    SheetSpec('territorial_offices', 'Банковские офисы', 'cbr.service_network.territorial_offices',
              'count', 'snapshot'),
)


def representation_id(role: str) -> str:
    return f'{PROFILE_ID}.{role}'
