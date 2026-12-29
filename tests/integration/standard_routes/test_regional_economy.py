"""Regional product projections from native materials, standard records and wide FNS files."""

import csv
from datetime import date
from io import BytesIO, StringIO
from types import SimpleNamespace
from zipfile import ZipFile

from openpyxl import Workbook
import pytest

from stratbox.actions.products.regional_mart.periods.inputs.economy_materials import (
    ESCROW, INDUSTRY, LEGAL, POPULATION, SME, original_rows,
)
from stratbox.actions.products.regional_mart.periods.inputs.real_economy import extract
from stratbox.domains.russia.cbr.common.escrow import ESCROW_INDICATOR_SPECS, REVEALED_INDICATORS
from stratbox.sdk.space.acquisition.tables import _field
from stratbox.shared.reference.geography.regional import resolve_row
from tests.domains_target.fns.fixtures import FORM_EPOCHS, encoded, fixture, form_workbook


class _Collector:
    months = (date(2019, 12, 31), date(2023, 12, 31), date(2026, 1, 31),
              date(2026, 7, 31), date(2026, 10, 31), date(2026, 11, 30))

    def __init__(self, source):
        self.target = source.target
        self.facts = {}
        self.warnings = []

    def row(self, label, **scope):
        return resolve_row(label, source=self.target, **scope)

    def emit(self, metric, row, period, number, **details):
        key = metric, row, period
        assert key not in self.facts
        assert details['coordinate']
        self.facts[key] = number, details['status'], details['method'], details['source_date']

    def warn(self, text):
        self.warnings.append(text)


def _source(target, issue, name, data, schema=''):
    return SimpleNamespace(target=target, issue=issue, name=name, schema=schema,
                           role='records' if schema else 'originals', data=lambda: data,
                           day=date.fromisoformat(issue) if len(issue) == 10 else None)


def _workbook(book):
    out = BytesIO()
    book.save(out)
    book.close()
    return out.getvalue()


def _archive(**members):
    out = BytesIO()
    with ZipFile(out, 'w') as bundle:
        for name, payload in members.items():
            bundle.writestr(name, payload)
    return out.getvalue()


def _facts(source):
    sink = _Collector(source)
    extract(source, sink)
    return sink.facts


def _replay(source):
    """Round-trip the real source dataset with the DataSpace field serializer."""
    actual = _facts(source)
    rows = tuple(original_rows(source, _Collector(source)))
    fields = sorted(set().union(*(row.keys() for row in rows)))
    stream = StringIO()
    writer = csv.writer(stream, lineterminator='\n')
    writer.writerow(fields)
    writer.writerows([_field(row.get(name)) for name in fields] for row in rows)
    restored = _source(source.target, source.issue, 'records.csv', stream.getvalue().encode(),
                       'source-observations.v1')
    assert _facts(restored) == actual
    return actual


def test_sme_json_and_wide_csv_preserve_codes_totals_and_partial_geography():
    items = fixture(count=1)
    items[-1]['cnt_name'] = 'Республика Адыгея'
    facts = _replay(_source(SME, '2026-11-10', 'sme.json', encoded(items)))
    key = 'sb-ru:adygea@subject', date(2026, 11, 30)
    assert facts[('fns.sme.all_micro', *key)][:2] == (85, 'calculated')
    assert facts[('fns.sme.cnt_total', *key)][:2] == (101, 'observed')
    assert len(facts) == 12 + 3
    header = 'region_code,region_name,total,ul_micro,ul_small,ul_medium,ip_micro,ip_small,ip_medium\n'
    values = '01,Республика Адыгея,101,40,10,1,45,4,1\n'
    source = _source(SME, '2026-11-10', 'SME-REG.csv', (header + values).encode('utf-8-sig'))
    wide = _facts(source)
    assert len(wide) == 12
    assert wide[('fns.sme.cnt_ul_total', *key)][:2] == (51, 'calculated')
    assert wide[('fns.sme.all_normal', *key)][0] == 2
    partial = (header + values.replace('40,10,', '40,,')).encode()
    limited = _facts(_source(SME, '2026-11-10', 'SME-REG.csv', partial))
    assert ('fns.sme.all_mini', *key) not in limited
    assert ('fns.sme.cnt_ul_total', *key) not in limited
    with pytest.raises(ValueError, match='Inconsistent'):
        _facts(_source(SME, '2026-11-10', 'SME-REG.csv', (header + values.replace('101', '104')).encode()))


