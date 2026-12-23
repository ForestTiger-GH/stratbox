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
