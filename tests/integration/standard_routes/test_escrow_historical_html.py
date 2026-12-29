"""Survey layouts from before and after the change in project finance coverage."""

from decimal import Decimal
from types import SimpleNamespace

import pytest

from stratbox.actions.products.regional_mart.periods.inputs.economy_materials import _escrow_html
from stratbox.domains.russia.cbr.methods.interpretation.project_finance import interpret
from stratbox.domains.russia.cbr.methods.tables.project_finance.extraction import extract
from stratbox.domains.russia.cbr.methods.tables.project_finance.historical import HISTORICAL_INDICATORS
from stratbox.domains.russia.cbr.series.project_finance.escrow import ESCROW_TABLE
from stratbox.shared.data.materials.carriers import Material
from stratbox.shared.errors import StratboxValueError


# Independent source labels. Production registry names must not build the fixture.
_ACTIVE = ('Кол-во действующих кредитных договоров', 'Сумма действующих кредитных договоров, млн. руб.')
_CONTRACTS = ('Кол-во кредитных договоров', 'Сумма кредитных договоров, млн руб.')
_ACCOUNTS = ('Кол-во счетов эскроу', 'Остатки средств на счетах эскроу, млн руб.')
_RELEASES = ('Кол-во «раскрытых» счетов эскроу', 'Сумма средств, перечисленных с «раскрытых» счетов эскроу, млн руб.')
_AVERAGE = 'Средняя ставка по кредитным договорам по федеральному округу, %<sup>4</sup>'
_JANUARY = (
    'Количество кредитных договоров', _CONTRACTS[1],
    'Количество счетов эскроу, включая «раскрытые» счета эскроу',
    'Остатки средств на счетах эскроу, в т.ч. «раскрытых» счетов эскроу, млн руб.',
    'Количество «раскрытых» счетов эскроу', _RELEASES[1],
)


def _survey(issue, headings, *, values=None, merged=False, total='Итого', copies=1, shifted=False):
    width = 3 if merged else 2
    ordinal = '<th colspan="2">№ п/п</th>' if merged else '<th>№ п/п</th>'
    headers = ''.join(f'<th>{v}</th>' for v in headings)
    numbers = tuple(range(1, len(headings) + 1)) if values is None else values
    cells = ''.join(f'<td>{v}</td>' for v in numbers)
    region = (f'<td>г. Москва</td>{cells}<td></td>' if shifted else
              f'<td colspan="{width - 1}">г. Москва</td>{cells}')
    table = (
        f'<table><tr>{ordinal}<th>Субъект Российской Федерации/федеральный округ</th>{headers}</tr>'
        f'<tr><td colspan="{width}">Центральный ФО</td>{cells}</tr>'
        f'<tr><td>1</td>{region}</tr>'
        f'<tr><td colspan="{width}">{total}</td>{cells}</tr></table>'
    )
    material = Material((table * copies).encode(), 'text/html', ESCROW_TABLE.series_id,
                        metadata={'issue_id': issue})
    ctx = SimpleNamespace(parameters={'issue_id': issue}, checkpoint=lambda: None)
    tables = extract({'physical': _escrow_html(material)}, ESCROW_TABLE, ctx)['tables']
    result = interpret({'tables': tables}, ESCROW_TABLE, ctx)['dataset']
    return {(row['subject'], row['metric']): row for row in result.rows}


def test_initial_survey_keeps_older_balances_and_agreements_separate():
    rows = _survey('2020-01-01', _JANUARY, values=(788, '921 818,0', '44&nbsp;180', '147 744,2', 2547, '5 432,0'))
    assert len(rows) == 18
    metrics = {key[1] for key in rows}
    assert metrics == HISTORICAL_INDICATORS | {'revealed_escrow_accounts_count', 'revealed_escrow_amount_mln_rub'}
    assert rows['Итого по РФ', 'historical_escrow_accounts_count']['value'] == 44180
    assert rows['Итого по РФ', 'historical_escrow_balance_mln_rub']['value'] == Decimal('147744.2')
    release = rows['Итого по РФ', 'revealed_escrow_accounts_count']
    assert dict(release['dimensions'])['source_period_basis'] == 'cumulative_start_unspecified'


@pytest.mark.parametrize('day,headings,total', [
    ('2020-02-03', (_JANUARY[0], _CONTRACTS[1], *_ACCOUNTS, *_RELEASES), 'Итого'),
    ('2020-03-02', (*_CONTRACTS, _ACCOUNTS[0] + '<sup>2</sup>',
                    'Остатки средств на счетах эскроу<sup>3</sup>, млн руб.', *_RELEASES), 'Итог'),
    ('2020-04-01', (*_CONTRACTS, _AVERAGE, *_ACCOUNTS, *_RELEASES), 'Итого'),
    ('2020-05-01', (_CONTRACTS[0] + ', шт.', _CONTRACTS[1], *_ACCOUNTS, _AVERAGE, *_RELEASES), 'Итого'),
    ('2020-07-01', (*_CONTRACTS, '0Кол-во счетов эскроу<sup>2</sup>', _ACCOUNTS[1],
                    _AVERAGE, *_RELEASES), 'Итого'),
])
def test_early_layout_keeps_exact_date_and_labels(day, headings, total):
    rows = _survey(day, headings, total=total)
    assert rows['Итого по РФ', 'historical_credit_contracts_count']['reporting_date'] == day
    assert ('г. Москва', 'escrow_accounts_count') not in rows
    if day >= '2020-04-01':
        assert rows['Центральный ФО', 'average_rate_federal_district_percent']['value'] == headings.index(_AVERAGE) + 1


