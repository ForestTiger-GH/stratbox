"""Round-trip regional calendar subsets, sparse values, links and bounded carriers."""

from datetime import date, datetime
from decimal import Decimal
from io import BytesIO
from types import SimpleNamespace
from zipfile import ZipFile

from openpyxl import load_workbook
import pytest

from stratbox.actions.products.regional_mart.periods.catalog import calendar, sheets_for
from stratbox.actions.products.regional_mart.contracts import TOC
from stratbox.actions.products.regional_mart.periods import workbooks
from stratbox.shared.reference.geography.regional import ROWS


def _checkpoint():
    pass


def _matrix():
    axes = calendar(date(2020, 12, 31))
    first, last = sheets_for()[0], sheets_for()[-1]
    coverage = {'required': len(ROWS) * 13, 'satisfied': 0, 'observed': 0,
                'missing': len(ROWS) * 13, 'source_date': '', 'calculated': 0, 'latest': ''}
    values = dict(zip((axes['monthly'][i] for i in (0, 2, 3, 12)),
                      (Decimal(0), Decimal('12.375'), Decimal('0.000001'), Decimal('189432.08'))))

    def cells(metric, row, dates, role):
        if (metric, row) == (first.metric_id, ROWS[0].row_id):
            return tuple(values.get(day) for day in dates)
        return (None,) * len(dates)

    def facts(metric, row):
        return values if (metric, row) == (first.metric_id, ROWS[0].row_id) else {}

    return SimpleNamespace(axes=axes, territories=ROWS, sheets=(first, last), profile='ru-core',
        plans={role: (first, last) for role in axes}, facts=facts,
        snapshot_id='fixture-2020', warnings=('=2+3',), values=cells,
        coverage={role: {first.metric_id: dict(coverage, satisfied=4, observed=3, calculated=1,
                                               missing=3, latest='2020-12-31'),
                         last.metric_id: coverage} for role in axes})


def test_regional_books_share_calendar_projections_navigation_and_sparse_values():
    matrix = _matrix()
    first, last = matrix.sheets
    for role, dates in matrix.axes.items():
        body = workbooks.render(matrix, role, checkpoint=_checkpoint)
        book = load_workbook(BytesIO(body))
        try:
            assert book.sheetnames == [TOC, first.name, last.name]
            home = book[TOC]
            assert all(not c.alignment.wrap_text and not c.alignment.shrink_to_fit
                       for tab in book for cells in tab for c in cells if isinstance(c.value, str))
            assert home['A9'].hyperlink.location == f"'{first.name}'!B1"
            assert home['A9'].value == first.title
            assert home['C9'].value == first.source and not home['C9'].hyperlink
            assert home['D9'].hyperlink.target == first.report
            assert home['G9'].value == 3 and home['F9'].value.startswith('4 /')
            assert home['E9'].value == datetime(2020, 12, 31) and home['E11'].value == '—'
            assert home['A4'].value == 'Как читать' and not home['A4'].hyperlink
            assert home['A10'].value.startswith('МСП · ') and home['D7'].value == 'Источник'
            assert home['D9'].value == 'Открыть источник'
            assert home['E7'].value == 'Последняя дата' and not home.sheet_properties.outlinePr.summaryBelow
            assert home.row_dimensions[8].collapsed and home.row_dimensions[9].hidden
            assert home.row_dimensions[9].outlineLevel == 1 and home.row_dimensions[11].hidden
            assert book[last.name].sheet_properties.tabColor.rgb.endswith('075940')
            for spec in matrix.sheets:
                sheet = book[spec.name]
                assert sheet['B1'].hyperlink.location == f"'{TOC}'!A1"
                assert sheet['B1'].value == 'В ОГЛАВЛЕНИЕ' and sheet['B1'].fill.fgColor.rgb.endswith('FFEA00')
                assert sheet.freeze_panes == 'C7' and sheet.column_dimensions['A'].hidden
                assert all(cell.value is None for cell in (*sheet['A'], *sheet[2]))
                assert [sheet.row_dimensions[i].height for i in range(1, 7)] == [36] + [18] * 5
                assert sheet.row_dimensions[7].height == 16.5
                assert sheet['B7'].font.sz == 10
                assert sheet['B1'].font.sz == 11
                assert sheet['C3'].font.sz == 14 and sheet['B6'].value == 'Территория'
                assert [sheet['C3'].value, sheet['C4'].value] == [spec.title, spec.unit]
                assert [c.value.date() for c in sheet[6][2:2+len(dates)]] == list(dates)
                assert all(c.number_format == 'dd.mm.yyyy' for c in sheet[6][2:2+len(dates)])
                assert [r[0] for r in sheet.iter_rows(min_row=7, min_col=2, max_col=2, values_only=True)] == [
                    r.display_ru for r in ROWS]
            assert book[first.name]['C7'].value == 0
            assert book[last.name]['C7'].value is None
            assert book[first.name].cell(7, len(dates) + 2).value == 189.43208
            if role == 'monthly':
                assert book[first.name]['D7'].value is None
                assert book[first.name]['E7'].value == 0.012375
                assert book[first.name]['F7'].value == 1e-9
                assert book[first.name]['C4'].value == 'млрд руб.'
                assert book[first.name]['F7'].number_format == '#,##0;[Red](#,##0);0'
        finally:
            book.close()


