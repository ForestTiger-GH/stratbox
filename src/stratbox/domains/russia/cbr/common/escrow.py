"""Reviewed source meanings and independent column/layout recognition rules."""
from dataclasses import dataclass
from datetime import date
from types import MappingProxyType
from stratbox.domains.russia.cbr.methods.tables.project_finance.contracts import EscrowIndicatorSpec

# Stable local inventory names behind the three neutral command roles.
COVERAGE_GROUPS = MappingProxyType({
    'population': 'publications', 'basis': 'geography', 'measures': 'workbook_indicators',
})


@dataclass(frozen=True, slots=True)
class EscrowColumnRule:
    __semantic_type_id__ = 'domain.cbr.common.escrow.escrow_column_rule'
    indicator_code: str
    required_tokens: tuple[str, ...]
    forbidden_tokens: tuple[str, ...] = ()
    required: bool = True

ESCROW_INDICATOR_SPECS = (
    EscrowIndicatorSpec(**{'code': 'active_credit_contracts_count', 'canonical_name': 'Кол-во действующих кредитных договоров', 'value_kind': 'number', 'unit': 'count', 'scale': '1', 'quantity_kind': 'count'}),
    EscrowIndicatorSpec(**{'code': 'active_credit_contracts_amount_mln_rub', 'canonical_name': 'Сумма действующих кредитных договоров, млн руб.', 'value_kind': 'number', 'unit': 'RUB', 'scale': '1000000', 'quantity_kind': 'stock'}),
    EscrowIndicatorSpec(**{'code': 'debt_mln_rub', 'canonical_name': 'Задолженность, млн руб.', 'value_kind': 'number', 'unit': 'RUB', 'scale': '1000000', 'quantity_kind': 'stock'}),
    EscrowIndicatorSpec(**{'code': 'escrow_accounts_count', 'canonical_name': 'Кол-во счетов эскроу', 'value_kind': 'number', 'unit': 'count', 'scale': '1', 'quantity_kind': 'count'}),
    EscrowIndicatorSpec(**{'code': 'escrow_accounts_with_balance_count', 'canonical_name': 'Кол-во счетов эскроу, имеющих остатки', 'value_kind': 'number', 'unit': 'count', 'scale': '1', 'quantity_kind': 'count'}),
    EscrowIndicatorSpec(**{'code': 'escrow_balance_mln_rub', 'canonical_name': 'Остатки средств на счетах эскроу, млн руб.', 'value_kind': 'number', 'unit': 'RUB', 'scale': '1000000', 'quantity_kind': 'stock'}),
    EscrowIndicatorSpec(**{'code': 'weighted_rate_federal_district_percent', 'canonical_name': 'Средневзвешенная ставка по кредитным договорам по федеральному округу, %', 'value_kind': 'percent', 'unit': 'percent', 'scale': '1', 'quantity_kind': 'ratio'}),
    EscrowIndicatorSpec(**{'code': 'average_rate_federal_district_percent', 'canonical_name': 'Средняя ставка по кредитным договорам по федеральному округу, %', 'value_kind': 'percent', 'unit': 'percent', 'scale': '1', 'quantity_kind': 'ratio'}),
    EscrowIndicatorSpec(**{'code': 'revealed_escrow_accounts_count', 'canonical_name': 'Кол-во «раскрытых» счетов эскроу', 'value_kind': 'number', 'unit': 'count', 'scale': '1', 'quantity_kind': 'count'}),
    EscrowIndicatorSpec(**{'code': 'revealed_escrow_amount_mln_rub', 'canonical_name': 'Сумма средств, перечисленных с «раскрытых» счетов эскроу, млн руб.', 'value_kind': 'number', 'unit': 'RUB', 'scale': '1000000', 'quantity_kind': None}),
)

