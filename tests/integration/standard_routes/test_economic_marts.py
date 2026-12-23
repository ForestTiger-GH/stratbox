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
        assert book.sheetnames == ['Содержание', 'Месячные', 'Квартальные', 'Годовые']
        home, month, quarter, year = book.worksheets
        for sheet in (month, quarter, year):
            assert sheet.freeze_panes == 'D7' and sheet.max_row == 37
            assert sheet['A1'].value == 'ГЛАВНАЯ' and sheet['A1'].fill.fgColor.rgb.endswith('FFEA00')
            assert sheet['A1'].hyperlink.location == "'Содержание'!A1"
            assert sheet['A6'].value == 'Показатель'
            entries = [r for r in range(3, home.max_row + 1) if home.cell(r, 2).hyperlink]
            assert len(entries) == 31
            for row, entry in enumerate(entries, 7):
                assert sheet.cell(row, 1).value == home.cell(entry, 1).value
                assert sheet.cell(row, 2).value == 'Росстат' and not sheet.cell(row, 2).hyperlink
                assert sheet.cell(row, 3).value == month.cell(row, 3).value
                jump = home.cell(entry, book.index(sheet) + 1).hyperlink
                assert jump.location == f"'{sheet.title}'!A{row}"
        assert [s.max_column for s in (month, quarter, year)] == [87, 31, 10]
        assert all(cell.value is None for cell in month[7][3:])
        col = next(cell.column for cell in quarter[6][3:] if cell.value.date() == date(2026, 3, 31))
        assert [quarter.cell(row, col).value for row in (7, 17, 35)] == [6634.6, 15347.8, 106979]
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
    entries = [dict(target=TARGET, path='kep.csv', issue='2026-08', available_on='2026-09-10'),
               dict(target='fns.sme', path='sme.csv', issue='2025-12-10', available_on='2025-12-11', schema=WIDE)]
    with pytest.raises(ValueError, match='cut'):
        pin_records(root, entries, through='2026-06', as_of='2026-08-31')
    records = pin_records(root, entries, through='2026-11', as_of='2026-12-23')
    assert validate(unpack(pack(records))) == validate(records)
    assert len(DEFINITION.body.steps) == 2
    assert [s.step_id for s in DEFINITION.body.steps] == ['macro', 'regional']
    result = build_marts(records)
    assert result['macro']['snapshot'] == result['regional']['snapshot']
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
    assert {p.name for p in root.iterdir()} == {'sme.csv', 'kep.csv'}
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
