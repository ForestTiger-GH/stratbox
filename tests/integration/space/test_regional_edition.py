"""Managed edition boundaries, proof of selected revisions and no implicit history."""
from contextlib import closing
from datetime import date
from decimal import Decimal
from io import BytesIO
import gzip
from hashlib import sha256
import json

from openpyxl import load_workbook
import pytest

from stratbox.actions.products.regional_mart.assembly import _prepared
from stratbox.actions.products.regional_mart.catalog import BANK, CORP, OPENING, sheets_for
from stratbox.actions.products.regional_mart.evidence import Matrix, Source
from stratbox.actions.products.regional_mart.profile import BOOK_NAMES, INDEX_NAME, PREPARED_SCHEMA
from stratbox.actions.products.regional_mart.workbooks import render
from stratbox.sdk import DataSpace
from stratbox.sdk._regional_inputs import sources
from stratbox.shared.reference.geography import ROWS, registry_digest

from tests.integration.space.test_regional_archive import _LEGAL, _PEER, _write
from tests.integration.standard_routes.test_regional_finance import _debt_tabs, _history

_AS_OF = date(2026, 12, 17)
_RUSSIA = ROWS[0].row_id
_SME = 'fns.sme.cnt_total'
_BANK = 'offices.bank.1481.stationary'


def test_empty_root_and_strict_runs_publish_nothing_even_after_partial_admission(tmp_path):
    with DataSpace.open(tmp_path, mode='offline') as space:
        result = space.run('regional_mart', as_of=_AS_OF)
        assert result.outcome == 'failed' and not result.downloads()
        assert len(result.manifest['missing']) == 30
        assert not (tmp_path / 'originals').exists() and not (tmp_path / 'wiki').exists()
        _write(tmp_path / 'regional-archive/2026-12-01_1-YUR.csv', _LEGAL)
        result = space.run('regional_mart', as_of=_AS_OF, allow_partial=False)
        assert result.outcome == 'failed' and result.manifest['metrics']['values'] == 3
        assert not result.product_refs and not (tmp_path / 'wiki').exists()
        for options in ({'profile': 'unknown'}, {'date_from': '2024-01-01'}, {'as_of': _AS_OF, 'date_to': '2026-12-31'},
                        {'allow_partial': 'yes'}, {'prepare': 'any'}, {'office_policy': 'project'}):
            with pytest.raises(ValueError):
                space.run('regional_mart', **options)


def test_partial_archive_replay_keeps_date_axes_and_exact_books_after_later_intake(tmp_path):
    _write(tmp_path / 'regional-archive/2026-12-01_1-YUR.csv', _LEGAL)
    _write(tmp_path / 'regional-archive/2026-11-16_OFFICES.csv', _PEER)
    with DataSpace.open(tmp_path, mode='offline') as space:
        handle = space.submit('regional_mart', as_of=_AS_OF, profile='ru-core')
        result = handle.result(timeout=120)
        assert handle.progress().status == 'partial'
        assert result.outcome == 'partial' and result.manifest['scope'] == 'ru-core-partial'
        assert [p.name for p in result.downloads()] == list(BOOK_NAMES.values())
        assert len(result.files(role='workbook')) == 3
        assert result.manifest['metrics']['values'] == 3
        assert result.manifest['metrics']['sheets_per_book'] == 132
        repeat = space.run('regional_mart', as_of=_AS_OF, profile='ru-core')
        assert repeat.manifest.get('reused_from') == result.run_id
        assert repeat.snapshot_id == result.snapshot_id and repeat.files() == result.files()
        assert repeat.outcome == 'partial'
        strict = space.run('regional_mart', as_of=_AS_OF, profile='ru-core', allow_partial=False)
        assert strict.outcome == 'failed' and not strict.product_refs
        expected_paths = result.downloads()
        root = expected_paths[0].parent
        assert root == tmp_path / 'wiki/regional-mart/ru-core-partial/e000001'
        descriptor = json.loads((root / INDEX_NAME).read_bytes())
        assert descriptor['registry_sha256'] == registry_digest()
        registry = tmp_path / '_registry/dictionaries/geography' / registry_digest() / 'regional.json'
        assert sha256(registry.read_bytes()).hexdigest() == registry_digest()
        for name, digest in descriptor['sha256'].items():
            assert sha256((root / name).read_bytes()).hexdigest() == digest
        with gzip.open(root / 'observations.jsonl.gz', 'rt', encoding='utf-8') as stream:
            observations = [json.loads(row) for row in stream]
        assert len(observations) == 4
        bank, = (r for r in observations if r['metric_id'] == _BANK)
        assert bank['period'] == '2026-11-16'
        for role, size in zip(BOOK_NAMES, (84, 28, 7)):
            assert descriptor['axes'][role][0] == OPENING.isoformat()
            assert len(descriptor['axes'][role]) == size
        _write(tmp_path / 'regional-archive/2026-11-30_OFFICES.csv', _PEER)
        space.import_regional_archive(tmp_path / 'regional-archive')
        with pytest.raises(ValueError, match='pinned'):
            space.run('regional_mart', profile='ru-macro', snapshot_id=result.snapshot_id)
    with DataSpace.open(tmp_path, mode='rebuild') as space:
        reopened = space.open_result('regional_mart', result.run_id)
        again = space.run('regional_mart', snapshot_id=reopened.snapshot_id)
        assert reopened.downloads() == again.downloads() == expected_paths
        assert again.snapshot_id == reopened.snapshot_id


