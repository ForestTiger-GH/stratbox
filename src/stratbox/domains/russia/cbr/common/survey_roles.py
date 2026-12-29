"""Publisher worksheet contracts for the thirteen rolling non-lending matrices."""
from functools import lru_cache
import re
from types import MappingProxyType


def _survey():
    return dict(table_1='positions', reported_transactions='transactions',
                reported_growth_mom='growth.mom', reported_growth_yoy='growth.yoy',
                reported_growth_ytd='growth.ytd')


ROLES = MappingProxyType({key: MappingProxyType(roles) for key, roles in {
    'cbr.monetary_statistics.annex_survey_dc': dict(table_1='annex', table_2='annex.sa'),
    'cbr.monetary_statistics.balance_odc': dict(
        balances='balances', table_2='loans', table_3='deposits.m2x', table_4='deposits.other'),
    'cbr.monetary_statistics.monetary_agg': dict(
        table_1='aggregates', table_2='sectors', reported_growth_mom='growth.mom',
        reported_growth_yoy='growth.yoy', reported_growth_ytd='growth.ytd'),
    'cbr.monetary_statistics.survey_cb': _survey(),
    'cbr.monetary_statistics.survey_dc_new': _survey(),
    'cbr.monetary_statistics.survey_odc': _survey(),
    'cbr.exchange_rates.exchange_rate': dict(table_1='monthly', table_2='quarterly', table_3='shares'),
    'cbr.household_finance.households_bm': dict(balances='balances', balances_sa='balances.sa'),
    'cbr.household_finance.households_om': dict(
        reported_transactions='transactions', reported_transactions_sa='transactions.sa'),
    'cbr.external_debt.debt_cur-mat_new': dict(table_1='vintage'),
    'cbr.external_debt.debt_maturity': dict(table_1='vintage'),
    'cbr.external_debt.debt_new': dict(table_1='vintage'),
    'cbr.securities.debt_securities': dict(
        table_1='nominal.quarterly', table_2='nominal.monthly',
        table_3='market.quarterly', table_4='market.monthly'),
}.items()})


@lru_cache(maxsize=1)
def settings():
    from stratbox.domains.russia.cbr.series.exchange_rates._manifest import SERIES as exchange
    from stratbox.domains.russia.cbr.series.external_debt._manifest import SERIES as debt
    from stratbox.domains.russia.cbr.series.household_finance._manifest import SERIES as household
    from stratbox.domains.russia.cbr.series.monetary_statistics._manifest import SERIES as monetary
    from stratbox.domains.russia.cbr.series.securities._manifest import SERIES as securities
    return MappingProxyType({s.id: s.commands['command.table.interpret'].settings
        for s in (*exchange, *debt, *household, *monetary, *securities) if s.id in ROLES})


def variant_key(series, value):
    """Finite bilingual abbreviations only. Do not equate arbitrary lookalike letters."""
    if series.startswith('cbr.external_debt.'):
        return value.replace('–', '-').replace('—', '-')
    if series.startswith('cbr.monetary_statistics.survey_') and value in {'мм_%', 'mm_%'}:
        return 'мм_%' if series.endswith('.survey_cb') else 'mm_%'
    if series.endswith('.balance_odc') and value in {'депозитывm2x', 'депозитывм2x', 'депозитывm2х'}:
        return 'депозитывм2х'
    if series.endswith('.annex_survey_dc') and value == 'приложениекобзору(с.к.)':
        return 'приложениекобзору(с.к)'
    return value


def vintage(role):
    match = re.fullmatch(r'vintage\.(\d{4})-(\d{4})', role)
    if match and 1900 <= int(match[1]) <= int(match[2]) <= 2200:
        return int(match[1]), int(match[2])
    return None


def role(spec, variant, name):
    if not variant or variant.role == 'metadata':
        return None
    key = ROLES[spec.series_id][variant.variant_id]
    if key != 'vintage':
        return key
    from stratbox.domains.russia.cbr.methods.tables.statistics.matching import keys
    key += '.' + variant_key(spec.series_id, keys(name)[1])
    return key if vintage(key) else None


def inventory(spec, sheets, names=()):
    """Full reads report visibility. Untouched package entries remain explicitly unread."""
    from stratbox.domains.russia.cbr.methods.tables.statistics.matching import census, variant
    visible = tuple(s for s in sheets if s.visibility == 'visible')
    states = {item['name']: item for item in census(spec, visible)}
    physical = {s.name: s for s in sheets}
    for name in names or tuple(physical):
        item = variant(spec, name)
        key = role(spec, item, name)
        if name not in physical:
            state = 'unread'
        elif name not in states:
            state = physical[name].visibility
        elif item and item.role == 'metadata':
            state = 'support'
        else:
            state = states[name]['state']
        yield name, key, state
