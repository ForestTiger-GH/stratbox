"""Equivalence of the 64 regional CBR positions and their independent record receipts."""
from collections import Counter
from contextlib import closing
from dataclasses import replace
from datetime import date
from decimal import Decimal
from hashlib import sha256
from io import BytesIO
from itertools import zip_longest
import json
import os
from pathlib import Path

from openpyxl import load_workbook
import pytest

from stratbox.actions.products.regional_mart.periods.assembly import assemble
from stratbox.actions.products.regional_mart.periods.catalog import CORP, RETAIL, sheets_for
from stratbox.actions.products.regional_mart.periods.evidence import Matrix, Source
from stratbox.actions.products.regional_mart.periods.inputs.finance import TARGETS
from stratbox.domains.russia.cbr.common.workbooks import BOOKS
from stratbox.sdk import DataSpace
from stratbox.sdk.analytical import cbr_workbooks as books
from stratbox.sdk.analytical.regional.inputs import sources, validate_pinned

from tests.integration.standard_routes.test_regional_finance import (
    OPENING, RF, _AXES, _debt_tabs, _history, _matrix, _source, debt, issuance,
)


_CUTOFF = date(2020, 2, 1)
_ISSUE = date(2020, 1, 1)
_SERIES = CORP + 'corp_debt_subj'
_METRICS = {sheet.metric_id for sheet in sheets_for() if sheet.targets[0] in TARGETS}


def _balances(prefix='', *, disputed=False):
    # The original direct-reader fixture assigns ascending numbers to tabs.
    # This fixture also exercises the paired arrears and principal checks.
    workbook = load_workbook(BytesIO(_history(_debt_tabs(prefix))))
    for tab in workbook.worksheets:
        if 'проср' in tab.title:
            tab['B3'] = 9999 if disputed else 0
            tab['C3'] = 5
    output = BytesIO()
    workbook.save(output)
    return output.getvalue()


def _publications(folder):
    for suffix, prefix in (('corp_debt_subj', ''), ('sme_debt_subj_f', 'МСП '), ('sme_debt_subj_i', 'ИП ')):
        yield _source(folder, CORP + suffix, _balances(prefix))
        yield _source(folder, CORP + suffix.replace('debt', 'new_loans'),
                      _history([prefix + axis for axis in _AXES], flow=True))
    yield _source(folder, RETAIL + 'mortgage_debt_ind', _balances())
    yield _source(folder, RETAIL + 'new_loans_ind', _history(_AXES, flow=True))
    for key in ('funds_clients', 'funds_org', 'dep_corp', 'dep_ind', 'dep_ind_no_escrow',
                'dep_entrepreneur', 'escrow_accounts'):
        axes = ('в рублях',) if key == 'escrow_accounts' else _AXES
        yield _source(folder, 'cbr.funding.' + key, _history(axes))
    yield _source(folder, CORP + 'debt_0105a',
                  debt(report_date='01.01.2020', kemerovo_name='Кемеровская область - Кузбасс'),
                  '01_05_A_Debt_corp_20200101.xlsx', _ISSUE)
    yield _source(folder, CORP + 'issuance_0104a', issuance(date_text='Декабрь 2019'),
                  '01_04_A_New_loans_corp_20200101.xlsx', _ISSUE)


def _records(space, original):
    book = BOOKS[original.target]
    calculated = tuple('apk.' + k for k in book.roles if book.layout == 'X')
    request = books.request(original.target, issue=original.issue, tables=book.roles + calculated,
                            material=original.data(), filename=original.name, retain=('records',))
    with space.run(request) as run:
        assert run.outcome == 'succeeded', (original.target, run.coverage())
        tables = tuple(run.goal(k).output('dataset') for k in calculated or book.roles)
    assert len({table.edition for table in tables}) == 1
    shell = replace(original, role='records', schema='statistical_csv', source_sha256=tables[0].edition)
    if calculated:
        return [replace(shell, table=t) for t in tables]
    return [replace(shell, table=tables)]


def _comparison(folder, inputs, refs=()):
    folder.mkdir()
    with closing(_matrix(folder)) as matrix:
        assemble(matrix, inputs)
        assert not matrix.rejected and not matrix.unresolved
        assert len(_METRICS) == 64
        assert all(matrix.facts(metric, RF)[OPENING] is not None for metric in _METRICS)
        assert matrix.facts('credit.apk.issued.total', RF)[OPENING] == 174
        assert matrix.facts('credit.apk.debt.rub', RF)[OPENING] == 40
        cells = {}
        by_key = {r.key: r.metadata['descriptor']['table'] for r in refs}
        for metric, area, point, value, status, origin, _, as_of, method, _ in matrix.db.execute(
                'SELECT * FROM cells'):
            cells[metric, area, point] = (None if value is None else Decimal(value), status, as_of, method)
            if refs:
                # The origin points to this exact sibling, including each of the 55 direct roles.
                expected = ('balance.' + metric.split('.')[-1] if metric.startswith('funding.')
                            else metric.removeprefix('credit.') if metric.startswith('credit.apk.')
                            else '.'.join(metric.split('.')[-2:]))
                assert by_key[matrix.sources[origin].key] == expected
        if refs:
            assert len(matrix.sources) == len(by_key) == 64
        assert {k[0] for k in cells} == _METRICS
        assert {'suppressed', 'observed', 'calculated'} <= {item[1] for item in cells.values()}
        query = 'SELECT * FROM periods ORDER BY frequency,metric,territory,day'
        periods = tuple((*row[:5], None if row[5] is None else Decimal(row[5]), *row[6:])
                        for row in matrix.db.execute(query))
        return cells, periods, matrix.coverage


