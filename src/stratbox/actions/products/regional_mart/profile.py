"""Auditable series and display rules for the first regional mart profile."""

from dataclasses import dataclass

from stratbox.shared.time.reporting_dates import DateBasis

PRODUCT_ID = 'regional_mart'
PROFILE_ID = 'regional-mart-pilot-1'
ROLES = ('monthly', 'quarterly', 'annual')
MEMBERS = (*ROLES, 'index')
XLSX = 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
PREPARED_SCHEMA = 'regional-observations-v1'
INDEX_NAME = 'regional-mart-index.json'
BOOK_NAMES = {
    'monthly': 'Региональная_витрина_месячная.xlsx',
    'quarterly': 'Региональная_витрина_квартальная.xlsx',
    'annual': 'Региональная_витрина_годовая.xlsx',
}
TOC = 'Главная'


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
    SheetSpec('sme_entities', 'Субъекты МСП', 'fns.sme', 'count', 'same_month_tenth'),
    SheetSpec('territorial_offices', 'Банковские офисы', 'cbr.service_network.territorial_offices',
              'count', 'snapshot'),
)


def representation_id(role: str) -> str:
    return f'{PROFILE_ID}.{role}'
