"""One current edition per coordinate, pinned history and explicit migration."""
from hashlib import sha256
from pathlib import Path
import sqlite3

import pytest

from stratbox.sdk import DataSpace
from stratbox.sdk.space.results.receipts import receipt

FORM = 'cbr.reporting_forms.f101'
DAY = '2023-06-01'
BASE = 'readables/russia/authorities/cbr/reporting-forms'
YEAR = BASE + '/2023'
FIRST = YEAR + '/2023-06-01__101__052023b1.csv'
COMPANION = '.preservation.json'
PRODUCT = 'cbr.forms.workbook'
BOOK = 'CBR_0409135_LEGACY.xlsx'


def _tables(data=b'a', *, names=('052023b1', 'names')):
    return {'tables/' + name + '.csv' + suffix: data + suffix.encode()
            for name in names for suffix in ('', COMPANION)}


def _publish(space, body, names=('052023b1', 'names')):
    return space.capture(FORM, DAY, role='readables', members=_tables(body, names=names),
                         metadata={'source_sha256': sha256(body).hexdigest(),
                                   'readable_names': {'tables/names.csv': 'forged.csv'}})


def _legacy(space, data=b'old', day=DAY):
    prefix = f'russia/authorities/cbr/reporting-forms/2023/{day}/form-0409101'
    return space.store.publish('readables', prefix, _tables(data), basis='legacy', metadata={
        'source_sha256': sha256(data).hexdigest(), 'target': FORM, 'issue': day,
        'asset_id': 'form-0409101', 'slot': 'form-0409101'})


def test_one_complete_table_projection_per_dated_form_and_reversion(tmp_path):
    with DataSpace.open(tmp_path) as space:
        first = _publish(space, b'a')
        assert {ref.relative_path for ref in first} == {
            YEAR + '/2023-06-01__101__' + Path(ref.member).name for ref in first}
        assert set(space.folder(YEAR).members) == set(first)
        assert not any((tmp_path / ref.key).exists() for ref in first)
        assert space.store.check_members(first) and not space.store.check_members(first[:-1])
        snapshot = space.store.snapshot(first, metadata={})
        second = _publish(space, b'b', ('052023b1',))
        assert set(space.folder(YEAR).members) == set(second)
        assert sorted(path.relative_to(tmp_path).as_posix() for path in (tmp_path / YEAR).iterdir()) == [
            FIRST, FIRST + COMPANION]
        assert space.store.load_snapshot(snapshot) == first
        assert space.store.member(FIRST) == second[0]
        assert space.store.path(first[0]).is_relative_to(tmp_path / '.stratbox/history')
        assert space.read(first[0]) == b'a'
        assert (tmp_path / FIRST).read_bytes() == b'b'
        assert _publish(space, b'a') == first
        assert set(space.folder(YEAR).members) == set(first)
        assert (tmp_path / FIRST).read_bytes() == b'a'


def test_nested_members_long_unicode_and_casefold_collisions(tmp_path):
    names = ('left/Name', 'right/name', 'я' * 114)
    with DataSpace.open(tmp_path, extracted_naming='dated') as space:
        refs = _publish(space, b'a', names)
        paths = {r.relative_path for r in refs}
        assert len({p.casefold() for p in paths}) == 6
        assert all(len(Path(p).name.encode('utf-8')) < 200 for p in paths)
        assert {p + COMPANION for p in paths if p.endswith('.csv')} == {
            p for p in paths if p.endswith(COMPANION)}
        for issue in (DAY, '2023-07-01'):
            refs = space.capture(FORM, issue, members={'source.zip': b'zip', 'members/input.dbf': b'dbf'},
                                 filename='101-' + issue.replace('-', '') + '.zip',
                                 metadata={'member_filenames': {'members/input.dbf': 'NAMES.DBF'}})
            assert {Path(r.relative_path).name for r in refs} == {
                '101-' + issue.replace('-', '') + '.zip', issue + '__101__NAMES.DBF'}
        assert len(space.folder(BASE.replace('readables', 'originals')).members) == 4