def test_all_64_positions_preserve_values_gaps_and_periods_after_restart(tmp_path, monkeypatch):
    original = list(_publications(tmp_path))
    assert {s.target for s in original} == TARGETS and len(original) == 17
    expected = _comparison(tmp_path / 'from-workbooks', original)
    root = tmp_path / 'space'
    with DataSpace.open(root, mode='offline') as space:
        memory = [item for source in original for item in _records(space, source)]
        assert len(space.store.list('records')) == 73
        assert not space.store.list('originals')
        assert _comparison(tmp_path / 'in-memory', memory) == expected
    for source in original:
        source.path.unlink()
    with DataSpace.open(root, mode='offline') as space:
        opened = Counter()
        read = type(space).open_records

        def counted(self, ref, **kwargs):
            opened[ref.key] += 1
            return read(self, ref, **kwargs)

        monkeypatch.setattr(type(space), 'open_records', counted)
        refs, inputs = sources(space, sorted(TARGETS), _CUTOFF, None)
        assert not opened and len(refs) == 64
        assert Counter(r.metadata['profile_id'] for r in refs) == {
            'cbr.sheet.native': 55, 'cbr.industry.derived': 9}
        assert _comparison(tmp_path / 'cold', inputs, refs) == expected
        assert opened == Counter(r.key for r in refs)
        assert not space.store.list('originals') and len(space.store.list('records')) == 73


def test_pending_correction_cannot_restore_an_old_worksheet_or_reinterpret_its_original(tmp_path):
    with DataSpace.open(tmp_path, mode='offline') as space:
        for rejected in (False, True):
            request = books.request(_SERIES, tables=('overdue.rub',), material=_balances(disputed=rejected),
                                    retain=('originals', 'records') if rejected else ('records',))
            with space.run(request) as run:
                assert run.outcome == 'succeeded', run.coverage()
                table = run.goal('overdue.rub').output('dataset')
                assert bool(table.coverage.pending_controls) is rejected
            refs, _ = sources(space, (_SERIES,), _CUTOFF, None)
            if not rejected:
                assert len(refs) == 1
                snapshot = space.store.snapshot(refs, metadata={'purpose': 'regional'})
            else:
                assert not refs
                previous, _ = sources(space, (_SERIES,), _CUTOFF, snapshot)
                assert previous[0].metadata['edition'] != table.edition
                mixed = (*previous, *space.inventory(_SERIES, role='originals'))
                with pytest.raises(ValueError, match='conflicting_sheet_edition'):
                    validate_pinned(mixed, (_SERIES,), _CUTOFF, None)


def _publisher_inputs(manifest):
    rows = json.loads(manifest.read_text(encoding='utf-8'))
    assert len(rows) == 17 and {row['series'] for row in rows} == TARGETS
    inputs = []
    for row in rows:
        series, issue = row['series'], row['issue']
        path = manifest.parent / row['file']
        assert sha256(path.read_bytes()).hexdigest() == row['sha256']
        day = None if BOOKS[series].rolling else date.fromisoformat(issue)
        assert day is not None or issue == 'rolling'
        inputs.append(Source(series, '', 'originals', path.name, issue, path, day))
    dates = {source.day for source in inputs if source.day}
    assert len(dates) == 1
    cutoff, = dates
    assert cutoff.day == 1
    return inputs, cutoff


def _publication_matrix(directory, cutoff, inputs):
    from datetime import timedelta
    directory.mkdir()
    with closing(Matrix(directory, 'ru-core', cutoff - timedelta(days=1), 'publisher', lambda: None)) as matrix:
        assemble(matrix, inputs)
        assert not matrix.rejected and not matrix.unresolved, (matrix.rejected, matrix.unresolved)
        assert {k for k, in matrix.db.execute('SELECT DISTINCT metric FROM cells')} == _METRICS
        assert len(_METRICS) == 64
        matrix.db.commit()
        return matrix.coverage


def _compare_rows(left, right, table, query):
    # Compare in key order without loading both historical ledgers into memory.
    import sqlite3

    def comparable(row):
        return (*row[:5], None if row[5] is None else Decimal(row[5]), *row[6:])

    with closing(sqlite3.connect(left / 'matrix.sqlite')) as a, closing(sqlite3.connect(right / 'matrix.sqlite')) as b:
        count = 0
        for expected, actual in zip_longest(a.execute(query), b.execute(query)):
            assert expected is not None and actual is not None, (table, count)
            assert comparable(expected) == comparable(actual), (table, expected, actual)
            count += 1
        assert count
        return count


@pytest.mark.skipif(not os.environ.get('STRATBOX_CBR_REGIONAL_CASES'), reason='No regional publisher corpus supplied')
def test_regional_publisher_parity(tmp_path, record_property):
    originals, cutoff = _publisher_inputs(Path(os.environ['STRATBOX_CBR_REGIONAL_CASES']))
    direct, replay = tmp_path / 'direct', tmp_path / 'cold'
    coverage = _publication_matrix(direct, cutoff, originals)
    root = tmp_path / 'space'
    with DataSpace.open(root, mode='offline') as space:
        for original in originals:
            _records(space, original)
        assert len(space.store.list('records')) == 73 and not space.store.list('originals')
    with DataSpace.open(root, mode='offline', create=False) as space:
        refs, inputs = sources(space, sorted(TARGETS), cutoff, None)
        assert len(refs) == 64
        assert all(r.role == 'records' for r in refs)
        assert _publication_matrix(replay, cutoff, inputs) == coverage
    record_property('cells', _compare_rows(direct, replay, 'cells',
        'SELECT metric,territory,day,status,asof,number,method FROM cells ORDER BY metric,territory,day'))
    record_property('periods', _compare_rows(direct, replay, 'periods',
        'SELECT * FROM periods ORDER BY frequency,metric,territory,day'))
