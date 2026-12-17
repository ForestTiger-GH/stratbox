"""Offline publication-to-regional tests, including the managed records replay boundary."""
import csv
from contextlib import closing
from datetime import date
from decimal import Decimal
from io import BytesIO, StringIO
from types import SimpleNamespace

from openpyxl import Workbook
import pytest

from stratbox.actions.products.regional_mart.catalog import CORP, RETAIL, sheets_for
from stratbox.actions.products.regional_mart.derived import derive
from stratbox.actions.products.regional_mart.evidence import Matrix, Source
from stratbox.actions.products.regional_mart.finance import TARGETS, extract
from stratbox.core.formats.spreadsheets.cells import read_workbook_cells
from stratbox.domains.cbr.calculations.industry.actions import AGRICULTURE, REQUIRED
from stratbox.domains.cbr.methods.interpretation.industries import interpret
from stratbox.domains.cbr.series.corporate_lending.issuance_0104a import ISSUANCE_0104A_TABLE
from stratbox.sdk import DataSpace
from stratbox.sdk._space_sources_tables import _field
from stratbox.shared.data.materials.carriers import Material
from stratbox.shared.data.physical import TableEvidenceSet
from tests.unit.macrobanks.test_cbr_industries_0104a_issuance import _book as issuance
from tests.unit.macrobanks.test_cbr_industries_0105a_debt_corp import _workbook_bytes as debt


RF = 'sb-ru:ru@source-declared'
OPENING = date(2019, 12, 31)
JAN = date(2020, 1, 31)
_CORP = CORP + 'corp_debt_subj'
_AXES = ('итого', 'в рублях', 'в инвалюте')


def _source(tmp_path, target, payload, name=None, day=None, records=False):
    path = tmp_path / (name or f'{target}.xlsx')
    path.write_bytes(payload)
    return Source(target, 'source-observations.v1' if records else '',
                  'records' if records else 'originals', path.name, day.isoformat() if day else 'rolling', path, day)


def _history(sheets, *, flow=False, count=False, area=False):
    book = Workbook()
    book.remove(book.active)
    for position, title in enumerate(sheets, 1):
        sheet = book.create_sheet(title)
        measure = 'Просроченная задолженность' if 'проср' in title else 'Задолженность'
        if flow:
            measure = 'Количество кредитов' if count else 'Объем кредитов'
        sheet.append([measure + (', ед.' if count else ', млн руб.')])
        sheet.append(['Территория', *(['Декабрь 2019', 'Январь 2020'] if flow else
                                      [date(2020, 1, 1), date(2020, 2, 1)])])
        sheet.append(['Российская Федерация', position, position + 100])
        sheet.append(['Москва', '—', 0])
        if area:
            sheet.append(['Архангельская область', 10, 11])
            sheet.append(['в том числе Ненецкий автономный округ', 1, 2])
            sheet.append(['Архангельская область без данных по Ненецкому автономному округу', 9, 9])
    body = BytesIO()
    book.save(body)
    return body.getvalue()


def _debt_tabs(prefix=''):
    for axis in _AXES:
        yield prefix + axis
        yield prefix + 'в т.ч. просроч. ' + axis


def _matrix(tmp_path):
    return Matrix(tmp_path, 'ru-core', JAN, 'test', lambda: None)