def test_legal_part_one_and_tabularium_edition_do_not_invent_proceedings_or_sum_events():
    day, _, indicators, kinds = FORM_EPOCHS[-1]
    archive = _archive(**{'report_I.xlsx': form_workbook(indicators, kinds), 'report_II.xlsx': b'unused'})
    facts = _replay(_source(LEGAL, day.isoformat(), 'form.zip', archive))
    assert len(facts) == 3
    assert {key[2] for key in facts} == {date(2026, 10, 31)}
    csv_data = ('region_code,region_name,le_not_ceased__all,le_bankruptcy_proceedings__all,'
                'le_ceased_bankruptcy_liquidation__all,le_not_ceased__commercial\n'
                ',Российская Федерация,500,,0,401\n').encode()
    earlier = _facts(_source(LEGAL, '2020-01-01', '1-YUR.csv', csv_data))
    assert len(earlier) == 2
    key = 'fns.1yur.all.ceased_bankruptcy_liquidation', 'sb-ru:ru@source-declared', date(2019, 12, 31)
    assert earlier[key][:3] == (0, 'observed', 'published_unspecified_accumulation')


def project_finance_workbook():
    book = Workbook()
    sheet = book.active
    specs = ESCROW_INDICATOR_SPECS
    sheet.append(['№', 'Субъект Российской Федерации (федеральный округ)',
                  *(spec.canonical_name + (' за месяц' if spec.code in REVEALED_INDICATORS else '')
                    for spec in specs)])
    for first, second in [('Центральный федеральный округ', None), (1, 'Белгородская область'), ('Итого', None)]:
        sheet.append([first, second, *(0 if s.unit == 'count' else 7.25 for s in specs)])
    return _workbook(book)


def test_project_finance_ten_measures_rates_and_interval_scope():
    facts = _replay(_source(ESCROW, '2026-08-01', '01082026.xlsx', project_finance_workbook()))
    assert len(facts) == 10 + 8 + 8
    assert {key[2] for key in facts} == {date(2026, 7, 31)}
    rates = {key[0]: item for key, item in facts.items() if key[0].endswith('percent')}
    assert rates['project_finance.weighted_rate_federal_district_percent'][0] == 7.25
    assert rates['project_finance.average_rate_federal_district_percent'][:2] == (None, 'not_applicable')
    accounts = [item for key, item in facts.items() if key[0] == 'project_finance.escrow_accounts_count']
    assert len(accounts) == 3 and all(item[:2] == (None, 'not_applicable') for item in accounts)
    assert all(v[2] == 'preceding_calendar_month' for k, v in facts.items() if 'revealed' in k[0])


def population_workbook():
    book = Workbook()
    title = book.active
    title.title = 'Титул'
    title.cell(14, 2, 'НА 1 ЯНВАРЯ 2024 года')
    sheet = book.create_sheet('Численность_по_МО')
    sheet.cell(3, 2, 'ПО МУНИЦИПАЛЬНЫМ ОБРАЗОВАНИЯМ на 1 января 2024 года')
    sheet.cell(6, 1, 'Коды территорий')
    sheet.cell(7, 1, 'ТЕРСОН-МО')
    for column, title in enumerate(('население', 'городское', 'сельское'), 3):
        sheet.cell(6, column, title)
    sheet.cell(7, 3, '(человек)')
    sheet.append(['7900000000', 'Республика Адыгея', 501, 290, 211])
    sheet.append(['7900000001', 'Городской округ - Город Майкоп', 120, 110, 10])
    return _workbook(book)