ESCROW_COLUMN_RULES = (
    EscrowColumnRule(**{'indicator_code': 'active_credit_contracts_count', 'required_tokens': ('кол', 'во', 'действующих', 'кредитных', 'договоров'), 'forbidden_tokens': (), 'required': True}),
    EscrowColumnRule(**{'indicator_code': 'active_credit_contracts_amount_mln_rub', 'required_tokens': ('сумма', 'действующих', 'кредитных', 'договоров', 'млн', 'руб'), 'forbidden_tokens': (), 'required': True}),
    EscrowColumnRule(**{'indicator_code': 'debt_mln_rub', 'required_tokens': ('задолженность', 'млн', 'руб'), 'forbidden_tokens': (), 'required': False}),
    EscrowColumnRule(**{'indicator_code': 'escrow_accounts_count', 'required_tokens': ('кол', 'во', 'счетов', 'эскроу'), 'forbidden_tokens': ('имеющих', 'остатки'), 'required': True}),
    EscrowColumnRule(**{'indicator_code': 'escrow_accounts_with_balance_count', 'required_tokens': ('кол', 'во', 'счетов', 'эскроу', 'имеющих', 'остатки'), 'forbidden_tokens': (), 'required': False}),
    EscrowColumnRule(**{'indicator_code': 'escrow_balance_mln_rub', 'required_tokens': ('остатки', 'средств', 'счетах', 'эскроу', 'млн', 'руб'), 'forbidden_tokens': (), 'required': True}),
    EscrowColumnRule(**{'indicator_code': 'weighted_rate_federal_district_percent', 'required_tokens': ('средневзвешенная', 'ставка', 'кредитным', 'договорам', 'федеральному', 'округу', 'процент'), 'forbidden_tokens': (), 'required': True}),
    EscrowColumnRule(**{'indicator_code': 'average_rate_federal_district_percent', 'required_tokens': ('средняя', 'ставка', 'кредитным', 'договорам', 'федеральному', 'округу', 'процент'), 'forbidden_tokens': ('средневзвешенная',), 'required': False}),
    EscrowColumnRule(**{'indicator_code': 'revealed_escrow_accounts_count', 'required_tokens': ('кол', 'во', 'раскрытых', 'счетов', 'эскроу'), 'forbidden_tokens': (), 'required': True}),
    EscrowColumnRule(**{'indicator_code': 'revealed_escrow_amount_mln_rub', 'required_tokens': ('сумма', 'средств', 'перечисленных', 'раскрытых', 'счетов', 'эскроу', 'млн', 'руб'), 'forbidden_tokens': (), 'required': True}),
)
INDICATORS = {item.code: item for item in ESCROW_INDICATOR_SPECS}
REVEALED_INDICATORS = frozenset({'revealed_escrow_accounts_count', 'revealed_escrow_amount_mln_rub'})
CUMULATIVE_BASIS = 'cumulative_start_unspecified'
MONTHLY_BASIS = 'preceding_calendar_month'

# These observations are dated by the survey. Keep those dates as source keys.
_SURVEY_DATES = {date(2020, 2, 1): date(2020, 2, 3), date(2020, 3, 1): date(2020, 3, 2)}


def escrow_issue_date(month_start):
    return _SURVEY_DATES.get(month_start, month_start)


def escrow_issue_slot(issue):
    """Only the two documented exceptions can occupy a non-first-day slot."""
    return issue.replace(day=1) if issue in _SURVEY_DATES.values() else issue


# Inclusive issue boundaries from the project finance survey notes. Both
# account measures were published in the February–July 2026 transition.
_APPLICABILITY = {
    'active_credit_contracts_count': ('2020-11-01', None),
    'active_credit_contracts_amount_mln_rub': ('2020-11-01', None),
    'escrow_balance_mln_rub': ('2020-12-01', None),
    'escrow_accounts_count': ('2020-12-01', '2026-07-01'),
    'escrow_accounts_with_balance_count': ('2026-02-01', None),
    'average_rate_federal_district_percent': ('2020-04-01', '2023-01-01'),
    'weighted_rate_federal_district_percent': ('2023-02-01', None),
    'debt_mln_rub': ('2024-11-01', None),
    **{code: ('2026-08-01', None) for code in REVEALED_INDICATORS},
}


def indicator_span(metric):
    """Expose the same dated assertion to extraction, coverage and alignment."""
    return tuple(date.fromisoformat(day) if day else None for day in _APPLICABILITY[metric])


def escrow_comparable(metric, issue):
    """Regional books admit a closing value or a publisher-declared monthly flow."""
    first, last = _APPLICABILITY[metric]
    return issue.day == 1 and issue.isoformat() >= first and (last is None or issue.isoformat() <= last)


def source_indicators(issue):
    """The source book also retains earlier releases on their cumulative basis."""
    return tuple(code for code in INDICATORS
                 if code in REVEALED_INDICATORS or escrow_comparable(code, issue))


def record_method(issue, digest, layout):
    """Bind the interpretation, measure definitions and calendar to one original."""
    from stratbox.shared.data.codecs.identity import fingerprint
    return fingerprint(('escrow.dated_headers.percent_masks.v2', issue, digest, layout,
                        ESCROW_INDICATOR_SPECS, ESCROW_COLUMN_RULES, _APPLICABILITY,
                        CUMULATIVE_BASIS, MONTHLY_BASIS, tuple(_SURVEY_DATES.items())))


def required_indicators():
    """Source admission requirements, independent of output selection."""
    return tuple(INDICATORS[item.indicator_code] for item in ESCROW_COLUMN_RULES if item.required)
