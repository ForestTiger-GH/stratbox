"""Reconcile monthly observations, period arithmetic and delivered regional books offline."""

from calendar import monthrange
from contextlib import closing
from datetime import date
from decimal import Decimal
import gzip
from io import BytesIO
import json

from openpyxl import load_workbook
import pytest

from stratbox.actions.products.regional_mart.periods.assembly import assemble, delivery
from stratbox.actions.products.regional_mart.periods.catalog import (
    BANK, OPENING, RETAIL, SECTOR, sheets_for, targets_for,
)
from stratbox.actions.products.regional_mart.periods.derived import derive
from stratbox.actions.products.regional_mart.periods.evidence import Matrix, Sink, Source
from stratbox.actions.products.regional_mart.contracts import BOOK_NAMES, INDEX_NAME, TOC
from stratbox.actions.products.regional_mart.periods.workbooks import render
from stratbox.shared.time.aggregation import PeriodRule


ROW = 'sb-ru:belgorod@subject'
OTHER = 'sb-ru:adygea@subject'
FLOW = 'credit.corp.issued.total'
STOCK = 'credit.corp.debt.total'
RELEASE = 'project_finance.revealed_escrow_accounts_count'
_END = date(2020, 12, 31)


def _end(month, year=2020):
    return date(year, month, monthrange(year, month)[1])


def _insert(matrix, metric, day, value, *, row=ROW, status=None, issue=None):
    target, = matrix.bindings[metric]
    source = Source(target, 'source-observations.v1', 'records', 'sample.csv',
                    issue or day.isoformat(), None, day)
    ordinal = len(matrix.sources)
    matrix.sources.append(source)
    sink = Sink(matrix, source, ordinal)
    sink.emit(metric, row, day, value, coordinate='A1',
              status=status or ('observed' if value is not None else 'suppressed'))


@pytest.mark.parametrize(('profile', 'counts'), [('ru-core', (81, 81, 81)), ('ru-macro', (93, 91, 92))])
def test_frequency_plans_keep_households_and_a_single_trailing_sme_group(profile, counts):
    all_inputs = sheets_for(profile)
    targets = targets_for(all_inputs)
    assert not {BANK, SECTOR}.intersection(targets)
    assert [t for t in targets if 'mortgage' in t] == [RETAIL + 'mortgage_debt_ind']
    union = set()
    for role, expected in zip(BOOK_NAMES, counts, strict=True):
        plan = sheets_for(profile, role)
        metrics = [s.metric_id for s in plan]
        union.update(metrics)
        assert len(plan) + 1 == expected
        assert len(set(metrics)) == len(metrics)
        assert all(not m.startswith(('mortgage.', 'offices.')) and '_ytd.' not in m for m in metrics)
        assert [s.sme for s in plan] == [False] * (len(plan) - 30) + [True] * 30
        assert all(m.startswith('credit.sme.') for m in metrics[-30:-21])
        assert all(m.startswith('credit.sme_ip.') for m in metrics[-21:-12])
        assert all(m.startswith('fns.sme.') for m in metrics[-12:])
        assert [m.split('.')[1] for m in metrics[:27:9]] == ['corp', 'households', 'apk']
        assert all(m.startswith('funding.') for m in metrics[27:46])
        if profile == 'ru-macro':
            assert all(m.startswith('project_finance.') for m in metrics[46:56])
            assert all(m.startswith('fns.1yur.') for m in metrics[56:59])
            assert metrics[59] == 'population.permanent'
        assert sum(s.rule == PeriodRule.SUM for s in plan) == (17 if profile == 'ru-macro' else 15)
    assert union == {spec.metric_id for spec in all_inputs}


def test_every_issued_currency_escrow_flow_and_endpoint_is_independent(tmp_path):
    with closing(Matrix(tmp_path, 'ru-macro', _END, 'test', lambda: None)) as matrix:
        for index, spec in enumerate(matrix.sheets, 1):
            for month in range(1, 13):
                _insert(matrix, spec.metric_id, _end(month), index * month)
        derive(matrix)
        matrix.measure()
        for index, spec in enumerate(matrix.sheets, 1):
            key = spec.metric_id
            if key.startswith('industrial_production.'):
                assert not matrix.facts(key, ROW, 'quarterly')
                if key.endswith('.ytd'):
                    assert matrix.facts(key, ROW, 'annual') == {_END: 12 * index}
                    assert key not in matrix.coverage['monthly']
                else:
                    assert not matrix.facts(key, ROW, 'annual')
                continue
            flow = '.issued.' in key or '.revealed_escrow_' in key
            quarters = [6, 15, 24, 33] if flow else [3, 6, 9, 12]
            assert matrix.facts(key, ROW, 'quarterly') == {
                _end(i * 3): n * index for i, n in enumerate(quarters, 1)}
            assert matrix.facts(key, ROW, 'annual') == {_END: (78 if flow else 12) * index}
            assert matrix.facts(key, ROW)[_END] == 12 * index
        assert [matrix.coverage[k][FLOW]['calculated'] for k in BOOK_NAMES] == [0, 4, 1]
        assert [matrix.coverage[k][FLOW]['observed'] for k in BOOK_NAMES] == [12, 0, 0]
        assert [matrix.coverage[k][FLOW]['satisfied'] for k in BOOK_NAMES] == [12, 4, 1]