def test_population_uses_region_only_and_does_not_repeat_the_january_stock():
    facts = _replay(_source(POPULATION, '2024', 'population.xlsx', population_workbook()))
    assert len(facts) == 1
    assert facts['population.permanent', 'sb-ru:adygea@subject', date(2023, 12, 31)][0] == 501


def test_population_repeated_territory_keeps_both_coordinates_and_conflicts_stop():
    from openpyxl import load_workbook
    book = load_workbook(BytesIO(population_workbook()))
    sheet = book['Численность_по_МО']
    sheet.append(['1180010', 'Ненецкий автономный округ', 42224, 0, 42224])
    sheet.append(['1180010', 'Ненецкий автономный округ', 42224, 0, 42224])
    source = _source(POPULATION, '2024', 'population.xlsx', _workbook(book))
    rows = []
    sink = _Collector(source)
    sink.emit = lambda metric, row, period, number, **kw: rows.append((row, number, kw['coordinate']))
    extract(source, sink)
    nenets, = (r for r in rows if r[0] == 'sb-ru:nenets@subject')
    assert nenets[1] == 42224 and 'C10' in nenets[2] and 'C11' in nenets[2]
    sheet.cell(11, 3, 42223)
    sheet.cell(11, 5, 42223)
    with pytest.raises(ValueError, match='Conflicting published population totals'):
        extract(_source(POPULATION, '2024', 'population.xlsx', _workbook(book)), sink)


def industrial_archive():
    book = Workbook()
    book.remove(book.active)
    for i, (name, label) in enumerate((
        (' к соотв. месяцу', 'В % к соответствующему месяцу предыдущего года'),
        ('к соотв. периоду', 'В % к соответствующему периоду предыдущего года'),
        ('к пред. месяцу', 'В % к предыдущему месяцу'),
    )):
        sheet = book.create_sheet(name)
        sheet.append(['продолжение' if i else 'Индекс промышленного производства1'])
        sheet.append([label])
        sheet.append([None, '2026 год'])
        sheet.append([None, 'январь'])
        for line in range(5, 101):
            sheet.append(['Белгородская область' if line == 5 else f'row-{line}', 99 + i])
    data = _archive(**{'01-01 индекс промышленного производства.xlsx': _workbook(book),
                       '02-02 прочее.xlsx': b'ignored'})
    return data


def test_industrial_archive_separates_monthly_and_ytd_with_equal_january_dates():
    facts = _replay(_source(INDUSTRY, '2026-06', 'release.zip', industrial_archive()))
    assert len(facts) == 3
    assert {k[0]: v[0] for k, v in facts.items()} == {
        'industrial_production.mom': 101, 'industrial_production.yoy': 99, 'industrial_production.ytd': 100}


def test_html_escrow_cumulative_releases_are_not_monthly_observations():
    specs = ESCROW_INDICATOR_SPECS
    headers = ('№', 'Субъект Российской Федерации (федеральный округ)',
               *(s.canonical_name for s in specs))
    table = '<table><tr>' + ''.join(f'<th>{v}</th>' for v in headers) + '</tr>'
    for label in ('Центральный ФО', 'Итого'):
        table += f'<tr><td colspan="2">{label}</td>' + '<td>123</td>' * len(specs) + '</tr>'
    facts = _replay(_source(ESCROW, '2026-01-01', 'report.html', (table + '</table>').encode()))
    # December 2025 is outside the collector's range. Try the closing month in scope.
    assert not facts
    facts = _replay(_source(ESCROW, '2026-02-01', 'report.html', (table + '</table>').encode()))
    released = [item for key, item in facts.items() if 'revealed' in key[0]]
    assert len(released) == 4
    assert all(v[:3] == (None, 'not_applicable', 'cumulative_start_unspecified') for v in released)
    assert any(v[0] == 123 for k, v in facts.items() if 'escrow_balance' in k[0])
