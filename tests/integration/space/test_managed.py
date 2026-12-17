"""Managed actions bind addresses once and keep each accepted input independently."""
from datetime import date
import json
from pathlib import Path
import shutil

import pytest

from stratbox.sdk import DataSpace
from tests.domains_target.fns.fixtures import encoded, fixture
from tests.integration.standard_routes.test_regional_mart import _fixture


@pytest.mark.parametrize('missing,partial,expected', [
    (False, False, 'succeeded'), (True, True, 'partial'), (True, False, 'failed')
])
def test_mart_uses_a_local_space_snapshot_and_publishes_only_complete_editions(tmp_path, missing, partial, expected):
    sample = tmp_path / 'fixture'
    entries = _fixture(sample, incomplete=missing)
    root = tmp_path / 'space'
    with DataSpace.open(root, mode='offline') as space:
        for record in entries:
            space.capture(record['series_id'], record['issue_id'], role='records',
                members={'regional/part-0001.csv': sample / record['relative_path']},
                metadata={'schema_id': record['schema_id']})
        result = space.run('regional_mart', profile='regional-mart-pilot-1',
                           date_from='2026-03-01', date_to='2026-03-31',
                           allow_partial=partial, scope='ru-monthly')
        assert result.outcome == expected, result.manifest.get('failure')
        if expected == 'failed':
            assert not result.product_refs and not result.downloads()
            return
        assert len(result.downloads()) == 3
        assert all(p.is_relative_to(root / 'wiki/regional-mart') for p in result.downloads())
        slot = 'ru-monthly-partial' if missing else 'ru-monthly'
        edition = space.open_edition('regional_mart', slot)
        assert any(ref.member == 'complete.json' for ref in edition)
        assert len(edition) == 5
        assert space.open_result('regional_mart', result.run_id).files() == result.files()
        assert not list((root / '.stratbox/staging').iterdir())


def test_no_side_effects_during_planning_and_no_rebinding(tmp_path):
    with DataSpace.open(tmp_path / 'one') as a, DataSpace.open(tmp_path / 'two') as b:
        plan = a.prepare('scenario.series.refresh', target='fns.sme', issue='2026-11-10')
        assert not a.store.list()
        with pytest.raises(ValueError, match='binding'):
            b.run(plan)
        with pytest.raises(ValueError, match='compute'):
            a.prepare('operation.series.acquire', target='fns.sme', destination='random')
        with pytest.raises(ValueError, match='registered'):
            a.prepare('operation.series.acquire', target='fns.unregistered')


def test_mixed_cascade_preserves_outputs_with_one_missing_delivery_and_no_remote_probe(tmp_path):
    class RejectNetwork:
        def exchange(self, *args, **kwargs):
            pytest.fail('A local collection caused a network call.')

        exchange_into = exchange

    day = '2026-11-10'
    root = tmp_path / 'first'
    with DataSpace.open(root, providers={'http': RejectNetwork()}) as space:
        incoming = space.incoming('fns.sme')
        (incoming / 'supplier.json').write_bytes(encoded(fixture()))
        plan = space.prepare('cascade.sources.refresh', members=[
            {'target': 'fns.sme', 'issue': day, 'product': True},
            {'target': 'fns.1yur', 'issue': '2026-11-01'},
        ])
        result = space.run(plan)
        assert result.outcome == 'failed' and not result.downloads()
        assert len(result.children) == 1
        assert result.records_refs and result.product_refs
        assert result.children[0].original_ref == result.original_ref
        assert 'fns/1yur' in result.manifest['failures'][0]['error']
        assert space.read('fns.sme', issue=day) == encoded(fixture())
        paths = result.manifest['space_members']
    shutil.copytree(root, tmp_path / 'second')
    with DataSpace.open(tmp_path / 'second', mode='offline') as space:
        result = space.open_result('cascade.sources.refresh', result.run_id)
        assert result.manifest['space_members'] == paths
        assert all(path.is_relative_to(space.root) for path in result.files(role=None))


def test_conflicting_manual_editions_and_nested_issue(tmp_path):
    with DataSpace.open(tmp_path) as space:
        day = '2026-11-10'
        folder = space.incoming('fns.sme', issue=day)
        data = encoded(fixture())
        (folder / 'first.json').write_bytes(data)
        (folder / 'second.json').write_bytes(data + b' ')
        with pytest.raises(ValueError, match='ambiguous'):
            space.admit('fns.sme', issue=day)
        assert not space.store.list()
        (folder / 'second.json').write_bytes(data)
        ref, = space.admit('fns.sme')
        assert space.read(ref) == data
        assert folder.relative_to(tmp_path).as_posix() == 'originals/russia/authorities/fns/sme/2026/2026-11-10'
        assert not list(tmp_path.rglob('incoming'))
        assert {candidate.path.name for candidate in space.inspect('fns.sme')} == {'first.json', 'second.json'}
        (folder / 'wrong.json').write_bytes(encoded(fixture(date(2026, 10, 10))))
        with pytest.raises(ValueError, match='conflict'):
            space.admit('fns.sme')
        assert space.resolve('fns.sme', issue=day) == ref


def test_submission_finishes_if_input_binding_fails(tmp_path):
    with DataSpace.open(tmp_path, mode='offline') as space:
        handle = space.submit('kep2', issue='2026-10')
        with pytest.raises(FileNotFoundError):
            handle.result(timeout=20)
        assert handle.done()
        assert handle.progress().status == 'failed'


def test_mart_receives_three_manual_sources_from_their_collection_folders(tmp_path):
    from tests.unit.cbr_escrow.test_replay import publication
    from tests.unit.cbr_offices.helpers import workbook, TERRITORY

    with DataSpace.open(tmp_path, mode='offline') as space:
        escrow = space.incoming('cbr.project_finance.escrow') / '01112026.xlsx'
        escrow.write_bytes(publication(period='01112026', region='г. Москва', amount='100.75').payload.data)
        (space.incoming('fns.sme') / 'supplied.json').write_bytes(encoded(fixture(date(2026, 10, 10))))
        (space.incoming(TERRITORY, '2026-11-01') / 'territorial-offices.xlsx').write_bytes(
            workbook(extra=False, formula=False))
        result = space.run('regional_mart', profile='regional-mart-pilot-1',
                           date_from='2026-10-01', date_to='2026-10-31')
        assert result.outcome == 'succeeded', result.manifest.get('failure')
        assert len(result.original_refs) == 3
        assert len(result.downloads()) == 3
        assert len(result.product_refs) == 5
        assert not list(tmp_path.rglob('incoming'))