@pytest.mark.parametrize(('path', 'before', 'after'), (
    ('xl/worksheets/sheet2.xml', b'<v>0</v>', b'<v>7</v>'),
    ('xl/worksheets/sheet2.xml', b'<v>0</v>', b'<f>1-1</f><v>0</v>'),
    ('xl/worksheets/sheet1.xml', b'!B1"', b'!A1"'),
    ('xl/worksheets/sheet2.xml', b'topLeftCell="C7"', b'topLeftCell="D9"'),
    ('xl/drawings/_rels/drawing1.xml.rels', b'!A1', b'!B1'),
    ('xl/drawings/drawing1.xml', b'<xdr:col>1', b'<xdr:col>0'),
    ('xl/drawings/drawing1.xml', b'FFEA00', b'FFFF00'),
    ('xl/worksheets/sheet1.xml', b'outlineLevel="1"', b'outlineLevel="0"'),
    ('xl/worksheets/sheet2.xml', b'ht="18"', b'ht="36"'),
    ('xl/styles.xml', b'<alignment ', b'<alignment wrapText="1" '),
    ('xl/styles.xml', b'<alignment ', b'<alignment shrinkToFit="1" '),
    ('xl/worksheets/sheet2.xml', b'ht="36"', b'ht="35.25"'),
    ('xl/worksheets/sheet2.xml', b'hidden="1"', b'hidden="0"'),
    ('xl/styles.xml', b'#,##0;[Red]', b'#,##0.0;[Red]'),
    ('xl/worksheets/_rels/sheet1.xml.rels', b'www.cbr.ru', b'example.net'),
    ('xl/styles.xml', b'dd.mm.yyyy', b'mm/dd/yyyy'),
    ('xl/workbook.xml', b'sheetId="2"', b'state="hidden" sheetId="2"'),
    ('xl/_rels/workbook.xml.rels', b'worksheets/sheet2.xml', b'worksheets/sheet3.xml'),
))
def test_regional_verifier_rejects_changed_payloads(path, before, after):
    matrix = _matrix()
    original = workbooks.render(matrix, 'monthly', checkpoint=_checkpoint)
    target = BytesIO()
    with ZipFile(BytesIO(original)) as book, ZipFile(target, 'w') as changed:
        for name in book.namelist():
            body = book.read(name)
            if name == path:
                assert before in body
                body = body.replace(before, after, 1)
            changed.writestr(name, body)
    with pytest.raises(ValueError):
        workbooks.verify(matrix, 'monthly', target.getvalue(), checkpoint=_checkpoint)


