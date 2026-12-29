"""Escrow selection, method identity and physical parsing from managed inputs."""

from contextlib import closing
from datetime import date
from decimal import Decimal
from io import BytesIO
from types import SimpleNamespace

from openpyxl import load_workbook
import pytest

from stratbox.actions.products.regional_mart.periods.inputs.economy_materials import ESCROW, original_rows
from stratbox.actions.products.regional_mart.periods.evidence import Matrix, Source
from stratbox.actions.products.regional_mart.periods.inputs.real_economy import extract
from stratbox.domains.russia.cbr.common.escrow import escrow_comparable
from stratbox.domains.russia.cbr.methods.interpretation.project_finance import interpret
from stratbox.domains.russia.cbr.series.project_finance.escrow import ESCROW_TABLE
from stratbox.sdk import DataSpace
from stratbox.sdk.analytical.regional.inputs import sources
from stratbox.shared.errors import StratboxValueError
from tests.integration.notebook_tasks.test_escrow import _ten_measure_publication
from tests.integration.standard_routes.test_regional_economy import project_finance_workbook
from tests.unit.cbr_escrow.test_replay import context, publication, source

_AUGUST = date(2026, 8, 1)
_CLOSE = date(2026, 7, 31)
_FLOW = 'project_finance.revealed_escrow_accounts_count'


def _write(path, change):
    with closing(load_workbook(BytesIO(project_finance_workbook()))) as book:
        change(book.active)
        book.save(path)
    return Source(ESCROW, '', 'originals', path.name, str(_AUGUST), path, _AUGUST)


@pytest.mark.parametrize('metric,first,last', [
    ('weighted_rate_federal_district_percent', '2023-02-01', None),
    ('average_rate_federal_district_percent', '2020-04-01', '2023-01-01'),
    ('debt_mln_rub', '2024-11-01', None),
    ('escrow_accounts_count', '2020-12-01', '2026-07-01'),
    ('escrow_accounts_with_balance_count', '2026-02-01', None),
    ('revealed_escrow_accounts_count', '2026-08-01', None),
])
def test_reviewed_first_and_last_publications(metric, first, last):
    from datetime import timedelta
    start = date.fromisoformat(first)
    assert escrow_comparable(metric, start)
    assert not escrow_comparable(metric, (start - timedelta(days=1)).replace(day=1))
    if last:
        end = date.fromisoformat(last)
        assert escrow_comparable(metric, end)
        assert not escrow_comparable(metric, (end + timedelta(days=31)).replace(day=1))


def test_calendar_is_independent_of_missing_or_parenthesized_monthly_basis(tmp_path):
    def prepare(sheet):
        sheet['G1'] = 'Кол-во счетов эскроу (имеющих остатки)'
        sheet['K1'] = 'Кол-во «раскрытых» счетов эскроу (за месяц)'
        sheet['K3'] = 17
        sheet['L1'] = 'Сумма средств, перечисленных с «раскрытых» счетов эскроу, млн руб.'
        sheet['C3'] = '?'

    src = _write(tmp_path / '01082026.xlsx', prepare)
    with closing(Matrix(tmp_path, 'ru-macro', _CLOSE, 'test', lambda: None)) as matrix:
        matrix.ingest((src,), extract, isolate_layouts=True)
        matrix.measure()
        metrics = matrix.coverage['monthly']
        count = metrics[_FLOW]
        assert count['required'] == 94 and count['satisfied'] == 3
        amount = metrics['project_finance.revealed_escrow_amount_mln_rub']
        assert amount['required'] == amount['missing'] == 94
        assert amount['observed'] == 0
        assert metrics['project_finance.escrow_accounts_with_balance_count']['observed'] == 3
        assert metrics['project_finance.escrow_accounts_count']['observed'] == 0
        assert any('release_basis_conflict' in message for message in matrix.warnings)
        assert any('unparsed_cell' in message and 'row=3&column=3' in message for message in matrix.warnings)


def test_announced_future_method_stays_cumulative_and_excel_percentages_keep_units(tmp_path):
    def prepare(sheet):
        sheet['I2'] = 0.04675
        sheet['I2'].number_format = '0.00%'
        sheet['J2'] = 4.675
        sheet['J2'].number_format = '0.00'
        sheet['K1'] = ('Кол-во «раскрытых» счетов эскроу7\n'
                       '(с 01.08.2026 будет публиковаться по "раскрытым" счетам эскроу за месяц)')

    from dataclasses import replace
    src = replace(_write(tmp_path / '01072026.xlsx', prepare), issue='2026-07-01', day=date(2026, 7, 1))
    rows = {r['metric']: r for r in original_rows(src, SimpleNamespace(warn=lambda _: None))
            if r['subject'] == 'Центральный федеральный округ'}
    assert rows['weighted_rate_federal_district_percent']['value'] == Decimal('4.675')
    assert rows['average_rate_federal_district_percent']['value'] == Decimal('4.675')
    assert rows['revealed_escrow_accounts_count']['period_kind'] == 'as_of'


