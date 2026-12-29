"""Reviewed project finance HTML tables and their original measurement bases."""

from dataclasses import replace
import re

from stratbox.domains.russia.cbr.common.escrow import INDICATORS
from .columns import is_subject_header_cell
from .contracts import ResolvedEscrowColumn


# The February and March observations are dated on the actual survey days.
HTML_ISSUES = frozenset({
    '2020-01-01', '2020-02-03', '2020-03-02',
    *(f'2020-{month:02d}-01' for month in range(4, 13)),
    *(f'2021-{month:02d}-01' for month in range(1, 13)),
})

# The November table distinguishes concluded and active contracts. The
# December notes restrict account balances and counts to accounts still open.
# Earlier surveys can include terminated contracts and transferred amounts.
# Keep the original headings and exact coordinates with distinct identities.
_CONTRACTS = 'active_credit_contracts_count'
_AMOUNT = 'active_credit_contracts_amount_mln_rub'
_ACCOUNTS = 'escrow_accounts_count'
_BALANCE = 'escrow_balance_mln_rub'
_RELEASED = 'revealed_escrow_accounts_count'
_TRANSFERRED = 'revealed_escrow_amount_mln_rub'
_RATE = 'average_rate_federal_district_percent'
_EARLY = {
    _CONTRACTS: 'historical_credit_contracts_count',
    _AMOUNT: 'historical_credit_contracts_amount_mln_rub',
    _ACCOUNTS: 'historical_escrow_accounts_count',
    _BALANCE: 'historical_escrow_balance_mln_rub',
}
HISTORICAL_INDICATORS = frozenset(_EARLY.values())


def _label(raw, issue):
    """Remove survey footnote markers even when superscripts touch punctuation."""
    text = str(raw).casefold().replace('ё', 'е').replace('\xa0', ' ')
    text = re.sub(r'(?<=[а-я.%\s])[1-6](?=[\s,.);:]|$)', ' ', text)
    text = ' '.join(re.sub(r'[^а-яa-z0-9%]+', ' ', text).split())
    if issue == '2020-07-01' and text == '0кол во счетов эскроу':
        return 'кол во счетов эскроу'
    return text


def _columns(issue):
    """Return all required labels for the issue, independent of their order."""
    labels = {}

    def add(code, name=None, *, earlier=False):
        spec = INDICATORS[code]
        label = name or spec.canonical_name
        if earlier:
            spec = replace(spec, code=_EARLY[code], canonical_name=label,
                           quantity_kind='count' if spec.unit == 'count' else None)
        labels[_label(label, issue)] = spec

    if issue < '2020-12-01':
        scope = 'заключенных ' if issue == '2020-11-01' else ''
        count = 'Количество' if issue <= '2020-02-03' else 'Кол-во'
        suffix = ', шт.' if issue == '2020-05-01' else ''
        add(_CONTRACTS, f'{count} {scope}кредитных договоров{suffix}', earlier=True)
        add(_AMOUNT, f'Сумма {scope}кредитных договоров, млн руб.', earlier=True)
        if issue == '2020-01-01':
            add(_ACCOUNTS, 'Количество счетов эскроу, включая «раскрытые» счета эскроу', earlier=True)
            add(_BALANCE, 'Остатки средств на счетах эскроу, в т.ч. «раскрытых» счетов эскроу, млн руб.',
                earlier=True)
        else:
            add(_ACCOUNTS, earlier=True)
            add(_BALANCE, earlier=True)
    else:
        add(_ACCOUNTS)
        add(_BALANCE)
    if issue >= '2020-11-01':
        add(_CONTRACTS)
        add(_AMOUNT)
    if issue >= '2020-04-01':
        add(_RATE)
    add(_RELEASED, 'Количество «раскрытых» счетов эскроу' if issue == '2020-01-01' else None)
    add(_TRANSFERRED)
    return labels


def historical_columns(headers, issue):
    """Match one exact historical signature. Preserve physical column numbers."""
    if issue not in HTML_ISSUES or len(headers) < 8:
        return ()
    start = 2
    # In May 2021 the ordinal header spans two cells, the subject in
    # numbered data rows spans two cells and the district spans three.
    if issue == '2021-05-01' and not str(headers[1] or '').strip():
        start = 3
    if not is_subject_header_cell(headers[start - 1]):
        return ()
    expected = _columns(issue)
    result = []
    for index, raw in enumerate(headers[start:], start):
        spec = expected.pop(_label(raw, issue), None)
        if spec is None:
            return ()
        result.append(ResolvedEscrowColumn(str(raw), index, spec))
    return () if expected else tuple(result)


def historical_rows(rows, issue):
    """Normalize the survey total only for the issue that uses this spelling."""
    for row in rows:
        if (issue == '2020-03-02' and len(row) >= 2 and str(row[0]).strip().casefold() == 'итог'
                and not str(row[1] or '').strip()):
            yield ('Итого', *row[1:])
        else:
            yield row
