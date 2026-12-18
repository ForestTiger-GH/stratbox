"""Only selected FNS archives are validated, planned and retained for the regional product."""
from pathlib import Path

import pytest

from stratbox.actions.catalog import catalog_snapshot
from stratbox.actions.products.regional_mart.periods.catalog import BANK, SECTOR
from stratbox.sdk import DataSpace
from stratbox.sdk.analytical.regional.archive import auto_import
from stratbox.sdk.space.intake.offices import select_capture

_SME = ('region_code,region_name,total,ul_micro,ul_small,ul_medium,ip_micro,ip_small,ip_medium\n'
        '31,Белгородская область,6,1,1,1,1,1,1\n').encode()
_LEGAL = ('region_code,region_name,le_not_ceased__all,le_bankruptcy_proceedings__all,'
          'le_ceased_bankruptcy_liquidation__all\n,Российская Федерация,3032391,34476,280441\n').encode()
_SECTOR = ('source_row,section_label,Регион,Головной офис,Филиалы,Представительства,'
           'Дополнительные офисы,Мобильные офисы\n4,,Российская Федерация,358,362,37,20460,463\n').encode()
_PEER = ('source_row,section_label,Регион,Наименование КО,Рег. № КО,Головные офисы,Филиалы,'
         'Допофисы,Всего подразделений\n3,,Белгородская область,Банк,1481,,,1,1\n').encode()


@pytest.fixture(scope='module')
def snapshot():
    return catalog_snapshot()


def _write(path: Path, data: bytes):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)
    return path


def test_import_mixed_paths_is_replayable_and_does_not_invent_a_capture_time(tmp_path, snapshot):
    root, source = tmp_path / 'space', tmp_path / 'external'
    _write(source / '2026-12-10_SME-REG.csv', _SME)
    _write(source / '2026/2026-12-01_1-YUR.csv', _LEGAL)
    _write(source / 'flakes/organizations/legal-entity-population/2026/2026-12-01_1-YUR.csv', _LEGAL)
    _write(source / 'flakes/banking/service-network/territorial-offices/2026/2026-12-01_OFFICES-REG.csv', _SECTOR)
    _write(source / 'flakes/banking/service-network/bank-regional-offices/2026/2026-12-16_OFFICES.csv', _PEER)
    with DataSpace.open(root, mode='offline', snapshot=snapshot) as space:
        refs = space.import_regional_archive(source)
        assert refs == space.import_regional_archive(source)
        assert not space.store.list('originals') and not (root / 'originals').exists()
        assert len(refs) == 2 == len(space.store.list('records'))
        for ref in refs:
            assert ref.role == 'records'
            assert ref.metadata['schema'] == 'regional-archive.v1'
            assert ref.metadata['source_date'] == ref.metadata['issue'] == ref.metadata['source_name'][:10]
            assert ref.metadata['date_basis'] == 'archive'
            assert 'observed_at' not in ref.metadata
            assert Path(ref.relative_path).parent.name == '2026'
        assert not space.inventory(BANK, role='records')
    with DataSpace.open(root, mode='rebuild', snapshot=snapshot) as space:
        assert auto_import(space) == ()
        with pytest.raises(ValueError, match='rebuild'):
            space.import_regional_archive(source)
        assert not space.inventory(SECTOR, role='records')


def test_auto_import_is_scoped_to_known_folders_and_keeps_csvs_out_of_live_offices(tmp_path, snapshot):
    with DataSpace.open(tmp_path, mode='offline', snapshot=snapshot) as space:
        _write(tmp_path / '2026-12-01_1-YUR.csv', _LEGAL)
        _write(tmp_path / 'personal/2026-12-10_SME-REG.csv', _SME)
        _write(tmp_path / 'flakes/organizations/sme-register-population/2026/2026-12-10_SME-REG.csv', _SME)
        _write(tmp_path / 'regional-archive/2026-12-16_OFFICES.csv', _PEER)
        parent = space.incoming(BANK)
        _write(parent / '2026-12-01_OFFICES-REG.csv', _SECTOR)
        _write(parent / '2026-12-16_OFFICES.csv', _PEER)
        _write(space.incoming('fns.1yur', issue='2026-12-01') / '2026-12-01_1-YUR.csv', _LEGAL)
        _write(tmp_path / 'records' / space.routes.resolve(BANK).prefix /
               '2026/2026-11-30_OFFICES.csv', _PEER)
        assert len(auto_import(space)) == 2
        assert select_capture(space.inspect(BANK), None) is None
        assert space.store.list('originals') == ()


