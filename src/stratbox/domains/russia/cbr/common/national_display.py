"""Russian captions for a single list of flows shared by all three national tabs."""
from .regional_display import CURRENCY, _CREDIT

FLOW_TITLES = {
    f'credit.{borrower}.issued.{currency}': f'{title} · выдано за период · {label}'
    for borrower, (_, title, _, _) in _CREDIT.items()
    for currency, _, label in CURRENCY
}
FLOW_TITLES.update({
    'project_finance.revealed_escrow_accounts_count':
        'Проектное финансирование · раскрытые счета за период',
    'project_finance.revealed_escrow_amount_mln_rub':
        'Проектное финансирование · перечислено с раскрытых счетов за период',
})