@pytest.mark.parametrize(('first', 'quarter', 'annual'), [(12, None, None), (10, 33, None), (1, 33, 78)])
def test_hidden_opening_inputs_never_leak_to_monthly_axis_or_coverage(tmp_path, first, quarter, annual):
    with closing(Matrix(tmp_path, 'ru-macro', OPENING, 'test', lambda: None)) as matrix:
        for key in (FLOW, RELEASE):
            for month in range(first, 13):
                _insert(matrix, key, _end(month, 2019), month)
        assemble(matrix, ())
        assert all(axis == (OPENING,) for axis in matrix.axes.values())
        for key in (FLOW, RELEASE):
            assert matrix.coverage['monthly'][key]['observed'] == 1
            assert matrix.facts(key, ROW, 'quarterly') == {OPENING: quarter}
            assert matrix.facts(key, ROW, 'annual') == {OPENING: annual}


def test_missing_negative_suppressed_and_revised_periods_remain_local(tmp_path):
    with closing(Matrix(tmp_path, 'ru-core', _END, 'test', lambda: None)) as matrix:
        for month in range(1, 13):
            stamp = _end(month)
            if month != 2:
                _insert(matrix, FLOW, stamp, month)
            _insert(matrix, FLOW, stamp, 0 if month == 2 else month, row=OTHER)
            if month != 12:
                _insert(matrix, STOCK, stamp, 10 * month)
        _insert(matrix, FLOW, _end(5), None, issue='2021-01-01')
        _insert(matrix, FLOW, _end(9), -1, issue='2021-01-01')
        _insert(matrix, FLOW, _END, Decimal('13.25'), issue='2021-01-01')
        assemble(matrix, ())
        assert matrix.facts(FLOW, ROW, 'quarterly') == {
            _end(3): None, _end(6): None, _end(9): None, _END: Decimal('34.25')}
        assert matrix.facts(FLOW, ROW, 'annual') == {_END: None}
        assert matrix.facts(FLOW, OTHER, 'annual') == {_END: 76}
        assert matrix.facts(STOCK, ROW, 'annual') == {}
        assert matrix.coverage['quarterly'][STOCK]['latest'] == '2020-09-30'
        assert matrix.coverage['annual'][STOCK]['latest'] == ''
        assert matrix.coverage['monthly'][FLOW]['statuses']['parse_error'] == 1
        assert matrix.coverage['quarterly'][FLOW]['statuses']['incomplete'] == 3
        missing, = matrix.db.execute(
            "SELECT missing FROM periods WHERE frequency='annual' AND metric=? AND territory=?", (FLOW, ROW)
        ).fetchone()
        assert json.loads(missing) == ['2020-02-29', '2020-05-31', '2020-09-30']


def test_annual_and_quarterly_books_must_agree_with_raw_intervals(tmp_path):
    with closing(Matrix(tmp_path, 'ru-core', _END, 'test', lambda: None)) as matrix:
        for month in range(1, 13):
            _insert(matrix, FLOW, _end(month), month)
        assemble(matrix, ())
        # Corrupt the projected ledger itself. A pure serialization round trip would accept this.
        matrix.db.execute("UPDATE periods SET number='12' WHERE day='2020-12-31'")
        for role in ('quarterly', 'annual'):
            with pytest.raises(ValueError, match='Unexpected value or format'):
                render(matrix, role, checkpoint=matrix.checkpoint)