def test_archive_rejects_bad_dates_headers_and_conflicts_before_admission(tmp_path, snapshot):
    root, source = tmp_path / 'space', tmp_path / 'archive'
    _write(source / '2026-12-01_1-YUR.csv', _LEGAL)
    with DataSpace.open(root, mode='offline', snapshot=snapshot) as space:
        for name, data in (
            ('2026-13-01_1-YUR.csv', _LEGAL),
            ('2026-12-02_1-YUR.csv', _LEGAL),
            ('2026-12-03_SME-REG.csv', _SME),
            ('2025/2026-12-10_SME-REG.csv', _SME),
            ('2026-11-01_1-YUR.csv', _PEER),
            ('2026-12-10_SME-REG.csv', _LEGAL),
            ('2026/2026-12-01_1-YUR.csv', _LEGAL.replace(b'34476', b'45')),
        ):
            path = _write(source / name, data)
            with pytest.raises(ValueError):
                space.import_regional_archive(source)
            assert not space.store.list('records')
            path.unlink()
        (first,) = space.import_regional_archive(source)
        _write(source / '2026-12-01_1-YUR.csv', _LEGAL.replace(b'34476', b'45'))
        with pytest.raises(ValueError, match='Conflicting'):
            space.import_regional_archive(source)
        assert space.read(first) == _LEGAL


def test_archive_skips_symlink_files_and_directories(tmp_path, snapshot):
    source = tmp_path / 'source'
    _write(source / '2026-12-01_1-YUR.csv', _LEGAL)
    external = _write(tmp_path / 'external/2026-12-10_SME-REG.csv', _SME)
    try:
        (source / '2026').symlink_to(external.parent, target_is_directory=True)
        (source / external.name).symlink_to(external)
    except OSError:
        pytest.skip('Creating symbolic links is unavailable.')
    with DataSpace.open(tmp_path / 'space', mode='offline', snapshot=snapshot) as space:
        (ref,) = space.import_regional_archive(source)
        assert ref.metadata['target'] == 'fns.1yur'


def test_tabularium_preview_preflight_and_execution_share_selected_files_without_network(tmp_path, snapshot):
    import json
    from tests.integration.notebook_tasks.http_fixture import ResourceHTTP
    from tests.integration.space.test_preflight import tree

    root, repo = tmp_path / 'space', tmp_path / 'tabularium'
    fns = repo / 'data/records/russia/authorities/fns'
    _write(fns / '1yur/2026/2026-01-01_1-YUR.csv',
           _LEGAL + '29,Архангельская область,8,1,1\n72,Тюменская область,10,1,1\n'.encode())
    _write(fns / 'sme/2025/2025-12-10_SME-REG.csv', _SME)
    _write(fns / 'sme/2025/invalid_OFFICES-REG.csv', b'broken')
    _write(repo / 'bad-date_OFFICES.csv', b'broken')
    _write(repo / 'data/records/russia/authorities/cbr/service-network/invalid_OFFICES.csv', b'broken')
    http = ResourceHTTP({})
    with DataSpace.open(root, network='offline', snapshot=snapshot, providers={'http': http}) as space:
        _write(space.incoming('cbr.household_lending.mortgage_quantity') /
               '02_10_Quantity_mortgage.xlsx', b'not a workbook')
        _write(space.incoming(SECTOR) / 'DivisionsPerRegion_011226.xlsx', b'not a workbook')
        _write(root / 'regional-archive/2026-13-01_OFFICES.csv', b'broken')
        before = tree(tmp_path)
        entries = space.preview_regional_archive(repo)
        assert entries == space.preview_regional_archive(repo / 'data') == space.preview_regional_archive(fns)
        assert len(entries) == 2 and all(e.action == 'admit' for e in entries)
        assert entries[0].warnings == ('perimeter_required: fns.1yur 2026-01-01 29',
                                       'perimeter_required: fns.1yur 2026-01-01 72')
        plan = space.prepare('regional_mart', archive_folder=repo, as_of='2026-01-10')
        review = space.preflight(plan, discover=True)
        from stratbox.actions.products.regional_mart.periods.catalog import INDUSTRY
        assert len({item.target for item in review.items}) == 21
        assert all(item.target != INDUSTRY for item in review.items)
        assert [(d.target, d.issue) for d in review.items if d.action == 'admit'] == [
            ('fns.1yur', '2026-01-01'), ('fns.sme', '2025-12-10')]
        assert all(d.target not in (BANK, SECTOR, 'cbr.household_lending.mortgage_quantity') for d in review.items)
        assert all(d.action not in ('conflict', 'invalid', 'fetch') for d in review.items)
        assert tree(tmp_path) == before and not http.requests
        result = space.run(plan)
        assert result.outcome == 'partial'
        assert len(result.records_refs) == 2 and not result.original_refs
        assert 'archive_folder' not in result.manifest['space_request']
        assert all(e.action == 'reuse' for e in space.preview_regional_archive(repo))
        coverage = json.loads(space.read(next(r for r in result.product_refs if r.member == 'coverage.json')))
        assert {(r['code'], r['as_of'], r['reason']) for r in coverage['unresolved']} == {
            ('29', '2026-01-01', 'perimeter_required'), ('72', '2026-01-01', 'perimeter_required')}
        pinned = space.preflight('regional_mart', snapshot_id=result.snapshot_id)
        assert pinned.counts == {'compute': 2}
        assert not http.requests