def test_regional_workbook_budget_follows_profile_and_bounds_both_sizes(monkeypatch):
    matrix = _matrix()
    matrix.plans['annual'] = sheets_for(role='annual')[:17]
    item = next(iter(matrix.coverage['annual'].values()))
    matrix.coverage['annual'] = {spec.metric_id: item for spec in matrix.plans['annual']}
    original = workbooks.render(matrix, 'annual', checkpoint=_checkpoint)
    with ZipFile(BytesIO(original)) as book:
        assert len(book.infolist()) > 24
    changed = BytesIO(original)
    with ZipFile(changed, 'a') as book:
        book.writestr('extra.xml', b'')
    with pytest.raises(ValueError, match='members'):
        workbooks.verify(matrix, 'annual', changed.getvalue(), checkpoint=_checkpoint)
    monkeypatch.setattr(workbooks, '_MAX_EXPANDED', 100)
    with pytest.raises(ValueError, match='Expanded'):
        workbooks.verify(matrix, 'annual', original, checkpoint=_checkpoint)
    monkeypatch.setattr(workbooks, '_MAX_BOOK', len(original) - 1)
    with pytest.raises(ValueError, match='compressed'):
        workbooks.verify(matrix, 'annual', original, checkpoint=_checkpoint)


@pytest.mark.parametrize('invalid', [True, '1', Decimal('NaN'), Decimal('Infinity'), Decimal('1e-500')])
def test_regional_projection_never_substitutes_text_or_zero_for_bad_numeric_input(invalid):
    matrix = _matrix()
    matrix.values = lambda metric, row, dates, role: (invalid,) * len(dates)
    with pytest.raises(ValueError, match='numeric projection|Excel number'):
        workbooks.render(matrix, 'annual', checkpoint=_checkpoint)


def test_regional_invalid_axis_and_bounded_warnings():
    matrix = _matrix()
    matrix.axes['annual'] = ()
    with pytest.raises(ValueError, match='calendar'):
        workbooks.render(matrix, 'annual', checkpoint=_checkpoint)
    matrix = _matrix()
    matrix.warnings = tuple(f'Issue #{i}' for i in range(60))
    data = workbooks.render(matrix, 'annual', checkpoint=_checkpoint)
    book = load_workbook(BytesIO(data))
    try:
        assert book[matrix.sheets[0].name]['D6'].value == datetime(2020, 12, 31)
        assert not any('Issue #' in str(cell.value) for row in book[TOC] for cell in row)
        assert book[TOC].max_row == 11
    finally:
        book.close()


def test_output_quantities_are_domain_owned_and_converted_exactly_once():
    from dataclasses import replace

    for role in ('monthly', 'quarterly', 'annual'):
        plan = sheets_for(role=role)
        money = [s for s in plan if s.native_unit == 'RUB']
        assert len(money) == 68
        assert all((s.unit, s.native_scale, s.output_scale) == ('млрд руб.', 10**6, 10**9) for s in money)
        for spec in plan:
            value = Decimal('100.237')
            wanted = Decimal('0.100237') if spec in money else value
            assert workbooks._project(value, spec, False) == workbooks._project(value, spec, True) == wanted
            assert workbooks._project(None, spec, False) is None
            assert workbooks._project(0, spec, False) == 0
    aligned = replace(money[0], native_scale=10**9)
    assert workbooks._project(Decimal('-3.51'), aligned, False) == Decimal('-3.51')
    with pytest.raises(ValueError, match='display unit'):
        replace(aligned, native_unit='USD')
    with pytest.raises(ValueError, match='display unit'):
        replace(aligned, output_scale=10**6)
    with pytest.raises(ValueError, match='display unit'):
        replace(aligned, unit='млн руб.')


def test_row_height_accepts_only_exact_points_or_the_nearest_pixel():
    from stratbox.actions.products.excel_checks import _height_matches

    for height, accepted, rejected in ((34, '33.75', '34.5'), (29, '29.25', '28.5'), (36, '36', '35.25')):
        assert _height_matches(height, str(height)) and _height_matches(height, accepted)
        assert not _height_matches(height, rejected)