def test_real_extractor_rejects_duplicate_and_date_conflicts_before_layout_isolation(tmp_path):
    def duplicate(sheet):
        sheet['M1'] = sheet['C1'].value
        sheet['M2'] = 908

    def misdate(sheet):
        sheet.insert_rows(1)
        sheet['A1'] = 'По состоянию на 01.07.2026'

    with closing(Matrix(tmp_path, 'ru-macro', _CLOSE, 'test', lambda: None)) as matrix:
        with pytest.raises(StratboxValueError) as problem:
            matrix.ingest((_write(tmp_path / 'dup.xlsx', duplicate),), extract, isolate_layouts=True)
        assert problem.value.context['condition'] == 'indicator_duplicate'
        with pytest.raises(StratboxValueError, match='cbr.issue_input_conflict'):
            matrix.ingest((_write(tmp_path / 'date.xlsx', misdate),), extract, isolate_layouts=True)
        with pytest.raises(StratboxValueError, match='cbr.issue_input_conflict'):
            matrix.ingest((_write(tmp_path / '01072026.xlsx', lambda sheet: None),), extract, isolate_layouts=True)
        assert not matrix.rejected
    _, tables, _ = source(publication(extra=False))
    with pytest.raises(StratboxValueError, match='cbr.issue_input_conflict'):
        interpret({'tables': tables}, ESCROW_TABLE, context(as_of='2026-09-01'))


def test_ragged_modern_html_is_one_rejected_layout(tmp_path):
    with closing(load_workbook(BytesIO(project_finance_workbook()))) as book:
        headings = ''.join(f'<th>{c.value}</th>' for c in book.active[1])
    path = tmp_path / '01072026.html'
    path.write_text(f'<table><tr>{headings}</tr><tr><td>Итого</td><td></td><td>5</td></tr></table>')
    bad = Source(ESCROW, '', 'originals', path.name, '2026-07-01', path, date(2026, 7, 1))
    good = _write(tmp_path / '01082026.xlsx', lambda sheet: None)
    with closing(Matrix(tmp_path, 'ru-macro', _CLOSE, 'test', lambda: None)) as matrix:
        matrix.ingest((bad, good), extract, isolate_layouts=True)
        assert matrix.sources == [good] and len(matrix.rejected) == 1
        assert matrix.rejected[0]['condition'] in {'rows_missing', 'unexpected_row', 'columns_short'}


@pytest.mark.parametrize('blank', [True, False])
def test_strict_book_requires_numbers_in_selected_cells_of_every_issue(tmp_path, blank):
    with DataSpace.open(tmp_path, mode='offline') as space:
        folder = space.incoming(ESCROW)
        (folder / '01062022.xlsx').write_bytes(_ten_measure_publication())
        with closing(load_workbook(BytesIO(_ten_measure_publication()))) as book:
            if blank:
                for cell in book.active[3][2:]:
                    cell.value = None
                book.active['C3'] = '—'
            else:
                book.active.delete_cols(8, 5)
            book.save(folder / '01072022.xlsx')
        options = dict(issues=('2022-06-01', '2022-07-01'), regions_mode='custom',
                       custom_regions=('Example region',))
        failed = space.run('escrow_history', allow_partial=False, **options)
        assert failed.outcome == 'failed' and not failed.downloads()
        details = failed.manifest['metrics']['selected_coverage']
        assert not details['2022-06-01']['missing_examples']
        july = details['2022-07-01']['metrics']
        assert july['revealed_escrow_accounts_count']['missing'] == 1
        if blank:
            assert july['active_credit_contracts_count']['statuses'] == {'dash': 1}
        partial = space.run('escrow_history', allow_partial=True, **options)
        assert partial.outcome == 'partial'
        assert partial.manifest['metrics']['history_coverage'] == 'partial'


