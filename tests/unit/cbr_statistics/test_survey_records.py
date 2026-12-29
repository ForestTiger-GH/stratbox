"""Independent role expectations, selective decoding, durable records and revisions."""
from datetime import date
from io import BytesIO
from types import SimpleNamespace

from openpyxl import Workbook
import pytest

from stratbox.domains.russia.cbr.common import surveys
from stratbox.domains.russia.cbr.domain import DOMAIN
from stratbox.domains.russia.cbr.methods.interpretation.statistics import interpret
from stratbox.domains.russia.cbr.methods.tables.statistics.extraction import decode, extract
from stratbox.sdk.analytical import cbr_surveys
from stratbox.shared.data.materials.carriers import Material
from stratbox.shared.data.space.statistical_csv import encode_group, verify_group


MONETARY = 'cbr.monetary_statistics.'
DEBT = 'cbr.external_debt.'
HOUSEHOLDS = 'cbr.household_finance.'
FX = 'cbr.exchange_rates.exchange_rate'
SECURITIES = 'cbr.securities.debt_securities'
SURVEY = {'Агрегированная форма обзора': 'positions', 'Операции': 'transactions',
          'ММ_%': 'growth.mom', 'ГГ_%': 'growth.yoy', 'К началу года_%': 'growth.ytd'}
CASES = {
    MONETARY + 'annex_survey_dc': {'Приложение к обзору': 'annex', 'Приложение к обзору (с.к)': 'annex.sa'},
    MONETARY + 'balance_odc': {'Баланс КО': 'balances', 'Кредиты': 'loans',
                               'Депозиты в M2X': 'deposits.m2x', 'Прочие депозиты': 'deposits.other'},
    MONETARY + 'monetary_agg': {
        'Денежные агрегаты': 'aggregates', 'Денежные агрегаты_Сектора': 'sectors',
        'Годовые темпы прироста': 'growth.yoy', 'Темпы прироста к началу год': 'growth.ytd',
        'Темпы прироста за месяц': 'growth.mom'},
    **{MONETARY + family: SURVEY for family in ('survey_cb', 'survey_dc_new', 'survey_odc')},
    FX: {'Ежемесячные': 'monthly', 'Ежеквартальные': 'quarterly', 'Доли': 'shares'},
    HOUSEHOLDS + 'households_bm': {'Балансы': 'balances', 'Балансы (с.к.)': 'balances.sa'},
    HOUSEHOLDS + 'households_om': {'Операции': 'transactions', 'Операции (с.к.)': 'transactions.sa'},
    **{DEBT + family: {'2014–2022': 'vintage.2014-2022', '2021-2026': 'vintage.2021-2026'}
       for family in ('debt_cur-mat_new', 'debt_maturity', 'debt_new')},
    SECURITIES: {'Квартал (номинальная стоимость)': 'nominal.quarterly',
                 'Месяц (номинальная стоимость)': 'nominal.monthly',
                 'Квартал (рыночная стоимость)': 'market.quarterly',
                 'Месяц (рыночная стоимость)': 'market.monthly'},
}


def workbook(series):
    book = Workbook()
    book.remove(book.active)
    for n, (name, role) in enumerate(CASES[series].items(), 1):
        sheet = book.create_sheet(name.replace(' ', '\u202f'))
        sheet.append(['Публикация'])
        if role == 'shares':
            sheet.append(['Доли, %', 2021])
            sheet.append(['Китай', n])
        elif series == FX:
            sheet.append(['Номинальные курсы (рублей за единицу иностранной валюты)', 2021])
            sheet.append([None, 'Янв' if role == 'monthly' else '1 квартал'])
            sheet.append(['Курс доллара США на конец периода', n])
        else:
            marker = 'Январь 2021' if role.startswith(('transactions', 'growth')) else date(2021, 1, 1)
            unit = '%' if role.startswith('growth') else 'млн долларов США' if series.startswith(DEBT) else 'млн руб.'
            sheet.append([unit, marker])
            sheet.append(['Активы', n])
            if role == 'balances':
                sheet.append(['Пассивы', n])
    book.create_sheet('Метаданные').append(['Комментарий'])
    book.create_sheet('Сверка').sheet_state = 'hidden'
    stream = BytesIO()
    book.save(stream)
    return stream.getvalue()