def test_single_period_cannot_hide_its_complete_parent(tmp_path):
    with DataSpace.open(tmp_path, mode='offline') as space:
        target = CORP+'corp_debt_subj'
        body = _history(_debt_tabs())
        original, = space.capture(target, 'rolling', body, filename='debt.xlsx')
        space.capture(target, 'rolling', b'filtered', role='records', filename='filtered.csv',
                      parent=original, metadata={'schema': 'source-observations.v1',
                                                'period_selection': ['2020-01-01']})
        refs, series = sources(space, (target,), _AS_OF, None)
        assert refs == (original,) and series[0].data() == body


def test_prepared_coordinates_preserve_perimeter_and_reject_false_zero(tmp_path):
    path = tmp_path / 'prepared.csv'
    sample = Source('fns.sme', PREPARED_SCHEMA, 'records', path.name, '2019-12-10', path, date(2019, 12, 10))
    head = ('geo_id,metric_id,unit,perimeter_id,value,status,source_coordinate\n'
            'iso3166-1-alpha2:RU,sme_entities,count,source-declared,')
    with closing(Matrix(tmp_path, 'ru-core', OPENING, 'test', lambda: None)) as matrix:
        for bad in ('56,structural_zero', '1,estimated', '0.5,observed', '5,suppressed',
                    '1e10000,observed', ',observed', 'oops,observed'):
            path.write_text(head + bad + ',A1\n')
            with pytest.raises(ValueError):
                matrix.ingest((sample,), _prepared)
        path.write_text(head + '0,structural_zero,A1\n')
        matrix.ingest((sample,), _prepared)
        assert matrix.facts(_SME, _RUSSIA) == {OPENING: Decimal(0)}


def test_newer_disclosure_can_withdraw_value_and_duplicates_are_not_silent(tmp_path):
    metric = 'industrial_production.mom'
    target = next(s for s in sheets_for('ru-macro') if s.metric_id == metric).targets[0]
    samples = [Source(target, '', 'originals', 'i.xlsx', issue, tmp_path) for issue in ('2026-06', '2026-08')]
    with closing(Matrix(tmp_path, 'ru-macro', _AS_OF, 'test', lambda: None)) as matrix:
        day = date(2026, 5, 31)
        matrix.sources.extend(samples)
        matrix.put(metric, _RUSSIA, day, 123, 'observed', 0, 'A1', day, 'direct', '123')
        with pytest.raises(ValueError, match='Conflicting'):
            matrix.put(metric, _RUSSIA, day, 123, 'observed', 0, 'A2', day, 'direct', '123')
        matrix.put(metric, _RUSSIA, day, None, 'suppressed', 1, 'A2', day, 'direct', '—')
        assert matrix.facts(metric, _RUSSIA)[day] is None


def test_archive_policy_only_uses_original_observations_and_honours_gaps(tmp_path):
    days = date(2026, 5, 26), date(2026, 7, 15), date(2026, 8, 3)
    samples = [Source(BANK, '', 'records', 'bank.csv', d.isoformat(), tmp_path, d) for d in days]
    with closing(Matrix(tmp_path, 'ru-full', _AS_OF, 'test', lambda: None)) as matrix:
        matrix.sources.extend(samples)
        area = ROWS[2].row_id
        for n in (0, 2):
            matrix.put(_BANK, area, days[n], n, 'observed', n, 'A2', days[n], 'direct', str(n))
        matrix.estimate_offices()
        assert len(matrix.sheets) == 147
        values = matrix.values(_BANK, area, matrix.axes['monthly'])
        assert values[-8:] == (None, 0, 0, 2, 2, 2, 2, 2)
        matrix.measure()
        matrix.sheets = tuple(s for s in matrix.sheets if s.metric_id == _BANK)
        body = render(matrix, 'monthly', checkpoint=lambda: None)
        with closing(load_workbook(BytesIO(body))) as wb:
            sheet = wb[matrix.sheets[0].name]
            assert 'перенос' in sheet['B4'].value
            cells = sheet[11]
            assert cells[-7].style_id != cells[-5].style_id
        assert matrix.db.execute("SELECT COUNT(*) FROM cells WHERE status='estimated' AND asof='2026-05-26'").fetchone()[0] == 2
