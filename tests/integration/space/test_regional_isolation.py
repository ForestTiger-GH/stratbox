"""Only an unsupported original may become a documented gap in a regional edition."""
from contextlib import closing
from datetime import date
import gzip
import json
import sqlite3

import pytest

from stratbox.actions.products.regional_mart.periods.catalog import ESCROW, POPULATION
from stratbox.actions.products.regional_mart.periods.evidence import Matrix, Source
from stratbox.actions.products.regional_mart.contracts import INDEX_NAME
from stratbox.sdk import DataSpace
from stratbox.sdk.analytical.execution.progress import TaskCancelled
from stratbox.shared.errors import StratboxValueError
from tests.integration.standard_routes.test_regional_economy import project_finance_workbook


_METRIC = 'project_finance.escrow_balance_mln_rub'
_DAY = date(2026, 7, 31)
_UNKNOWN = 'cbr.escrow_table_unresolved'


def test_one_unreviewed_html_keeps_the_other_issues_and_their_provenance(tmp_path):
    html = b'<html><table><tr><th>id</th><th>area</th><th>new field</th></tr></table></html>'
    options = dict(profile='ru-macro', as_of='2026-08-15', prepare='local')
    with DataSpace.open(tmp_path, mode='offline') as space:
        bad, = space.capture(ESCROW, '2026-07-01', html, filename='01072026.html')
        empty = space.run('regional_mart', **options)
        assert empty.outcome == 'failed' and not empty.downloads()
        assert ESCROW in empty.manifest['missing']
        rejected = [dict(target=ESCROW, issue='2026-07-01', name='01072026.html',
                         code=_UNKNOWN, key=bad.key, sha256=bad.sha256, condition='')]
        assert empty.manifest['rejected'] == rejected
        good, = space.capture(ESCROW, '2026-08-01', project_finance_workbook(), filename='01082026.xlsx')
        strict = space.run('regional_mart', allow_partial=False, **options)
        assert strict.outcome == 'failed' and not strict.product_refs
        assert strict.manifest['rejected'] == rejected and strict.manifest['metrics']['values'] > 0
        assert not (tmp_path / 'wiki').exists()

        result = space.run('regional_mart', **options)
        assert result.outcome == 'partial'
        assert len(result.downloads()) == 3 and result.manifest['scope'] == 'ru-macro-partial'
        assert ESCROW not in result.manifest['missing']
        assert result.manifest['metrics']['rejected'] == 1
        assert result.manifest['rejected'] == rejected and any(_UNKNOWN in msg for msg in result.manifest['warnings'])
        assert space.read(bad) == html
        assert not result.original_refs
        retained, = result.records_refs
        assert retained.metadata['source_sha256'] == good.sha256
        private = {r.member: r for r in result.product_refs}
        coverage = json.loads(space.read(private['coverage.json']))
        index = json.loads(space.read(private[INDEX_NAME]))
        assert coverage['rejected'] == index['rejected'] == rejected
        assert [s['key'] for s in index['sources']] == [retained.key]
        lines = gzip.decompress(space.read(private['observations.jsonl.gz'])).splitlines()
        monthly = [r for r in map(json.loads, lines) if r['frequency'] == 'monthly']
        assert monthly and {r['source_index'] for r in monthly} == {0}
        assert {r['period'] for r in monthly} == {'2026-07-31'}

        repeat = space.run('regional_mart', **options)
        assert repeat.manifest.get('reused_from') == result.run_id
        assert repeat.manifest['rejected'] == rejected
        strict_again = space.run('regional_mart', allow_partial=False, **options)
        assert strict_again.outcome == 'failed' and not strict_again.downloads()
        assert all(path.is_file() for path in result.downloads())


def test_issue_rollback_undoes_inserts_revisions_and_diagnostics(tmp_path):
    samples = [Source(ESCROW, '', 'originals', f'{i}.xlsx', f'2026-0{i}-01', tmp_path)
               for i in (6, 7, 8)]
    with closing(Matrix(tmp_path, 'ru-macro', _DAY, 'test', lambda: None)) as matrix:
        row, other = (r.row_id for r in matrix.territories[:2])

        def extract(source, sink):
            if source is samples[0]:
                sink.emit(_METRIC, row, _DAY, 12, coordinate='A1')
                sink.warn('retained')
            elif source is samples[1]:
                sink.emit(_METRIC, row, _DAY, 30, coordinate='B1')
                sink.emit(_METRIC, other, _DAY, 45, coordinate='B2')
                sink.warn('discarded')
                sink.row('Unknown location', as_of=_DAY)
                raise StratboxValueError('cbr.escrow_source_invalid', context={'condition': 'unexpected_row'})
            else:
                assert sink.ordinal == 1
                assert not matrix.facts(_METRIC, other)
                sink.emit(_METRIC, other, _DAY, 67, coordinate='C2')

        matrix.ingest(samples, extract, isolate_layouts=True)
        assert matrix.sources == [samples[0], samples[2]]
        assert matrix.facts(_METRIC, row) == {_DAY: 12}
        assert matrix.facts(_METRIC, other) == {_DAY: 67}
        assert matrix.messages == {'retained': 1} and not matrix.unresolved
        assert [r['condition'] for r in matrix.rejected] == ['unexpected_row']


@pytest.mark.parametrize('error', (
    TaskCancelled(), OSError('storage unavailable'), sqlite3.OperationalError('database full'),
    ValueError('Input changed during regional extraction'), ValueError('Conflicting regional observations'),
    StratboxValueError(_UNKNOWN, outcome='cancelled'), StratboxValueError('cbr.escrow_source_mismatch'),
    StratboxValueError('cbr.escrow_table_ambiguous'),
    StratboxValueError('cbr.corporate_table_invalid', context={'condition': 'digest_mismatch'}),
    StratboxValueError('cbr.escrow_source_invalid', context={'condition': 'indicator_duplicate'}),
))
def test_isolation_never_downgrades_conflicts_integrity_or_system_errors(tmp_path, error):
    with closing(Matrix(tmp_path, 'ru-macro', _DAY, 'test', lambda: None)) as matrix:
        source = Source(ESCROW, '', 'originals', 'issue.xlsx', '2026-08-01', tmp_path)
        row = matrix.territories[0].row_id

        def extract(item, sink):
            sink.emit(_METRIC, row, _DAY, 1, coordinate='A1')
            raise error

        with pytest.raises(type(error)) as failure:
            matrix.ingest([source], extract, isolate_layouts=True)
        assert failure.value is error
        assert not matrix.sources and not matrix.rejected and not matrix.facts(_METRIC, row)


@pytest.mark.parametrize(('target', 'code'), (
    ('fns.1yur', 'fns.source.indicator_number_row_unresolved'),
    (POPULATION, 'rosstat.population_layout_unsupported'),
))
def test_unreviewed_native_layout_is_distinct_from_invalid_retained_records(tmp_path, target, code):
    def extract(item, sink):
        raise StratboxValueError(code)

    with closing(Matrix(tmp_path, 'ru-macro', _DAY, 'test', lambda: None)) as matrix:
        sample = Source(target, '', 'originals', 'input.xlsx', '2024', tmp_path)
        matrix.ingest([sample], extract, isolate_layouts=True)
        assert [r['code'] for r in matrix.rejected] == [code]
        record = Source(target, 'source-observations.v1', 'records', 'input.csv', '2024', tmp_path)
        with pytest.raises(StratboxValueError):
            matrix.ingest([record], extract, isolate_layouts=True)
        assert len(matrix.rejected) == 1 and not matrix.sources
