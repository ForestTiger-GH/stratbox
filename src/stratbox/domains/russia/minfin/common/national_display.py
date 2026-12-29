"""National budget rows. Every scope has three native frequencies and a signed balance."""
from dataclasses import dataclass
from datetime import date
from decimal import Decimal

PERIMETERS = {
    'minfin.fedbud.annex3': ('russian_federal_budget', 'федерального бюджета'),
    'minfin.conbud': ('russian_consolidated_budget', 'консолидированного бюджета РФ и бюджетов государственных внебюджетных фондов'),
    'minfin.subbud': ('russian_regional_budgets', 'консолидированных бюджетов субъектов РФ'),
}
MEASURES = {
    'budget.revenue': 'Доходы',
    'budget.expenditure': 'Расходы',
    'budget.balance': 'Сальдо',
}
TARGETS = frozenset(f'{key}.{role}' for key in PERIMETERS for role in ('monthly', 'quarterly', 'annual'))
SCHEMA = 'minfin.budget'


@dataclass(frozen=True)
class Indicator:
    key: str
    title: str
    group: str = 'Государственные финансы'
    publisher: str = 'Минфин России'
    unit: str = 'млрд руб.'
    source_unit: str = 'RUB'
    divisor: int = 10**9

    def applicable(self, role, day):
        return True


INDICATORS = tuple(
    Indicator(f'{scope}.{metric}', f'{label} {name} с начала года')
    for scope, (_, name) in PERIMETERS.items() for metric, label in MEASURES.items()
)


def headlines(target, data, available_on):
    """Retain the reported YTD interval. Never substitute the balance by a difference."""
    from stratbox.domains.russia.minfin.records import decode

    scope, frequency = target.rsplit('.', 1)
    dataset = decode(target, data, issue=available_on)
    seen = set()
    for row in dataset.rows:
        metric = row['metric']
        if metric not in MEASURES:
            continue
        end = date.fromisoformat(row['period_end'])
        key = f'{scope}.{metric}', frequency, end
        if (key in seen or row['subject'] != 'RU' or row['frequency'] != frequency
                or row['perimeter'] != PERIMETERS[scope][0] or row['unit'] != 'RUB'
                or row['period_start'] != f'{end.year}-01-01' or row['scale'] != 10**9
                or row['value_basis'] != ('annual' if frequency == 'annual' else 'ytd')
                or (row['value_status'] == 'reported') != (row['value'] is not None)):
            raise ValueError(f'Unqualified fiscal interval {key}')
        seen.add(key)
        amount = Decimal(row['value']) if row['value'] is not None else None
        yield key, (amount, row['value_status'], available_on, row['evidence_ref'])
    if {cell[0] for cell in seen} != {f'{scope}.{metric}' for metric in MEASURES}:
        raise ValueError(f'Incomplete headline selection for {target}')
