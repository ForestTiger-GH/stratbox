"""National display order and admission, independent of evidence arrival order."""
from __future__ import annotations

from dataclasses import dataclass
from hashlib import sha256
import json

from stratbox.domains.russia.cbr.common.national_display import FLOW_TITLES
from stratbox.domains.russia.minfin.common import national_display as fiscal
from stratbox.domains.russia.rosstat.common.national_display import INDICATORS, TARGET
from stratbox.shared.time.aggregation import PeriodRule

from ..regional_mart.contracts import ROLES
from ..regional_mart.periods.catalog import sheets_for

_PRODUCTION = 'Производство и инвестиции'
_GROUPS = {
    'industrial_production': _PRODUCTION,
    'fns.1yur': 'Юридические лица и банкротства',
    'credit.corp': 'Кредитование ЮЛ и ИП',
    'credit.households': 'Кредитование физических лиц',
    'credit.apk': 'Кредитование АПК',
    'funding.business': 'Средства клиентов · всего, организации и ИП',
    'funding.households': 'Средства физических лиц и счета эскроу',
    'project_finance': 'Проектное финансирование',
    'population': 'Демография',
    'credit.sme': 'МСП · кредитование',
    'credit.sme_ip': 'МСП · в том числе ИП',
    'fns.sme': 'МСП · реестр ФНС',
}


@dataclass(frozen=True)
class CountryIndicator:
    key: str
    title: str
    publisher: str
    group: str
    unit: str
    source_unit: str
    native_scale: int
    divisor: int
    roles: tuple[str, ...]
    sme: bool


def _family(key):
    family, kind, *_ = key.split('.')
    if family == 'funding':
        if kind in ('dep_ind', 'dep_ind_no_escrow', 'escrow_accounts'):
            return 'funding.households'
        if kind in ('funds_clients', 'funds_org', 'dep_corp', 'dep_entrepreneur'):
            return 'funding.business'
    return family + '.' + kind if family in ('credit', 'fns') else family


def _policy():
    plans = {role: {s.metric_id: s for s in sheets_for(role=role)} for role in ROLES}
    items = []
    for sheet in sheets_for():
        key = sheet.metric_id
        series = {role: plan[key] for role, plan in plans.items() if key in plan}
        if not series or any((s.unit, s.native_unit, s.native_scale, s.output_scale, s.source, s.rule, s.targets)
                             != (sheet.unit, sheet.native_unit, sheet.native_scale, sheet.output_scale,
                                 sheet.source, sheet.rule, sheet.targets) for s in series.values()):
            raise ValueError(f'Inconsistent regional measure across frequencies: {key}')
        title = FLOW_TITLES[key] if sheet.rule == PeriodRule.SUM else sheet.title
        if key not in FLOW_TITLES and any(s.title != title for s in series.values()):
            raise ValueError(f'Missing common national caption for {key}')
        items.append(CountryIndicator(key, title, sheet.source, _GROUPS[_family(key)], sheet.unit,
                                      sheet.native_unit, sheet.native_scale, sheet.output_scale,
                                      tuple(series), sheet.sme))
    order = tuple(_GROUPS.values())
    return tuple(sorted(items, key=lambda x: (x.sme, order.index(x.group))))


COUNTRY_POLICY = _policy()


def catalogue(tables, country_ids=()):
    """One row per populated country ID, interleaved with the selected native families."""
    targets = {t['target'] for t in tables}
    native = INDICATORS if TARGET in targets else ()
    if targets.intersection(fiscal.TARGETS):
        native += fiscal.INDICATORS
    selected = set(country_ids)
    extra = tuple(s for s in COUNTRY_POLICY if s.key in selected)
    if len(extra) != len(selected) or selected.intersection(s.key for s in native):
        raise ValueError('Unmapped or competing national indicators.')
    ordered = native + extra
    return tuple(sorted(ordered, key=lambda s: s.group != _PRODUCTION))


def layout_digest(layout):
    return sha256(json.dumps(layout, ensure_ascii=False, sort_keys=True, separators=(',', ':')).encode()).hexdigest()