def parse(series, data, fields=()):
    spec = DOMAIN.series[series].commands['command.table.interpret'].settings
    context = SimpleNamespace(parameters=dict(fields=fields), checkpoint=lambda: None)
    value = Material(data, source_id=series)
    physical = decode({'material': value}, spec, context)['physical']
    tables = extract({'physical': physical}, spec, context)['tables']
    result = interpret({'tables': tables, 'issue': dict(issue_id='rolling', sheet_roles=fields)},
                       spec, context)
    return surveys.native_tables(result['dataset'])


@pytest.mark.parametrize('series', CASES)
def test_all_survey_roles_preserve_measurement_and_reopen(series):
    assert set(CASES) == {s['series'] for s in surveys.catalog()}
    data = workbook(series)
    expected = tuple(CASES[series].values())
    inspected = cbr_surveys.inspect_workbook(series, data)
    assert inspected['tables'] == expected and not inspected['missing']
    assert inspected['sheets'][-1]['state'] == 'hidden'
    if series.startswith(HOUSEHOLDS):
        assert inspected['sheets'][-2]['state'] == 'support'
    tables = parse(series, data)
    assert tuple(t.table for t in tables) == expected
    for position, table in enumerate(tables, 1):
        assert table.rows[0]['value'] == position
        assert table.coverage.eligible_uses == ('source',)
        assert table.coverage.pending_controls == ('independent_cell_review',) or series.startswith(DEBT)
        dims = dict(table.rows[0]['dimensions'])
        if table.table.endswith('.sa'):
            assert dims['seasonal_adjustment'] == 'adjusted'
        if table.table.startswith('growth.'):
            assert dims['comparison_horizon'] == table.table.split('.')[1]
        if series == SECURITIES:
            assert dims['valuation_basis'] == table.table.split('.')[0]
        if series == FX and table.table != 'shares':
            assert dims['quote_currency'] == 'RUB' and dims['base_currency'] == 'USD'
            assert table.rows[0]['period'] == ('2021-01-31' if table.table == 'monthly' else '2021-03-31')
        selected, = parse(series, data, (table.table,))
        assert selected == table
        group = encode_group(selected, surveys.PROFILE, 'full')
        restored = verify_group(group, surveys.PROFILE, 'full')['dataset']
        assert restored == selected
        surveys.verify(restored)


def test_overlapping_vintages_need_a_domain_revision_choice():
    series = DEBT + 'debt_maturity'
    a, b = tables = parse(series, workbook(series))
    with pytest.raises(ValueError, match='explicit_revision_required'):
        cbr_surveys.reconcile(tables)
    chosen = (b.edition, b.table)
    winner, = cbr_surveys.reconcile(tables, choices={('Активы', '2021-01-01'): chosen})
    assert winner[0] == chosen and winner[1]['value'] == 2 and len(winner[2]) == 2
    assert a.table != b.table
    with pytest.raises(ValueError, match='worksheet_required'):
        cbr_surveys.request(series, tables=('vintage',))


def test_hidden_and_duplicate_aliases_are_never_combined():
    series = MONETARY + 'survey_cb'
    book = Workbook()
    book.active.title = 'ММ_%'
    book.create_sheet('MM_%')
    book.create_sheet('Операции').sheet_state = 'veryHidden'
    stream = BytesIO()
    book.save(stream)
    facts = cbr_surveys.inspect_workbook(series, stream.getvalue())
    assert tuple(item['state'] for item in facts['sheets']) == ('ambiguous', 'ambiguous', 'hidden')
    assert not facts['tables']
    with pytest.raises(ValueError, match='invalid_selection'):
        parse(series, stream.getvalue(), ('growth.mom',))


def test_measurement_proof_and_balance_qualifications_are_repeated():
    from dataclasses import replace
    series = MONETARY + 'balance_odc'
    table, = parse(series, workbook(series), ('balances',))
    changed = replace(table, rows=(table.rows[0], dict(table.rows[1], value=-1)))
    with pytest.raises(ValueError, match='coverage_mismatch'):
        surveys.verify(changed)
    series = DEBT + 'debt_new'
    table, = parse(series, workbook(series), ('vintage.2014-2022',))
    changed = replace(table, rows=(dict(table.rows[0], period='2026-01-01'),))
    with pytest.raises(ValueError, match='vintage_period'):
        surveys.verify(changed)
