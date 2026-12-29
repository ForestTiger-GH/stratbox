"""Economic definitions for the standard regional editions. One binding can feed many sheets."""
from __future__ import annotations

from datetime import date, timedelta
from functools import lru_cache

from stratbox.domains.russia.cbr.common.regional_display import (
    CBR, CORP, COUNT, CURRENCY, ESCROW, MONEY, PERIODS as _PERIODS, RETAIL,
    funding, lending, project_finance,
)
from stratbox.domains.russia.fns.common.regional_display import legal, register
from stratbox.domains.russia.rosstat.common.regional_display import INDUSTRY, POPULATION, industry, population
from stratbox.shared.data.indicator import Sheet
from stratbox.domains.russia.fns.methods.products.requirements import LEGAL, LEGAL_METRICS, REGISTER_METRICS, SME
from stratbox.shared.time.aggregation import PeriodRule
from ..contracts import DEFAULT_PROFILE, PERIOD_PROFILES

OPENING = date(2019, 12, 31)
START = date(2020, 1, 1)
BANKS = (
    ('1481', 'Сбер'), ('1000', 'ВТБ'), ('354', 'ГПБ'), ('3251', 'ПСБ'),
    ('1326', 'Альфа'), ('2673', 'ТБанк'), ('963', 'Совком'), ('2312', 'ДОМРФ'),
    ('1978', 'МКБ'), ('3542', 'Озон'), ('3027', 'Яндекс'), ('841', 'ВБ'),
)
BANK_NUMBERS = tuple(k for k, _ in BANKS)
BANK = 'cbr.service_network.bank_offices'
SECTOR = 'cbr.service_network.territorial_offices'


def calendar(end: date):
    """Use actual month ends. The December comparison belongs to all three projections."""
    if type(end) is not date or end < OPENING or end.year > 2199:
        raise ValueError('The regional horizon must end between 2019-12-31 and 2199-12-31.')
    months = []
    point = OPENING
    while point <= end:
        months.append(point)
        first = point + timedelta(days=1)
        point = date(first.year + (first.month == 12), first.month % 12 + 1, 1) - timedelta(days=1)
    return {role: tuple(d for d in months if d.month % step == 0)
            for role, step in (('monthly', 1), ('quarterly', 3), ('annual', 12))}


def _catalog(profile, role):
    period = role or 'monthly'
    yield from lending(('corp', 'households', 'apk'), period)
    yield from funding()
    if profile in ('ru-core-escrow', 'ru-macro'):
        yield from project_finance(period)
    yield from legal()
    yield population()
    if profile == 'ru-macro':
        yield from industry(role)
    yield from lending(('sme', 'sme_ip'), period)
    yield from register(period)


@lru_cache(maxsize=8)
def sheets_for(profile=DEFAULT_PROFILE, role=None):
    """Return the active input union, or the exact ordered display plan for one book."""
    if profile not in PERIOD_PROFILES:
        raise ValueError('Unknown regional profile. Choose ru-core, ru-core-escrow or ru-macro.')
    if role is not None and role not in _PERIODS:
        raise ValueError('Unknown regional frequency.')
    sheets = tuple(_catalog(profile, role))
    if (len({s.metric_id for s in sheets}) != len(sheets)
            or len({s.name.casefold() for s in sheets}) != len(sheets)
            or any(not s.name or len(s.name) > 31 or set(s.name) & set(':/\\?*[]') for s in sheets)):
        raise ValueError('The regional catalog requires unique metrics and valid worksheet names.')
    return sheets


def targets_for(sheets):
    return tuple(dict.fromkeys(target for sheet in sheets for target in sheet.targets))
