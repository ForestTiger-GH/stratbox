"""The four reviewed regional archives retain their own source dates and physical identities."""
from pathlib import Path

import pytest

from stratbox.actions.catalog import catalog_snapshot
from stratbox.actions.products.regional_mart.catalog import BANK, SECTOR
from stratbox.sdk import DataSpace
from stratbox.sdk._regional_archive import auto_import
from stratbox.sdk._space_sources_tables import office_incoming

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
        assert len(refs) == 4 == len(space.store.list('records'))
        for ref in refs:
            assert ref.role == 'records'
            assert ref.metadata['schema'] == 'regional-archive.v1'
            assert ref.metadata['source_date'] == ref.metadata['issue'] == ref.metadata['source_name'][:10]
            assert ref.metadata['date_basis'] == 'archive'
            assert 'observed_at' not in ref.metadata
            assert Path(ref.relative_path).parent.name == '2026'
        assert space.read(BANK, issue='2026-12-16', role='records', table='regional-archive') == _PEER
    with DataSpace.open(root, mode='rebuild', snapshot=snapshot) as space:
        assert auto_import(space) == ()
        with pytest.raises(ValueError, match='rebuild'):
            space.import_regional_archive(source)
        assert space.read(SECTOR, role='records') == _SECTOR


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
        assert len(auto_import(space)) == 5
        options = {}
        office_incoming(space, options)
        assert not options
        assert space.store.list('originals') == ()


def test_archive_rejects_bad_dates_headers_and_conflicts_before_admission(tmp_path, snapshot):
    root, source = tmp_path / 'space', tmp_path / 'archive'
    _write(source / '2026-12-01_1-YUR.csv', _LEGAL)
    with DataSpace.open(root, mode='offline', snapshot=snapshot) as space:
        for name, data in (
            ('2026-13-01_OFFICES.csv', _PEER),
            ('2026-12-02_OFFICES-REG.csv', _SECTOR),
            ('2026-12-03_SME-REG.csv', _SME),
            ('2025/2026-12-16_OFFICES.csv', _PEER),
            ('2026-12-01_OFFICES-REG.csv', _PEER),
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