def test_all_published_finance_series_and_apk(tmp_path):
    originals = []
    for suffix, prefix in (('corp_debt_subj', ''), ('sme_debt_subj_f', 'МСП '), ('sme_debt_subj_i', 'ИП ')):
        originals.append(_source(tmp_path, CORP + suffix, _history(_debt_tabs(prefix))))
        originals.append(_source(tmp_path, CORP + suffix.replace('debt', 'new_loans'),
                                 _history([prefix + axis for axis in _AXES], flow=True)))
    originals.extend([
        _source(tmp_path, RETAIL + 'mortgage_debt_ind', _history(_debt_tabs())),
        _source(tmp_path, RETAIL + 'new_loans_ind', _history(_AXES, flow=True)),
        _source(tmp_path, CORP + 'debt_0105a',
                debt(report_date='01.01.2020', kemerovo_name='Кемеровская область - Кузбасс'),
                '01_05_A_Debt_corp_20200101.xlsx', date(2020, 1, 1)),
        _source(tmp_path, CORP + 'issuance_0104a', issuance(date_text='Декабрь 2019'),
                '01_04_A_New_loans_corp_20200101.xlsx', date(2020, 1, 1)),
        _source(tmp_path, CORP + 'issuance_0104a', issuance(date_text='Январь 2020'),
                '01_04_A_New_loans_corp_20200201.xlsx', date(2020, 2, 1)),
    ])
    for key in ('funds_clients', 'funds_org', 'dep_corp', 'dep_ind', 'dep_ind_no_escrow',
                'dep_entrepreneur', 'escrow_accounts'):
        axes = ('в рублях',) if key == 'escrow_accounts' else _AXES
        originals.append(_source(tmp_path, 'cbr.funding.' + key, _history(axes)))
    for prefix in ('mortgage_', 'mortgage_scpa_'):
        tabs = ('в рублях', 'Итого', 'в т.ч. просроч.', 'по приобр. правам итого',
                'с учетом приобр. прав итого', 'в инвалюте', 'в т.ч. просроч. в инвалюте')
        originals.extend([
            _source(tmp_path, RETAIL + prefix + 'debt', _history(tabs)),
            _source(tmp_path, RETAIL + prefix + 'quantity', _history(_AXES, flow=True, count=True)),
            _source(tmp_path, RETAIL + prefix + 'new_loans', _history(_AXES, flow=True)),
        ])
    assert {item.target for item in originals} == TARGETS
    expected = {s.metric_id for s in sheets_for() if s.targets[0] in TARGETS and len(s.targets) == 1
                and '_ytd.' not in s.metric_id}
    assert len(expected) == 76
    with closing(_matrix(tmp_path)) as matrix:
        matrix.ingest(originals, extract)
        assert not matrix.unresolved
        assert not matrix.warnings
        assert all(matrix.facts(metric, RF)[OPENING] is not None for metric in expected)
        assert matrix.facts('credit.apk.issued.total', RF) == {OPENING: 174, JAN: 174}
        assert matrix.facts('credit.apk.debt.rub', RF) == {OPENING: 40}
        assert matrix.facts('mortgage.ddu.debt.total', RF) == {OPENING: 2, JAN: 102}
        assert matrix.facts('mortgage.all.overdue.total', RF)[JAN] == 103
        assert matrix.facts('mortgage.all.claims.total', RF)[JAN] == 104
        assert matrix.facts('mortgage.all.debt_with_claims.total', RF)[JAN] == 105
        assert matrix.facts('funding.escrow_accounts.rub', RF)[JAN] == 101
        derive(matrix)
        all_metrics = [s.metric_id for s in sheets_for() if s.targets[0] in TARGETS]
        assert len(all_metrics) == 100
        assert all(any(value is not None for value in matrix.facts(key, RF).values()) for key in all_metrics)
        assert matrix.facts('credit.apk.issued_ytd.total', RF) == {JAN: 174}
        assert matrix.facts('mortgage.non_ddu.issued_ytd.total', RF) == {JAN: 0}


def test_apk_blank_operand_only_affects_its_own_group_and_keeps_ytd_input(tmp_path):
    source = _source(tmp_path, CORP + 'issuance_0104a', issuance(blank_component=True),
                     '01_04_A_New_loans_corp_20190201.xlsx', date(2019, 2, 1))
    with closing(_matrix(tmp_path)) as matrix:
        matrix.ingest([source], extract)
        assert matrix.facts('credit.apk.issued.rub', RF) == {date(2019, 1, 31): None}
        assert matrix.facts('credit.apk.issued.total', RF) == {date(2019, 1, 31): 174}