def test_full_edition_matches_audit_calendar_values_and_frequency_specific_evidence(tmp_path):
    end = date(2026, 11, 30)
    with closing(Matrix(tmp_path, 'ru-macro', end, 'test', lambda: None)) as matrix:
        first = matrix.territories[0].row_id
        for month in range(1, 13):
            _insert(matrix, FLOW, _end(month), month, row=first)
        for key, value in (('mom', 104), ('yoy', 105), ('ytd', 102)):
            _insert(matrix, 'industrial_production.' + key, _END, value, row=first)
        day = date(2025, 12, 10)
        source = Source('fns.sme', '', 'records', 'sample.csv', day.isoformat(), None, day)
        sink = Sink(matrix, source, len(matrix.sources))
        for label, code in (('Архангельская область', '29'), ('Тюменская область', '72')):
            assert sink.row(label, code=code, as_of=day, role='region') is None
        totals = assemble(matrix, ())
        members = delivery(matrix, tmp_path, 'partial', totals)
    descriptor = json.loads(members[INDEX_NAME])
    coverage = json.loads(members['coverage.json'])
    assert {item['code'] for item in coverage['unresolved']} == {'29', '72'}
    assert all(item['reason'] == 'perimeter_required' and item['target'] == 'fns.sme'
               and item['as_of'] == '2025-12-10' for item in coverage['unresolved'])
    assert totals['sheets_per_book'] == {'monthly': 93, 'quarterly': 91, 'annual': 92}
    assert [totals['books'][k]['values'] for k in BOOK_NAMES] == [14, 4, 2]
    for role, slug, size, last, ipp in (
        ('monthly', 'мес', 84, 12, {'ИПП_кПредМес': 104, 'ИПП_кГоду': 105}),
        ('quarterly', 'кв', 28, 33, {}),
        ('annual', 'год', 7, 78, {'ИПП_годКГоду': 102}),
    ):
        plan = descriptor['measures'][role]
        assert len(descriptor['axes'][role]) == size
        assert set(coverage['coverage'][role]) == {s['metric_id'] for s in plan}
        index = descriptor['axes'][role].index('2020-12-31') + 3
        with closing(load_workbook(BytesIO(members[BOOK_NAMES[role]]), read_only=True)) as book:
            assert book.sheetnames == [TOC] + [s['name'] for s in plan]
            assert len(book.sheetnames) == totals['sheets_per_book'][role]
            links = [row[0] for row in book[TOC].values if row[3] == 'Открыть источник']
            assert links == [spec['title'] for spec in plan]
            assert book[f'Выд_ЮЛИП_{slug}_все'].cell(7, index).value == last / 1000
            indexes = {s: book[s].cell(7, index).value for s in book.sheetnames if s.startswith('ИПП_')}
            assert indexes == ipp
    with gzip.open(members['observations.jsonl.gz'], 'rt', encoding='utf-8') as stream:
        evidence = [json.loads(row) for row in stream]
    annual, = [r for r in evidence if r['frequency'] == 'annual' and r['metric_id'] == FLOW]
    assert annual['value'] == '78' and annual['period_start'] == '2020-01-01'
    assert annual['period'] == '2020-12-31' and annual['method'] == 'sum'
    assert not annual['missing'] and len(annual['inputs']) == 12


def test_denominators_follow_each_frequency_geography_and_supported_edition(tmp_path):
    with closing(Matrix(tmp_path, 'ru-macro', date(2026, 11, 30), 'test', lambda: None)) as matrix:
        metric = 'project_finance.weighted_rate_federal_district_percent'
        district = next(r for r in matrix.territories if r.kind == 'federal_district')
        _insert(matrix, metric, _end(12, 2025), 10, row=district.row_id)
        _insert(matrix, metric, _end(11, 2026), 11, row=district.row_id)
        _insert(matrix, RELEASE, _END, None, status='not_applicable')
        assemble(matrix, ())
        for role, size, last, applied in (
            ('monthly', 47, '2026-11-30', 2),
            ('quarterly', 15, '2025-12-31', 1),
            ('annual', 3, '2025-12-31', 1),
        ):
            coverage = matrix.coverage[role]
            assert coverage[metric]['required'] == 8 * size
            assert coverage[metric]['satisfied'] == applied
            assert coverage[metric]['latest'] == last
            assert coverage[metric]['source_date'] == '2026-11-30'
            # Every December from 2019 through 2025 is in scope. January
            # 2026 remains a visible gap when no reviewed body is available.
            assert [day.year for day in matrix.axes[role] if day.month == 12] == list(range(2019, 2026))
            assert coverage['population.permanent']['required'] == 87 * 7
            assert coverage['fns.1yur.all.bankruptcy_proceedings']['required'] < (
                coverage['fns.1yur.all.not_ceased']['required'])
        # Monthly releases require all component months of each aggregate.
        assert matrix.coverage['monthly'][RELEASE]['required'] == 94 * 5
        assert matrix.coverage['quarterly'][RELEASE]['required'] == 94
        assert matrix.coverage['annual'][RELEASE]['required'] == 0
        assert matrix.coverage['monthly']['industrial_production.mom']['required'] == 96 * 81
