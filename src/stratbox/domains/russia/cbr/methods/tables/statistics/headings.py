"""Workbook inventory recognizers use the same content rules as extraction."""
from .matching import check_industry_caption


def industry_heading(book, title, name=''):
    if book.code == 'C07':
        from ..corporate_lending.debt.schema import resolve_cbr_0105a_debt_corp_sheet_spec
        spec = resolve_cbr_0105a_debt_corp_sheet_spec(title, allow_unrelated=True)
        measure = 'overdue' if spec and spec.measure == 'overdue_debt' else 'debt'
    else:
        from ..corporate_lending.issuance.parser import _recognize_sheet
        spec = _recognize_sheet(title)
        measure = 'issued'
    if spec:
        check_industry_caption(name, 'overdue_debt' if measure == 'overdue' else measure, spec.currency_scope)
        return measure + '.' + {'rubles': 'rub', 'foreign_currency_and_precious_metals': 'source_fx',
                                 'total': 'total'}[spec.currency_scope]
    return None