def test_replacement_does_not_remove_or_overwrite_user_changes(tmp_path):
    with DataSpace.open(tmp_path) as space:
        old = _publish(space, b'first')
        retired = tmp_path / old[-1].relative_path
        retired.write_bytes(b'changed manually')
        with pytest.raises(FileExistsError):
            _publish(space, b'new', ('052023b1',))
        assert retired.read_bytes() == b'changed manually'
        assert space.store.probe(old[-1]) == 'conflict'
        assert space.store.member(FIRST) == old[0]
        assert (tmp_path / FIRST).read_bytes() == b'first'


def test_probe_is_passive_and_keys_survive_repair(tmp_path):
    with DataSpace.open(tmp_path) as space:
        pair = _publish(space, b'test', ('052023b1',))
        assert space.store.probe(pair[0]) == 'ready'
        snapshot = space.store.snapshot(pair, metadata={})
        path = tmp_path / FIRST
        path.unlink()
        assert space.store.inspect_snapshot(snapshot) == pair
        assert not path.exists()
        assert space.store.probe(pair[0]) == 'restorable'
        assert space.store.read(pair[0], fallback=True) == b'test'
        assert not path.exists()
        assert space.store.restore(pair[0]) == path
        assert space.store.probe(pair[0]) == 'ready'
        path.unlink()
        space.store._object(pair[0].sha256).unlink()
        assert space.store.probe(pair[0]) == 'missing'
        assert not path.exists()


def test_interrupted_group_shrink_is_recoverable(tmp_path, monkeypatch):
    with DataSpace.open(tmp_path) as space:
        first = _publish(space, b'first')
        original = space.store._retire

        def interrupt(location, identity):
            original(location, identity)
            raise OSError('stopped after first withdrawal')

        monkeypatch.setattr(space.store, '_retire', interrupt)
        with pytest.raises(OSError):
            _publish(space, b'changed', ('052023b1',))
        assert space.store.member(FIRST) == first[0]
    with DataSpace.open(tmp_path) as space:
        assert len(space.folder(YEAR).members) == 2
        assert len(list((tmp_path / YEAR).iterdir())) == 2
        assert (tmp_path / FIRST).read_bytes() == b'changed'
        assert space.read(first[0]) == b'first'


def test_products_hide_editions_and_isolate_partial_and_named_profiles(tmp_path):
    with DataSpace.open(tmp_path) as space:
        original = space.publish_product(PRODUCT, 'default', {BOOK: b'original', 'other.xlsx': b'other'})
        partial, = space.publish_product(PRODUCT, 'default', {BOOK: b'incomplete'}, metadata={'status': 'partial'})
        named, = space.publish_product(PRODUCT, 'north', {BOOK: b'regional'})
        base = 'wiki/banking-forms/'
        assert original[0].relative_path == base + BOOK
        assert partial.relative_path == base + 'partial/' + BOOK
        assert named.relative_path == base + 'north/' + BOOK
        assert space.read(original[0]) == b'original'
        updated, = space.publish_product(PRODUCT, 'default', {BOOK: b'current'})
        assert set(space.folder(base.rstrip('/')).members) == {partial, named, updated}
        assert not (tmp_path / base / 'other.xlsx').exists()
        assert space.open_edition(PRODUCT, 'default', 'e000001') == original
        assert (tmp_path / base / BOOK).read_bytes() == b'current'
        assert space.read(original[0]) == b'original'


