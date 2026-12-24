"""End-to-end country evidence with an independent, small regional matrix."""
from calendar import monthrange
from contextlib import closing
from datetime import date
from decimal import Decimal
import gzip
from io import BytesIO
import json

from openpyxl import load_workbook
import pytest

from stratbox.actions.products.economic_marts import country, national, regional, runtime
from stratbox.actions.products.regional_mart.contracts import DEFAULT_PROFILE
from stratbox.actions.products.regional_mart.periods.assembly import assemble
from stratbox.actions.products.regional_mart.periods.evidence import Matrix, Source

END = date(2019, 12, 31)
AS_OF = date(2026, 12, 24)
FLOW = 'credit.sme_ip.issued.source_fx'
STOCK = 'credit.apk.debt.total'
OTHER = 'credit.corp.debt.total'
MOM = 'industrial_production.mom'
YTD = 'industrial_production.ytd'
OBS = 'observations.jsonl.gz'


@pytest.fixture(scope='module')
def ledger(tmp_path_factory):
    tmp = tmp_path_factory.mktemp('country')
    with closing(Matrix(tmp, DEFAULT_PROFILE, END, 'fixture', lambda: None, as_of=AS_OF)) as matrix:
        def add(key, day, value, method='direct', status='observed', row=country.COUNTRY):
            i = len(matrix.sources)
            name = f'{i}.csv'
            matrix.sources.append(Source(matrix.bindings[key][0], 'source-observations.v1', 'records',
                                         name, day.isoformat(), tmp / name, key=name, sha256=f'{i:064x}'))
            matrix.put(key, row.row_id, day, value, status, i, 'R1C1', day, method, '')

        for month in range(1, 13):
            add(FLOW, date(2019, month, monthrange(2019, month)[1]), 0 if month == 12 else 12)
        add(MOM, END, '85.3', 'previous_month')
        add(YTD, END, '101.1', 'same_year_to_date_previous_year')
        add(STOCK, END, '1234.56', 'industry_apk', 'calculated')
        add(OTHER, END, '3200', row=next(row for row in matrix.territories if row.kind != 'country'))
        assemble(matrix, ())
        gaps = BytesIO()
        regional._gaps(matrix, gaps)
        matrix.export(tmp / 'obs.gz')
        evidence = {OBS: (tmp / 'obs.gz').read_bytes(), 'gaps.jsonl.gz': gzip.compress(gaps.getvalue())}
        tables = [dict(target=s.target, issue=s.issue, path=s.key, sha256=s.sha256) for s in matrix.sources]
        audit = dict(sources=[(s.key, s.issue, s.sha256) for s in matrix.sources])
        return tables, audit, evidence


def test_regional_only_union_and_calendar(ledger):
    tables, audit, evidence = ledger
    selection = country.project(tables, END, AS_OF, audit, evidence, lambda: None)
    facts, coverage, trace = selection
    assert OTHER in trace['excluded'] and OTHER not in coverage['monthly']
    assert facts[STOCK, 'monthly', END] == (Decimal('1.23456'), 'calculated')
    assert facts[FLOW, 'monthly', END][0] == 0
    assert coverage['monthly'][FLOW]['latest'] == END.isoformat()
    assert facts[FLOW, 'quarterly', END][0] == Decimal('0.024')
    assert facts[FLOW, 'annual', END][0] == Decimal('0.132')
    assert (MOM, 'annual', END) not in facts and (YTD, 'monthly', END) not in facts
    books, report = national.render(tables, END, lambda: None, selection)
    assert [r['key'] for r in report['layout']] == [MOM, YTD, STOCK, FLOW]
    positions = {r['key']: r['row'] for r in report['layout']}
    with closing(load_workbook(BytesIO(books[national.BOOK]))) as book:
        home, month, quarter, year = book.worksheets
        assert 'за период' in home.cell(positions[FLOW], 1).value
        assert [sheet.cell(positions[FLOW], 5).value for sheet in (month, quarter, year)] == [0, 0.024, 0.132]
        assert [sheet.cell(positions[YTD], 5).value for sheet in (month, quarter, year)] == [None, None, 101.1]
        assert month.cell(positions[MOM], 5).value == 85.3
        assert month.cell(positions[STOCK], 5).value == 1.23456
    with pytest.raises(ValueError, match='Missing country'):
        national.render(tables, END, lambda: None)
    with pytest.raises(ValueError, match='No national records'):
        national.render(tables, END, lambda: None, ({}, {role: {} for role in national.TABS}, {}))


@pytest.mark.parametrize('bad', ['duplicate', 'method', 'inputs', 'start', 'unknown', 'origin', 'drop', 'empty_gaps'])
def test_bad_provenance_cannot_be_treated_as_available_data(ledger, bad):
    tables, audit, evidence = ledger
    rows = list(map(json.loads, gzip.decompress(evidence[OBS]).splitlines()))
    index = next(r for r in rows if r['metric_id'] == MOM)
    flow = next(r for r in rows if r['metric_id'] == FLOW and r['frequency'] == 'quarterly')
    if bad == 'duplicate':
        rows.append(index)
    elif bad == 'method':
        index['method'] = 'same_year_to_date_previous_year'
    elif bad == 'inputs':
        flow['inputs'].pop()
    elif bad == 'start':
        flow['period_start'] = '2019-01-01'
    elif bad == 'unknown':
        index['metric_id'] = 'unregistered'
    elif bad == 'origin':
        index['source_index'] = 0
    elif bad == 'drop':
        rows.remove(index)
    elif bad == 'empty_gaps':
        evidence = {**evidence, 'gaps.jsonl.gz': gzip.compress(b'')}
    data = gzip.compress(b''.join((json.dumps(r) + '\n').encode() for r in rows))
    with pytest.raises(ValueError):
        country.project(tables, END, AS_OF, audit, {**evidence, OBS: data}, lambda: None)


def test_wrong_snapshot_rejected_before_render(ledger):
    tables, audit, evidence = ledger
    records = dict(tables=tables, through='2019-12-01', as_of=str(AS_OF))
    with pytest.raises(ValueError, match='mismatched'):
        runtime._country(dict(regional_snapshot='other', regional_audit=audit, regional_evidence=evidence),
                         records, 'selected', lambda: None)
    with pytest.raises(ValueError, match='omits selected'):
        country.project(tables, END, AS_OF, {'sources': audit['sources'][:-1]}, evidence, lambda: None)
