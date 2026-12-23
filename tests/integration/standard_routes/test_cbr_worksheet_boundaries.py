"""Real layout variations with invented values and no dependence on publisher availability."""
from datetime import date
from decimal import Decimal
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


@pytest.mark.parametrize('series,caption,heading,first,second,indicator,axes', [
    ('cbr.funding.budget_all', 'в рублях',
     'Остатки бюджетных средств на счетах в кредитных организациях в рублях, млн руб.',
     'Средства федерального бюджета', 'Направление, требующее уточнения',
     'cbr.funding.budget_balances',
     {'budget_level': 'federal', 'account_scope': 'credit_institution_accounts'}),
    ('cbr.corporate_lending.structure_by_benchmark_interest_rate_type', 'Данные',
     'Задолженность по кредитам и приобретенным правам требования по кредитам юридическим лицам '
     'и индивидуальным предпринимателям по виду процентной ставки, млн руб.',
     'С фиксированной процентной ставкой', 'Ставка не установлена',
     'cbr.credit.portfolio_including_rights',
     {'rate_type': 'fixed', 'benchmark': 'not_applicable', 'rights': 'included'}),
])
def test_local_component_qualification(tmp_path, series, caption, heading, first, second, indicator, axes):
    from stratbox.sdk import Goal, Request
    book = Workbook()
    page = book.active
    page.title = caption
    page.append([heading])
    page.append(['Показатель', date(2026, 6, 1)])
    page.append([first, 1500])
    page.append([second, 120])
    key = 'balance.rub' if series.endswith('budget_all') else 'measures'
    request = Request((Goal('aligned', target=series, result='aligned', table=key,
                            inputs={'material': buffered(book)}, parameters={'use': 'source'}),))
    with DataSpace.open(tmp_path, mode='offline') as space:
        with space.run(request) as run:
            result = run.goal('aligned').output('dataset')
            assert result.additions['indicator'] == (indicator, None)
            assert result.additions['quantity'] == (Decimal('1.5'), None)
            assert result.additions['comparable'] == (True, False)
            assert axes.items() <= result.additions['dimensions'][0].items()
            assert result.rows[1]['value'] == 120
            assert not space.store.list()


def district_material(*, trim=False):
    book = Workbook()
    book.remove(book.active)
    regions = ('ЦЕНТРАЛЬНЫЙ', 'СЕВЕРО-ЗАПАДНЫЙ', 'ЮЖНЫЙ', 'СЕВЕРО-КАВКАЗСКИЙ',
               'ПРИВОЛЖСКИЙ', 'УРАЛЬСКИЙ', 'СИБИРСКИЙ', 'ДАЛЬНЕВОСТОЧНЫЙ')
    for caption, heading, date_text, coefficient in (
        ('объем', 'Объем кредитов', 'за май 2026', 3),
        ('задолженность', 'Задолженность по кредитам', 'на 01.06.2026', 10),
        ('в т.ч.просроч.', 'Просроченная задолженность по кредитам', 'на 01.06.2026', 1),
    ):
        page = book.create_sheet(caption)
        page.append([heading + ', предоставленным юридическим лицам и индивидуальным предпринимателям '
                     'в рублях, иностранной валюте и драгоценных металлах, ' + date_text +
                     '\\n(в разрезе федеральных округов и разделов ОКВЭД2), млн руб.'])
        labels = [letter + '. Sector' for letter in 'ABCDEFGHIJKLMPR'] + ['Прочее']
        if coefficient == 1:
            labels.reverse()
        page.append(['Округ', *labels])
        for number, name in enumerate(regions, 1):
            if trim and number == 8 and coefficient == 1:
                continue
            page.append([name + ' ФЕДЕРАЛЬНЫЙ ОКРУГ',
                         *(number * coefficient * ord(label[0]) for label in labels)])
    return buffered(book)


@pytest.mark.parametrize('trim', [False, True])
def test_district_roster_and_measures_are_independent(tmp_path, trim):
    keys = ('district.debt.total', 'district.overdue.total', 'district.issued.total')
    request = books.request(DISTRICT, issue='2026-06-01', material=district_material(trim=trim),
                            filename='01_03_C_Loans_corp_by_fd_activity_20260601.xlsx', tables=keys)
    with DataSpace.open(tmp_path, mode='offline') as space:
        with space.run(request) as run:
            debt, overdue, flow = (run.goal(k).output('dataset') for k in keys)
            assert len(debt.rows) == len(flow.rows) == 128
            assert not debt.coverage.pending_controls and not flow.coverage.pending_controls
            assert debt.rows[0]['period'] == '2026-06-01'
            assert flow.rows[0]['period'] == ('2026-05-01', '2026-05-31')
            assert ('district_incomplete' in overdue.coverage.pending_controls) == trim
            assert len(overdue.rows) == (112 if trim else 128)
            assert all(row['principal'][0] == 10 * row['value'] for row in overdue.rows)


def test_currency_reconciliation_preserves_reported_figures(tmp_path):
    book = Workbook()
    book.remove(book.active)
    keys = ('debt.total', 'debt.rub', 'debt.source_fx')
    for title, amounts in (
        ('итого', (300, 300, 300, 300)),
        ('в рублях', (200, 200, 200, 200)),
        ('в инвалюте', (99, 101, 98, 100)),
    ):
        page = book.create_sheet(title)
        page.append(['Задолженность, млн руб.'])
        page.append(['Территория', *(date(2026, m, 1) for m in range(1, 5))])
        page.append(['Москва', *amounts])
    payload = buffered(book)
    with DataSpace.open(tmp_path, mode='offline') as space:
        with space.run(books.request(CORP, tables=keys, material=payload)) as run:
            tables = tuple(run.goal(k).output('dataset') for k in keys)
        with space.run(books.request(CORP, tables=(keys[0],), material=payload,
                                     periods=('2026-02-01',))) as run:
            partial = run.goal(keys[0]).output('dataset')
        report = books.reconcile(reversed(tables))
        assert report['checked'] == 4
        assert report['counts'] == dict(exact=1, one_million=2, other=1, unevaluated=0)
        assert report['warnings'] == 0 and report['threshold_million_rub'] is None
        assert {s['residual'] for s in report['samples']['one_million']} == {-1, 1}
        assert report['samples']['other'][0]['operands'][0][0] == 300
        assert books.reconcile(tables[:2], examples=0)['counts']['unevaluated'] == 4
        assert books.reconcile(tables[:2], examples=0)['samples'] == {}
        with pytest.raises(ValueError, match='incompatible_currency'):
            books.reconcile((partial, *tables[1:]))
        with pytest.raises(ValueError, match='incompatible_currency'):
            books.reconcile(tables + tables[:1])
        assert all(r['value'] == 300 for r in tables[0].rows)
        assert not space.store.list()
