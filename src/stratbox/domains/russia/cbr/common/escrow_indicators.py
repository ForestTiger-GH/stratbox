"""Only the two reviewed survey stocks are common statistical concepts."""
from stratbox.domains.russia.cbr.common.escrow import indicator_span
from stratbox.shared.data.harmonisation.specs import FieldBinding, IndicatorSpec, MemberSpec


SOURCE = 'cbr.project_finance.escrow'
BALANCE, CONTRACTS = INDICATORS = (
    IndicatorSpec(
        'cbr.project_finance.escrow_balance', 'cbr', 'cbr.project_finance.escrow_balance.v1',
        'Funds on open escrow accounts in the housing project finance survey',
        'open_project_escrow_accounts', 'stock', 'snapshot', 'monthly', 'RUB', 1_000_000_000,
        'disjoint_same_snapshot',
        {'ru': 'Остатки на открытых счетах эскроу по проектному финансированию жилищного строительства',
         'en': 'Housing project escrow balance on open accounts'},
        {'ru': 'Остатки эскроу по проектам', 'en': 'Housing project escrow balance'},
        {'ru': 'млрд руб.', 'en': 'RUB billion'}, allowed_uses=('source', 'regional')),
    IndicatorSpec(
        'cbr.project_finance.active_contracts', 'cbr', 'cbr.project_finance.active_contracts.v1',
        'Active housing development loan agreements at the survey date',
        'active_housing_development_contracts', 'count', 'snapshot', 'monthly', 'count', 1,
        'disjoint_same_snapshot',
        {'ru': 'Количество действующих кредитных договоров по проектному финансированию жилищного строительства',
         'en': 'Number of active housing development credit contracts'},
        {'ru': 'Действующие договоры по проектам', 'en': 'Active development credit contracts'},
        {'ru': 'единиц', 'en': 'count'}, allowed_uses=('source', 'regional')),
)

MEMBERS = tuple(MemberSpec(item.id, {}, item.titles, item.short_titles) for item in INDICATORS)

# One interpreted layout follows either of the physical HTML and XLSX readers.
BINDINGS = tuple(
    FieldBinding(SOURCE, 'main', 'source-observations.v1', 'project_finance_survey', role,
                 concept.unit, scale, concept.id, concept.definition_id, indicator_span(role),
                 quantity_rule='native' if scale == concept.scale else 'exact_scale')
    for role, concept, scale in (
        ('escrow_balance_mln_rub', BALANCE, 1_000_000),
        ('active_credit_contracts_count', CONTRACTS, 1),
    )
)
