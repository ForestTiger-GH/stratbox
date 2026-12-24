"""Production graph, native intervals, independent Excel readback and publication refusal."""
from datetime import date
import csv
from io import BytesIO, StringIO
import json

import pytest
from openpyxl import load_workbook

from stratbox.actions.cascades.marts.build import DEFINITION
from stratbox.actions.products.economic_marts.national import BOOK, BY_KEY, TARGET, _REQUIRED, project, render
from stratbox.actions.products.economic_marts.snapshot import WIDE, pack, unpack, validate
from stratbox.actions.products.regional_mart.contracts import BOOK_NAMES
from stratbox.actions.products.regional_mart.periods.catalog import calendar
from stratbox.sdk.economic_marts import build_marts, pin_records, publish_marts

END = date(2026, 11, 30)
Q1 = ('quarterly', '2026-01-01', '2026-03-31')
VALUES = [
    ('retail', *Q1, '15347.8'),
    ('investment', *Q1, '6634.6'),
    ('wages', *Q1, '106979'),
    ('retail', 'monthly', '2026-01-01', '2026-01-31', '4912.1'),
    ('retail', 'monthly', '2026-02-01', '2026-02-28', '4844.4'),
    ('retail', 'monthly', '2026-03-01', '2026-03-31', '5591.4'),
]


def _item(issue, values):
    buf = StringIO()
    writer = csv.DictWriter(buf, fieldnames=sorted(_REQUIRED))
    writer.writeheader()
    for i, (metric, role, start, end, value) in enumerate(values):
        param = BY_KEY[metric + '.absolute']
        writer.writerow(dict(source_id=TARGET, issue_id=issue, metric=param.key, subject='RU',
            subject_namespace='iso3166-1', frequency=role, period_kind='interval', period_start=start,
            period_end=end, basis='absolute', perimeter='russia_publisher_scope', unit='RUB',
            scale=str(param.divisor), value=str(value), value_status='reported', evidence_ref=f'R{i}C3'))
    return dict(target=TARGET, issue=issue, data=buf.getvalue().encode())


def test_independent_national_readback_and_revision():
    latest = _item('2026-08', VALUES)
    prior = _item('2026-07', [('retail', *Q1, '15347.7')])
    books, audit = render([latest, prior], END, lambda: None)
    assert audit['totals']['superseded'] == 1
    assert audit['coverage']['monthly']['investment.absolute']['required'] == 0
    book = load_workbook(BytesIO(books[BOOK]))
    try:
        assert book.sheetnames == ['Оглавление', 'Месячные', 'Квартальные', 'Годовые']
        home, month, quarter, year = book.worksheets
        assert all(not c.alignment.wrap_text and not c.alignment.shrink_to_fit
                   for tab in book for cells in tab for c in cells if isinstance(c.value, str))
        assert home.freeze_panes == 'A7' and home['E6'].value == 'Последняя дата'
        assert home['C20'].value.date() == date(2026, 3, 31) and home['C20'].is_date
        assert home['E20'].value == home['E4'].value == home['C20'].value
        assert home['D20'].value == 'Нет данных' and home['E5'].value == '—'
        assert home['A3'].hyperlink.location == "'Месячные'!B1"
        for sheet in (month, quarter, year):
            assert sheet.freeze_panes == 'E7' and sheet.max_row == home.max_row == 41
            assert sheet['B1'].value == 'В ОГЛАВЛЕНИЕ' and sheet['B1'].fill.fgColor.rgb.endswith('FFEA00')
            assert sheet['B1'].hyperlink.location == "'Оглавление'!A1"
            assert sheet['B6'].value == 'Показатель' and sheet.column_dimensions['A'].hidden
            assert all(cell.value is None for cell in (*sheet['A'], *sheet[2]))
            assert [sheet.row_dimensions[i].height for i in range(1, 7)] == [36] + [18] * 5
            assert sheet.row_dimensions[8].height == 16.5
            assert sheet['B8'].font.sz == 10
            assert sheet['B1'].font.sz == 11
            assert sheet['B3'].font.sz == 14
            for row in range(7, home.max_row + 1):
                assert sheet.cell(row, 2).value == home.cell(row, 1).value
                assert not sheet.row_dimensions[row].hidden
                if row in (7, 15, 19, 38):
                    assert home.row_dimensions[row].collapsed
                    assert sheet.cell(row, 2).fill.fgColor.rgb.endswith('087454')
                    continue
                assert home.row_dimensions[row].hidden and sheet.row_dimensions[row].outlineLevel == 1
                assert sheet.cell(row, 3).value == 'Росстат' and not sheet.cell(row, 3).hyperlink
                assert sheet.cell(row, 4).value == month.cell(row, 4).value
                jump = home.cell(row, book.index(sheet) + 1).hyperlink
                assert jump.location == f"'{sheet.title}'!B{row}"
        assert [s.max_column for s in (month, quarter, year)] == [88, 32, 11]
        assert all(cell.value is None for cell in month[8][4:])
        col = next(cell.column for cell in quarter[6][4:] if cell.value.date() == date(2026, 3, 31))
        assert [quarter.cell(row, col).value for row in (8, 20, 39)] == [6634.6, 15347.8, 106979]
        assert quarter.cell(20, col).number_format == '#,##0;[Red](#,##0);0'
    finally:
        book.close()


@pytest.mark.parametrize('bad', [
    VALUES[:1] * 2, [('investment', 'monthly', '2026-01-01', '2026-01-31', 1)],
    [('retail', *Q1, 'NaN')], [('retail', 'quarterly', '2026-02-01', '2026-03-31', 0)],
])
def test_bad_keys_cannot_be_published(bad):
    with pytest.raises(ValueError):
        project([_item('2026-08', bad)], calendar(END), lambda: None)