def test_shared_html_refresh_reinterprets_obsolete_grid_and_keeps_snapshot(tmp_path):
    headers = ('№', 'Субъект Российской Федерации/федеральный округ',
               'Кол-во кредитных договоров', 'Сумма кредитных договоров, млн руб.',
               'Кол-во счетов эскроу', 'Остатки средств на счетах эскроу, млн руб.',
               'Средняя ставка по кредитным договорам по федеральному округу, %',
               'Кол-во «раскрытых» счетов эскроу', 'Сумма средств, перечисленных с «раскрытых» счетов эскроу, млн руб.')
    headings = ''.join(f'<th>{v}</th>' for v in headers)
    values = ''.join(f'<td>{v}</td>' for v in (1912, 1922562.8, 215806, 730492.3, 5.21, 20352, 46137.3))
    rows = ''.join(f'<tr><td>{label}</td><td>{name}</td>{values}</tr>'
                   for label, name in [('Центральный ФО', ''), (1, 'г. Москва'), ('Итого', '')])
    html = f'<html><body><table><tr>{headings}</tr>{rows}</table></body></html>'
    issue, cutoff = '2020-10-01', date(2020, 10, 1)
    with DataSpace.open(tmp_path, mode='offline') as space:
        (space.incoming(ESCROW) / '01102020.html').write_text(html)
        refreshed = space.run('scenario.series.refresh', target=ESCROW, issue=issue)
        original, = refreshed.original_refs
        current, = refreshed.records_refs
        assert current.metadata['escrow_method']
        assert sources(space, (ESCROW,), cutoff, None)[0] == (current,)
        history = space.run('escrow_history', issues=(issue,), allow_partial=False)
        assert history.outcome == 'succeeded'
        assert history.manifest['metrics']['sources'][0]['indicators_not_observed'] == []
        assert 'escrow_accounts_count' in history.manifest['metrics']['sources'][0]['indicators_not_applicable']
        bad_csv = space.read(current).replace(b'historical_escrow_accounts_count', b'escrow_accounts_count')
        obsolete, = space.capture(ESCROW, issue, bad_csv, role='records', filename='table.csv',
                                  parent=original, metadata={'schema': 'source-observations.v1'}, basis='earlier')
        snapshot = space.store.snapshot([obsolete], metadata={})
        selected, materials = sources(space, (ESCROW,), cutoff, None)
        assert selected == (original,)
        with closing(Matrix(tmp_path, 'ru-macro', date(2020, 9, 30), 'test', lambda: None)) as matrix:
            matrix.ingest(materials, extract, isolate_layouts=True)
            assert not matrix.facts('project_finance.escrow_accounts_count', 'sb-ru:ru@source-declared')
        assert space.read(obsolete) == bad_csv
        with pytest.raises(ValueError, match='Pinned escrow'):
            sources(space, (ESCROW,), cutoff, snapshot)


def test_strict_book_accepts_only_the_measures_applicable_to_the_date(tmp_path):
    with DataSpace.open(tmp_path, mode='offline') as space:
        with closing(load_workbook(BytesIO(_ten_measure_publication()))) as book:
            # Weighted rate, funded count and debt were all absent in June 2022.
            for index in (9, 7, 5):
                book.active.delete_cols(index)
            book.save(space.incoming(ESCROW) / '01062022.xlsx')
        report = space.run('escrow_history', issues=('2022-06-01',), allow_partial=False)
        assert report.outcome == 'succeeded'
        metrics = report.manifest['metrics']
        assert len(metrics['applicable_indicators']) == 7
        assert metrics['sources'][0]['indicators_not_observed'] == []
        assert len(metrics['sources'][0]['indicators_not_applicable']) == 3


def test_unknown_qualifier_requires_review_and_is_never_an_open_account_total(tmp_path):
    def change(sheet):
        sheet['F1'] = 'Кол-во счетов эскроу (отдельный вид)'
        sheet['K1'] = 'Кол-во «раскрытых» счетов эскроу (за квартал)'

    src = _write(tmp_path / '01082026.xlsx', change)
    messages = []
    observed = {r['metric'] for r in original_rows(src, SimpleNamespace(warn=messages.append))}
    assert 'escrow_accounts_count' not in observed
    assert 'revealed_escrow_accounts_count' not in observed
    assert sum('unmapped_header' in msg for msg in messages) == 2


def test_suppressed_regional_debt_requires_a_published_count_under_ten(tmp_path):
    from stratbox.domains.russia.cbr.methods.tables.project_finance.coverage import coverage, observations

    for count, expected in ((9, 'withheld'), (10, 'blank'), (None, 'blank')):
        def change(sheet):
            sheet['C3'] = count
            sheet['E3'] = None

        src = _write(tmp_path / '01082026.xlsx', change)
        values = tuple(original_rows(src, SimpleNamespace(warn=lambda _: None)))
        summary, _, _ = coverage(observations(values), (str(_AUGUST),), ('Белгородская область',))
        debt = summary[str(_AUGUST)]['metrics']['debt_mln_rub']
        assert debt['statuses'] == {expected: 1}
        assert debt['missing'] == (expected == 'blank')