def test_layout_migration_preserves_receipts_and_hidden_history(tmp_path):
    with DataSpace.open(tmp_path) as space:
        old = _legacy(space)
        current = _legacy(space, b'new')
        wiki, = space.store.publish('wiki', 'banking-forms/default', {BOOK: b'report'},
            metadata={'target': PRODUCT, 'scope': 'default'}, basis='initial')
        result = receipt(space, 'dbf_csv', (*old, wiki), roles={wiki.key: 'workbook'})
        previous = result.manifest_path.read_bytes()
        preview = space.migrate_layout()
        assert len(preview) == 9
        assert {c.state for c in preview} == {'archive', 'project'}
        assert not (tmp_path / FIRST).exists()
        assert (tmp_path / old[0].key).is_file()
        assert space.migrate_layout(apply=True) == preview
        assert not (tmp_path / old[0].key).exists()
        assert not (tmp_path / current[0].key).exists()
        assert not (tmp_path / wiki.key).exists()
        assert (tmp_path / FIRST).read_bytes() == b'new'
        assert space.read(old[0]) == b'old'
        assert result.manifest_path.read_bytes() == previous
        assert not space.migrate_layout()
    with DataSpace.open(tmp_path) as space:
        loaded = space.open_result('dbf_csv', result.run_id)
        assert loaded.files(role='workbook') == (tmp_path / 'wiki/banking-forms' / BOOK,)
        assert space.store.check_members(loaded.readable_refs)
        assert space.read(loaded.readable_refs[0]) == b'old'
        assert (tmp_path / FIRST).read_bytes() == b'new'


def test_migration_must_not_overwrite_unmanaged_file(tmp_path):
    with DataSpace.open(tmp_path) as space:
        legacy = _legacy(space)
        manual = tmp_path / FIRST
        manual.write_bytes(b'manual')
        assert [x.state for x in space.migrate_layout()].count('conflict') == 1
        with pytest.raises(FileExistsError):
            space.migrate_layout(apply=True)
        assert manual.read_bytes() == b'manual'
        assert all((tmp_path / r.key).is_file() for r in legacy)


def test_old_database_adds_column_and_restarts_failed_migration(tmp_path, monkeypatch):
    with DataSpace.open(tmp_path) as space:
        old = _legacy(space)
    with sqlite3.connect(tmp_path / '.stratbox/catalog.sqlite3') as db:
        db.execute('ALTER TABLE members DROP COLUMN display_name')
    with DataSpace.open(tmp_path) as space:
        def stop():
            raise OSError('stop before public views')
        monkeypatch.setattr(space.store, '_sync_views', stop)
        with pytest.raises(OSError):
            space.migrate_layout(apply=True)
        assert (tmp_path / old[0].key).exists()
    with DataSpace.open(tmp_path) as space:
        assert not (tmp_path / old[0].key).exists()
        assert (tmp_path / FIRST).read_bytes() == b'old'
        assert space.store.check_members(space.folder(YEAR).members)


def test_migration_tracks_reverted_release_and_preserves_a_new_edition(tmp_path):
    with DataSpace.open(tmp_path) as space:
        old = _legacy(space)
        changed = _legacy(space, b'corrected')
        assert _legacy(space) == old
        other = space.capture(FORM, '2023-07-01', role='readables', members=_tables(b'july'))
        status = {c.key: c.state for c in space.migrate_layout(apply=True)}
        assert set(status) == {ref.key for ref in old + changed}
        assert all(status[r.key] == 'project' for r in old)
        assert all(status[r.key] == 'archive' for r in changed)
        assert space.store.member(FIRST).key == old[0].key
        assert space.store.member(other[0].relative_path) == other[0]
        assert space.read(changed[0]) == b'corrected'
        assert _legacy(space, b'corrected')[0].key == changed[0].key
        assert space.store.member(FIRST).key == changed[0].key
        assert _legacy(space)[0].key == old[0].key
        assert (tmp_path / FIRST).read_bytes() == b'old'


def test_shared_scans_still_require_the_declared_collection(tmp_path):
    with DataSpace.open(tmp_path, mode='offline') as space:
        (space.incoming(FORM) / '101-20230601.dbf').write_bytes(b'dbf')
        inspected = space.inspect(FORM)
        with pytest.raises(ValueError, match='another collection'):
            space._admit('fns.sme', inspected=inspected)
        assert not space.inventory('fns.sme')