@pytest.mark.parametrize('period', [None, '2020-01-01'])
def test_reopen_persisted_history_or_selected_native_grid(tmp_path, period):
    payload = _history(_debt_tabs(), area=True)
    params = {'corporate_model_period': period} if period else {}
    with DataSpace.open(tmp_path / 'space', mode='offline') as space:
        result = space.run('scenario.series.refresh', target=_CORP, issue='rolling', material=payload,
                           parameters=params)
        ref = result.table('observations')
        assert ref.metadata['row_count'] == 6 * 5 * (1 if period else 2)
        assert tuple(ref.metadata.get('period_selection', ())) == ((period,) if period else ())
    with DataSpace.open(tmp_path / 'space', mode='offline') as space:
        retained = _source(tmp_path, _CORP, space.read(ref), 'published.csv', records=True)
    observations = []
    for source in (_source(tmp_path, _CORP, payload), retained):
        folder = tmp_path / source.role
        folder.mkdir()
        with closing(_matrix(folder)) as matrix:
            matrix.ingest([source], extract)
            assert not matrix.unresolved
            metric = 'credit.corp.debt.total'
            assert matrix.facts(metric, 'sb-ru:arkhangelsk@with-nao')[OPENING] == 10
            assert matrix.facts(metric, 'sb-ru:arkhangelsk@without-nao')[OPENING] == 9
            assert matrix.facts(metric, 'sb-ru:nenets@subject')[OPENING] == 1
            assert matrix.facts(metric, 'sb-ru:moscow@subject')[OPENING] is None
            if source.role == 'originals' or not period:
                assert matrix.facts(metric, 'sb-ru:moscow@subject')[JAN] == Decimal(0)
            observations.append({(metric, row, day): value
                                 for metric in matrix.bindings if metric.startswith('credit.corp.')
                                 for row in matrix.row_ids for day, value in matrix.facts(metric, row).items()
                                 if not period or day == OPENING})
    assert observations[0] == observations[1]


def test_mortgage_never_substitutes_a_currency_for_missing_total(tmp_path):
    source = _source(tmp_path, RETAIL + 'mortgage_debt', _history(('в рублях', 'в инвалюте')))
    with closing(_matrix(tmp_path)) as matrix:
        matrix.ingest([source], extract)
        assert any('no published totals' in warning for warning in matrix.warnings)
        assert not matrix.facts('mortgage.all.debt.total', RF)


def test_quantity_refuses_currency_scale(tmp_path):
    source = _source(tmp_path, RETAIL + 'mortgage_quantity', _history(('Итого',), flow=True))
    with closing(_matrix(tmp_path)) as matrix, pytest.raises(ValueError, match='unit or scale'):
        matrix.ingest([source], extract)


def test_apk_native_records_require_the_cancelled_operand_for_each_currency(tmp_path):
    target = CORP + 'issuance_0104a'
    payload = issuance(date_text='Декабрь 2019')
    name = '01_04_A_New_loans_corp_20200101.xlsx'
    issue = '2020-01-01'
    context = SimpleNamespace(parameters={'source_name': name}, checkpoint=lambda: None)
    tables = TableEvidenceSet((read_workbook_cells(payload),), Material(payload, source_id=target), target, issue)
    rows = interpret({'tables': tables}, ISSUANCE_0104A_TABLE, context)['dataset'].rows
    columns = sorted(rows[0])
    body = StringIO()
    writer = csv.writer(body)
    writer.writerow(columns)
    for row in rows:
        if row['metric'] not in REQUIRED or row['subject_label'] != 'РОССИЙСКАЯ ФЕДЕРАЦИЯ':
            continue
        if row['metric'] == AGRICULTURE and dict(row['dimensions'])['currency_scope'] == 'rubles':
            continue
        writer.writerow(_field(row[k]) for k in columns)
    source = _source(tmp_path, target, body.getvalue().encode(), 'retained.csv', date.fromisoformat(issue), True)
    with closing(_matrix(tmp_path)) as matrix:
        matrix.ingest([source], extract)
        assert matrix.facts('credit.apk.issued.rub', RF) == {OPENING: None}
        assert matrix.facts('credit.apk.issued.source_fx', RF) == {OPENING: 116}
        assert matrix.facts('credit.apk.issued.total', RF) == {OPENING: 174}
