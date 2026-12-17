"""Financial source qualification, period arithmetic and documented statistical territories."""
from contextlib import closing
from datetime import date
from io import BytesIO

from openpyxl import Workbook
import pytest

from stratbox.actions.products.regional_mart.assembly import assemble
from stratbox.actions.products.regional_mart.catalog import CORP
from stratbox.actions.products.regional_mart.evidence import Matrix, Source
from stratbox.sdk import DataSpace
from stratbox.sdk._regional_inputs import sources


_ISSUANCE = CORP + 'corp_new_loans_subj'
_ORG = 'cbr.funding.funds_org'
_AMOUNT = 'credit.corp.issued.total'
_YTD = 'Объем кредитов с начала года, нарастающим итогом, млн руб.'
_RF = 'sb-ru:ru@source-declared'
_Q1 = date(2020, 3, 31)
_FEB = date(2020, 2, 29)
_JAN = date(2020, 1, 31)


def _book(header, axis, rows):
    stream = BytesIO()
    book = Workbook()
    sheet = book.active
    sheet.title = 'Итого'
    sheet.append([header])
    sheet.append(['Территория', *axis])
    for row in rows:
        sheet.append(row)
    book.save(stream)
    book.close()
    return stream.getvalue()


def _input(path, data, target=_ISSUANCE, *, records=False):
    path.write_bytes(data)
    return Source(target, 'source-observations.v1' if records else '',
                  'records' if records else 'originals', path.name, 'rolling', path)


def _matrix(path):
    path.mkdir(exist_ok=True)
    return closing(Matrix(path, 'ru-core', date(2026, 11, 30), 'trial', lambda: None))


def _flows(header=_YTD, february=20):
    return _book(header, ['Декабрь 2019', 'Январь 2020', 'Февраль 2020', 'Март 2020'],
                 [['Российская Федерация', 100, 10, february, 30]])


@pytest.mark.parametrize(('header', 'february', 'months', 'total'), [
    (_YTD, 20, (10, 10, 10), 30),
    (_YTD, None, (10, None, None), None),
    (_YTD, 0, (10, None, 30), None),
    ('Объем кредитов, млн руб.', 20, (10, 20, 30), 60),
    ('Объем кредитов, млн руб.', 0, (10, 0, 30), 40),
])
def test_finance_basis_precedes_monthly_and_quarterly_projection(tmp_path, header, february, months, total):
    source = _input(tmp_path / 'amount.xlsx', _flows(header, february))
    with _matrix(tmp_path) as matrix:
        assemble(matrix, [source])
        assert matrix.values(_AMOUNT, _RF, (_JAN, _FEB, _Q1), 'monthly') == months
        assert matrix.facts(_AMOUNT, _RF, 'quarterly')[_Q1] == total
        rule, = matrix.qualifications
        assert rule['header'].startswith(header) and rule['scale'] == 1_000_000
        assert rule['reset'] == ('01-01' if header == _YTD else None)


@pytest.mark.parametrize('bad', [
    'Количество кредитов (шт.)', 'Объем кредитов, в млрд ₽', 'Объем кредитов',
    'Объем кредитов, млн руб. нарастающим итогом', 'Объем кредитов с начала квартала, млн руб.',
    'Объем кредитов с начала года и за месяц, млн руб.', 'Задолженность, млн руб.',
])
def test_unknown_or_contradictory_measurements_cannot_enter_issued_amounts(tmp_path, bad):
    with _matrix(tmp_path) as matrix:
        with pytest.raises(ValueError) as error:
            assemble(matrix, [_input(tmp_path / 'amount.xlsx', _flows(bad))])
        assert bad in str(error.value)
        assert not matrix.sources and not matrix.qualifications and not matrix.facts(_AMOUNT, _RF)


def test_native_issuance_records_retain_header_and_prove_their_basis(tmp_path):
    with DataSpace.open(tmp_path / 'space', mode='offline') as space:
        result = space.run('scenario.series.refresh', target=_ISSUANCE, issue='rolling', material=_flows())
        ref = result.table('observations')
        records = space.read(ref)
        # Re-evaluate the exact carrier on unpinned runs when both are available.
        refs, _ = sources(space, (_ISSUANCE,), date(2026, 12, 1), None)
        assert len(refs) == 1 and refs[0].role == 'originals'
    assert b'source_measurement_header' in records
    source = _input(tmp_path / 'current.csv', records, records=True)
    with _matrix(tmp_path / 'current') as matrix:
        assemble(matrix, [source])
        assert matrix.facts(_AMOUNT, _RF, 'quarterly')[_Q1] == 30
    old = records.replace(b'source_measurement_header', b'other_header')
    with _matrix(tmp_path / 'old') as matrix:
        totals = assemble(matrix, [_input(tmp_path / 'old.csv', old, records=True)])
        assert totals['values'] == 0 and totals['rejected'] == 1
        assert matrix.rejected[0]['condition'] == 'regional_flow_header_missing'


def test_funding_exact_territory_markers_qualify_three_districts_and_retain_supplementary_rows(tmp_path):
    raw = _book('Средства, млн руб.', ['01.01.2026'], [
        ['ЮЖНЫЙ ФЕДЕРАЛЬНЫЙ ОКРУГ*', 732969],
        ['СИБИРСКИЙ ФЕДЕРАЛЬНЫЙ ОКРУГ*', 741706],
        ['ДАЛЬНЕВОСТОЧНЫЙ ФЕДЕРАЛЬНЫЙ ОКРУГ*', 497767],
        ['КРЫМСКИЙ ФЕДЕРАЛЬНЫЙ ОКРУГ*', '-'],
        ['ЗА ПРЕДЕЛАМИ РФ', 173384],
        ['Начиная с 01.08.2016 Южный федеральный округ'],
        ['Начиная с 01.12.2018 Дальневосточный федеральный округ'],
    ])
    with _matrix(tmp_path) as matrix:
        totals = assemble(matrix, [_input(tmp_path / 'original.xlsx', raw, _ORG)])
        assert not matrix.unresolved
        assert totals['books']['annual']['satisfied'] == 3
        assert totals['books']['annual']['supplementary'] == 1
        metric = 'funding.funds_org.total'
        for key, amount in [('southern', 732969), ('siberian', 741706), ('far-eastern', 497767)]:
            row = f'sb-ru:fd-{key}@source-district'
            assert matrix.facts(metric, row, 'annual') == {date(2025, 12, 31): amount}
        assert matrix.facts(metric, 'sb-ru:abroad@source-abroad', 'annual') == {date(2025, 12, 31): 173384}
        assert matrix.coverage['monthly'][metric]['statuses']['suppressed'] == 1
        notes = [v for v in matrix.qualifications if v['kind'] == 'territory_footnote']
        assert len(notes) == 5 and notes[0]['marker'] == '*' and len(notes[0]['notes']) == 2


def test_unreviewed_markers_and_new_composition_stay_unresolved(tmp_path):
    raw = _book('Средства, млн руб.', ['01.01.2026'], [
        ['ЮЖНЫЙ ФЕДЕРАЛЬНЫЙ ОКРУГ*', 7],
        ['СИБИРСКИЙ ФЕДЕРАЛЬНЫЙ ОКРУГ**', 8],
        ['Начиная с 01.08.2016 Южный федеральный округ'],
        ['Начиная с 01.07.2024 иной состав'],
    ])
    with _matrix(tmp_path) as matrix:
        totals = assemble(matrix, [_input(tmp_path / 'original.xlsx', raw, _ORG)])
        assert len(matrix.unresolved) == 2 and not totals['values']
