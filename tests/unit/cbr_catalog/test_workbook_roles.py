"""Adversarial names are fixtures, independent of changes to the live URLs."""
from types import SimpleNamespace
import pytest

from stratbox.domains.cbr.domain import DOMAIN
from stratbox.domains.cbr.common.workbooks import BOOKS
from stratbox.domains.cbr.methods.tables.statistics.matching import census, role


def settings(suffix):
    series, = [name for name in BOOKS if name.endswith('.' + suffix)]
    return DOMAIN.series[series].commands['command.table.interpret'].settings


def test_catalog_and_collision():
    assert len(BOOKS) == len({b.stem for b in BOOKS.values()}) == 40
    assert sum(len(b.roles) for b in BOOKS.values() if b.layout != 'F') == 156
    for book in BOOKS.values():
        if book.layout not in ('X', 'F'):
            assert len(book.roles) == len(settings(book.series.split('.')[-1]).variants)
    debt = settings('corp_debt_subj')
    mortgage = settings('mortgage_debt')
    assert role(debt, 'в т.ч. просроч. в рублях') == 'overdue.rub'
    assert role(mortgage, 'с учетом приобр. прав итого') == 'including_rights.total'
    assert role(mortgage, 'в т.ч. просроч. в рублях') == 'overdue.rub'
    result = census(debt, [SimpleNamespace(name=s, cells=()) for s in ('в рублях', 'врублях', 'итого')])
    assert [r['state'] for r in result] == ['ambiguous', 'ambiguous', 'candidate']


@pytest.mark.parametrize('separator', [' ', '', '   ', '\u00a0', '\u202f', '\u2009', '\u200b', '\ufeff'])
def test_local_word_boundaries(separator):
    for source, prefix in [('sme_debt_subj_f', 'МСП'), ('sme_debt_subj_i', 'ИП')]:
        table = settings(source)
        name = separator.join((prefix, 'в', 'т.ч.', 'проср.', 'в', 'рублях'))
        assert role(table, ' ' + name + ' ') == 'overdue.rub'
    assert role(settings('dep_corp'), 'в\u2060рублях') is None
    assert role(settings('dep_corp'), 'в т.ч. просроч. в рублях') is None
    assert role(settings('escrow_accounts'), 'итого') is None


def test_all_55_priority_regional_roles_resolve_under_spacing_changes():
    priority = tuple(book for book in BOOKS.values() if book.layout == 'R'
                     and (not book.code.startswith('H') or book.code in ('H01', 'H02')))
    assert (len(priority), sum(len(book.roles) for book in priority)) == (15, 55)
    for book in priority:
        settings = DOMAIN.series[book.series].commands['command.table.interpret'].settings
        for key in book.roles:
            measure, axis = key.split('.')
            caption = {'total': 'итого', 'rub': 'в рублях', 'source_fx': 'в инвалюте'}[axis]
            if measure == 'overdue':
                caption = 'в т.ч. просроч. ' + caption
            for separator in (' ', '', '\u00a0', '\u202f', '\u200b'):
                assert role(settings, caption.replace(' ', separator)) == key, (book.code, key)


def test_unreviewed_components_do_not_inherit_the_sheet_indicator():
    from stratbox.domains.cbr.common.indicators import FIELDS
    from stratbox.domains.cbr.methods.alignment.sheets import block
    for book in BOOKS.values():
        if book.code in ('F09', 'C20'):
            assert not any(key[0] == book.series for key in FIELDS)
            assert block(book, book.roles[0], {'subject': 'Итого', 'unit': 'RUB'}) is None
