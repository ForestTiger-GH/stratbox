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
            assert home['A9'].hyperlink.location == f"'{first.name}'!A1"
            assert home['D9'].value == datetime(2020, 12, 31)
            assert [home[key].value for key in ('E9', 'F9', 'G9')] == [3, 1, 3]
            assert home['B14'].value == '=2+3' and home['B14'].data_type == 's'
            assert home['A4'].hyperlink.location == f"'{TOC}'!A10"
            assert home['A10'].value == 'Малое и среднее предпринимательство'
            assert book[last.name].sheet_properties.tabColor.rgb.endswith('75499E')
            for spec in matrix.sheets:
                sheet = book[spec.name]
                assert sheet['A1'].hyperlink.location == f"'{TOC}'!A1"
                assert sheet.freeze_panes == 'C9'
                assert [sheet[f'B{i}'].value for i in (2, 3, 4)] == [spec.title, spec.unit, spec.source]
                assert [c.value.date() for c in sheet[8][2:]] == list(dates)
                assert all(c.number_format == 'dd.mm.yyyy' for c in sheet[8][2:])
                assert list(sheet.iter_rows(min_row=9, max_col=2, values_only=True)) == [
                    (r.row_id, r.display_ru) for r in ROWS]
            assert book[first.name]['C9'].value == 0
            assert book[last.name]['C9'].value is None
            assert book[first.name].cell(9, len(dates) + 2).value == 189432.08
            if role == 'monthly':
                assert book[first.name]['D9'].value is None
                assert book[first.name]['E9'].value == 12.375
        finally:
            book.close()


@pytest.mark.parametrize(('path', 'before', 'after'), (
    ('xl/worksheets/sheet2.xml', b'<v>0</v>', b'<v>7</v>'),
    ('xl/worksheets/sheet2.xml', b'<v>0</v>', b'<f>1-1</f><v>0</v>'),
    ('xl/worksheets/sheet1.xml', b'!A1"', b'!B1"'),
    ('xl/worksheets/sheet2.xml', b'topLeftCell="C9"', b'topLeftCell="D9"'),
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
        assert book[matrix.sheets[0].name].max_column == 4
        assert book[TOC]['B63'].value == 'Issue #49'
        assert book[TOC].max_row == 63
    finally:
        book.close()