def test_november_includes_both_agreement_bases_but_december_only_reports_open_accounts():
    concluded = ('Кол-во заключенных кредитных договоров<sup>2</sup>',
                 'Сумма заключенных кредитных договоров, млн руб.<sup>3</sup>')
    november = _survey('2020-11-01', (*concluded, *_ACTIVE, *_ACCOUNTS, _AVERAGE, *_RELEASES))
    assert november['г. Москва', 'historical_credit_contracts_count']['value'] == 1
    assert november['г. Москва', 'active_credit_contracts_count']['value'] == 3
    assert november['г. Москва', 'historical_escrow_accounts_count']['value'] == 5
    december = _survey('2020-12-01', (*_ACTIVE, *_ACCOUNTS, _AVERAGE, *_RELEASES))
    assert december['г. Москва', 'escrow_accounts_count']['value'] == 3
    assert all(metric not in HISTORICAL_INDICATORS for _, metric in december)


def test_merged_may_territory_keeps_physical_column_and_row():
    rows = _survey('2021-05-01', (*_ACTIVE, *_ACCOUNTS, _AVERAGE, *_RELEASES), merged=True)
    value = rows['г. Москва', 'escrow_balance_mln_rub']
    assert value['value'] == 4
    assert value['evidence_ref'].endswith('!row=3&column=7')


@pytest.mark.parametrize('day,headings', [
    ('2020-01-01', _JANUARY[:-1]),
    ('2020-01-01', (*_JANUARY[:-1], _JANUARY[0])),
    ('2020-11-01', (*_ACTIVE, *_ACCOUNTS, _AVERAGE, *_RELEASES)),
    ('2026-01-01', _JANUARY),
    # These pre-December surveys also have five or more modern-looking
    # columns. Their balances include transfers and cannot become stock.
    ('2026-01-01', (*_CONTRACTS, *_ACCOUNTS, _AVERAGE, *_RELEASES)),
    ('2026-01-01', ('Кол-во заключенных кредитных договоров<sup>2</sup>',
                    'Сумма заключенных кредитных договоров, млн руб.<sup>3</sup>',
                    *_ACTIVE, *_ACCOUNTS, _AVERAGE, *_RELEASES)),
])
def test_rejects_truncated_duplicate_or_misdated_headings(day, headings):
    with pytest.raises(StratboxValueError, match='cbr.escrow_table_unresolved'):
        _survey(day, headings)


def test_merged_may_region_must_not_shift_the_figures_within_a_full_width_row():
    with pytest.raises(StratboxValueError, match='cbr.escrow_source_invalid') as error:
        _survey('2021-05-01', (*_ACTIVE, *_ACCOUNTS, _AVERAGE, *_RELEASES), merged=True, shifted=True,
                values=(384, '1 545 520,5', '89 535', '834 615,8', '', '2 923', '15 689,3'))
    assert error.value.context == {'condition': 'unexpected_row', 'row': 2}


def test_two_matching_tables_remain_ambiguous():
    with pytest.raises(StratboxValueError, match='cbr.escrow_table_ambiguous'):
        _survey('2020-01-01', _JANUARY, copies=2)


def test_regional_calendar_uses_the_two_observed_survey_dates_without_shifting_stocks():
    from datetime import date
    from stratbox.actions.products.regional_mart.periods.catalog import ESCROW
    from stratbox.actions.products.regional_mart.periods.inputs.real_economy import _escrow
    from stratbox.sdk.analytical.regional.inputs import _in_calendar
    from stratbox.sdk.analytical.regional.prepare import _issues

    cutoff = date(2020, 3, 1)
    assert _issues(ESCROW, cutoff) == {'2020-01-01', '2020-02-03', '2020-03-02'}
    assert _in_calendar(ESCROW, '2020-03-02', cutoff)
    assert not _in_calendar(ESCROW, '2020-03-03', cutoff)
    assert not _in_calendar('fns.1yur', '2020-03-02', cutoff)
    rows = _survey('2020-03-02', (*_CONTRACTS, *_ACCOUNTS, *_RELEASES), total='Итог')
    source = SimpleNamespace(day=date(2020, 3, 2))
    emitted = []
    sink = SimpleNamespace(row=lambda label, **kw: label, months=(date(2020, 2, 29),),
                           emit=lambda *args, **kw: emitted.append((args, kw)))
    _escrow(source, sink, rows.values())
    assert len(emitted) == 6
    assert all(args[0].startswith('project_finance.revealed_') and args[3] is None
               and kw['status'] == 'not_applicable' and kw['source_date'] == source.day
               for args, kw in emitted)
    with pytest.raises(ValueError):
        _escrow(SimpleNamespace(day=date(2020, 3, 3)), sink, ())


def test_html_comparability_changes_per_measure():
    from datetime import date
    from stratbox.domains.russia.cbr.common.escrow import escrow_comparable

    for metric, month in [('average_rate_federal_district_percent', 4),
                          ('active_credit_contracts_count', 11), ('escrow_balance_mln_rub', 12)]:
        assert not escrow_comparable(metric, date(2020, month - 1, 1))
        assert escrow_comparable(metric, date(2020, month, 1))
    for metric in ('debt_mln_rub', 'escrow_accounts_with_balance_count',
                   'weighted_rate_federal_district_percent', 'revealed_escrow_amount_mln_rub'):
        assert not escrow_comparable(metric, date(2021, 12, 1))