def test_preflight_checks_local_and_external_archive_conflicts_before_admission(tmp_path, snapshot):
    root, repo = tmp_path / 'space', tmp_path / 'external'
    _write(root / 'regional-archive/2026-01-01_1-YUR.csv', _LEGAL)
    _write(repo / '2026-01-01_1-YUR.csv', _LEGAL.replace(b'34476', b'45'))
    _write(repo / '2025-12-10_SME-REG.csv', _SME)
    with DataSpace.open(root, mode='offline', snapshot=snapshot) as space:
        plan = space.prepare('regional_mart', archive_folder=repo, as_of='2026-01-10')
        assert space.preflight(plan).counts == {'conflict': 1}
        with pytest.raises(ValueError, match='Conflicting'):
            space.run(plan)
        assert not space.store.list('records') and not (root / 'wiki').exists()


def test_regional_preflight_does_not_read_unsupported_rosstat_editions(tmp_path, snapshot):
    from stratbox.actions.products.regional_mart.periods.catalog import INDUSTRY, POPULATION

    with DataSpace.open(tmp_path, mode='offline', snapshot=snapshot) as space:
        _write(space.incoming(INDUSTRY) / 'info-stat-07-2026.zip', b'not a zip')
        _write(space.incoming(POPULATION) / 'BUL_MO_2025.xlsx', b'not a workbook')
        plan = space.prepare('regional_mart', as_of='2026-12-10')
        report = space.preflight(plan)
        assert {(d.target, d.issue) for d in report.items if d.action == 'unsupported'} == {
            (INDUSTRY, '2026-07'), (POPULATION, '2025')}
        result = space.run(plan)
        assert result.outcome == 'failed' and not result.original_refs
        assert sum('unsupported layout' in item for item in result.manifest['warnings']) == 2


def test_explicit_folder_without_selected_deliveries_reports_the_search_paths(tmp_path, snapshot):
    root, archive = tmp_path / 'space', tmp_path / 'external'
    _write(archive / 'garbage_OFFICES.csv', b'invalid')
    _write(root / 'regional-archive/broken_OFFICES-REG.csv', b'invalid')
    with DataSpace.open(root, mode='offline', snapshot=snapshot) as space:
        plan = space.prepare('regional_mart', archive_folder=archive, as_of='2026-01-10')
        report = space.preflight(plan)
        assert report.counts == {'invalid': 1} and 'Checked:' in report.items[0].reason
        with pytest.raises(ValueError, match='Checked:.*data/records/russia/authorities/fns'):
            space.preview_regional_archive(archive)
        with pytest.raises(ValueError, match='Checked:'):
            space.run(plan)
        assert not space.store.list('records')
        assert 'invalid' not in space.preflight('regional_mart').counts
        automatic = space.run('regional_mart', as_of='2026-01-10')
        assert automatic.outcome == 'failed' and automatic.manifest['outcome']['coverage'] == 'empty'