def test_registered_cascade_offline_and_atomic(tmp_path):
    root = tmp_path / 'records'
    root.mkdir()
    (root / 'kep.csv').write_bytes(_item('2026-08', VALUES)['data'])
    (root / 'sme.csv').write_text('region_code,region_name,total,ul_total,ip_total,ul_micro,ul_small,ul_medium,'
        'ip_micro,ip_small,ip_medium\n31,Белгородская область,6,,,1,1,1,1,1,1\n', encoding='utf-8')
    (root / 'legal.csv').write_text('region_code,region_name,le_not_ceased__all,le_bankruptcy_proceedings__all,'
        'le_ceased_bankruptcy_liquidation__all,le_not_ceased__commercial\n'
        ',Российская Федерация,500,,0,401\n', encoding='utf-8')
    entries = [dict(target=TARGET, path='kep.csv', issue='2026-08', available_on='2026-09-10'),
               dict(target='fns.1yur', path='legal.csv', issue='2020-01-01', available_on='2020-01-01', schema=WIDE),
               dict(target='fns.sme', path='sme.csv', issue='2025-12-10', available_on='2025-12-11', schema=WIDE)]
    with pytest.raises(ValueError, match='cut'):
        pin_records(root, entries, through='2026-06', as_of='2026-08-31')
    records = pin_records(root, entries, through='2026-11', as_of='2026-12-23')
    assert validate(unpack(pack(records))) == validate(records)
    assert len(DEFINITION.body.steps) == 2
    assert [s.step_id for s in DEFINITION.body.steps] == ['regional', 'macro']
    result = build_marts(records)
    assert result['macro']['snapshot'] == result['regional']['snapshot']
    audit = json.loads(result['macro']['audit'])
    assert [r['key'] for r in audit['layout'] if r['origin'] == 'country'] == [
        'fns.1yur.all.not_ceased', 'fns.1yur.all.ceased_bankruptcy_liquidation']
    counter = audit['coverage']['monthly']['fns.1yur.all.ceased_bankruptcy_liquidation']
    assert counter['latest'] == '2019-12-31' and counter['zeros'] == 1
    assert build_marts(records, scenario='macro')['macro']['workbooks'] == result['macro']['workbooks']
    assert json.loads(result['regional']['audit'])['totals']['values'] > 0
    assert result['regional']['evidence']['gaps.jsonl.gz']
    destination = tmp_path / 'wiki' / 'edition'
    with pytest.raises(ValueError, match='Incomplete'):
        publish_marts(result, destination)
    assert not destination.exists()
    installed = publish_marts(result, destination, allow_partial=True)
    assert {p.name for p in installed} == {BOOK, *BOOK_NAMES.values()}
    with pytest.raises(ValueError):
        publish_marts(result, destination, allow_partial=True)
    result['regional']['evidence']['gaps.jsonl.gz'] += b'changed'
    with pytest.raises(ValueError, match='evidence'):
        publish_marts(result, destination.parent / 'changed', allow_partial=True)
    assert {p.name for p in root.iterdir()} == {'sme.csv', 'kep.csv', 'legal.csv'}
    records['tables'][0]['data'] += b'changed'
    with pytest.raises(ValueError, match='digest'):
        build_marts(records)


def test_old_population_csv_cannot_be_used_as_current(tmp_path):
    root = tmp_path / 'records'
    root.mkdir()
    name = '2024-01-01_POPULATION.csv'
    (root / name).write_bytes(b'publication_channel,publication_id,asset_id,issue_id,layout_id\n')
    entry = dict(target='rosstat.population_municipalities', path=name, issue='2024',
                 schema='rosstat.population.regions.compact', available_on='2024-12-01')
    with pytest.raises(ValueError, match='population.rebuild_required'):
        pin_records(root, [entry], through='2024-12', as_of='2025-01-01')


def test_transport_rejects_trailing_truncated_or_oversized_data():
    import zlib
    from stratbox.actions.products.economic_marts.snapshot import payload

    csv = b'col\n' * 100000
    body = zlib.compress(csv)
    assert payload(dict(data=body, zlib_size=len(csv))) == csv
    for data, size in ((body[:-1], len(csv)), (body + b'x', len(csv)), (body, len(csv) - 1)):
        with pytest.raises(ValueError):
            payload(dict(data=data, zlib_size=size))


def test_percentage_levels_and_zero_dates_use_numeric_cells_without_percent_scaling():
    row = _item('2026-08', [('retail', *Q1, '100.237')])
    record = next(csv.DictReader(StringIO(row['data'].decode())))
    record.update(metric='retail.year_on_year_index', basis='year_on_year_index', unit='percent', scale='1')
    stream = StringIO()
    writer = csv.DictWriter(stream, fieldnames=record)
    writer.writeheader()
    writer.writerow(record)
    writer.writerow(dict(record, period_start='2026-04-01', period_end='2026-06-30', value='0'))
    row['data'] = stream.getvalue().encode()
    books, audit = render([row], END, lambda: None)
    book = load_workbook(BytesIO(books[BOOK]))
    try:
        index, _, data, _ = book.worksheets
        line = next(i for i in range(7, data.max_row + 1) if data.cell(i, 2).value == BY_KEY[record['metric']].title)
        col = next(cell.column for cell in data[6][4:] if cell.value.date() == date(2026, 3, 31))
        assert data.cell(line, col).value == 100.237
        assert data.cell(line, col).number_format == '#,##0.0;[Red](#,##0.0);0.0'
        assert data.cell(line, col+1).value == 0
        assert index.cell(line, 3).value.date() == date(2026, 6, 30)
        assert audit['coverage']['quarterly'][record['metric']]['latest'] == '2026-06-30'
    finally:
        book.close()
