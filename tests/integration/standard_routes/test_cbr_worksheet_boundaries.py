"""Real layout variations with invented values and no dependence on publisher availability."""
from datetime import date
from io import BytesIO

from openpyxl import Workbook
from openpyxl.styles import Alignment
import pytest

from stratbox.sdk import DataSpace
from stratbox.sdk.analytical import cbr_workbooks as books


CORP = 'cbr.corporate_lending.corp_debt_subj'
DISTRICT = 'cbr.corporate_lending.fd_okved2'


def buffered(workbook):
    stream = BytesIO()
    workbook.save(stream)
    return stream.getvalue()


def _region_book(*, duplicate=False):
    book = Workbook()
    book.remove(book.active)
    for name, title, amount in (
        ('в т.ч.просроч.в рублях', 'Просроченная задолженность', 5),
        ('в\u2009рублях', 'Задолженность', 100),
    ):
        page = book.create_sheet(name)
        page.append([title + ' по кредитам в рублях, млн руб.'])
        page.append(['Территория', date(2026, 6, 1)])
        page.append(['ЦЕНТРАЛЬНЫЙ ФЕДЕРАЛЬНЫЙ ОКРУГ', amount])
        page.append(['Белгородская область', amount])
        if title.startswith('Про'):
            page['A4'].alignment = Alignment(indent=1)
            if duplicate:
                page.append(['Белгородская\u00a0область', 1])
    return buffered(book)


@pytest.mark.parametrize('duplicate', [False, True])
def test_regional_indent_and_repeated_subject(tmp_path, duplicate):
    request = books.request(CORP, tables=('debt.rub', 'overdue.rub'), material=_region_book(duplicate=duplicate),
                            retain=('records',))
    with DataSpace.open(tmp_path, mode='offline') as space:
        with space.run(request) as result:
            assert result.goal('debt.rub').output('dataset').rows[1]['value'] == 100
            if duplicate:
                assert result.outcome != 'succeeded'
                assert [r.metadata['table'] for r in space.inventory(CORP, role='records')] == ['debt.rub']
            else:
                assert result.outcome == 'succeeded', result.coverage()
                overdue = result.goal('overdue.rub').output('dataset')
                assert 'principal' in overdue.coverage.controls
                assert not overdue.coverage.pending_controls
                assert overdue.rows[1]['principal'][0] == 100
                assert dict(overdue.rows[1]['dimensions'])['source_hierarchy'] == 'Белгородская область'
