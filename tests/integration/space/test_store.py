"""One local owner accepts complete immutable publications and portable snapshots."""
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from hashlib import sha256
import json
import shutil

import pytest

from stratbox.core.storage.space import SpaceStore


COLLECTION = 'russia/authorities/fns/sme'
SOURCE = COLLECTION + '/2026/2026-11-10/statistics'


@pytest.fixture
def store(tmp_path):
    with SpaceStore(tmp_path / 'data', create=True) as db:
        yield db


def original(store, body=b'{}', **metadata):
    return store.publish('originals', SOURCE, {'source.json': body}, basis='input', metadata=metadata)[0]


def test_empty_root_and_single_writer(tmp_path):
    with pytest.raises(FileNotFoundError):
        SpaceStore(tmp_path)
    (tmp_path / 'existing').touch()
    with pytest.raises(ValueError):
        SpaceStore(tmp_path, create=True)
    root = tmp_path / 'new'
    with SpaceStore(root, create=True) as store:
        assert {file.name for file in root.iterdir()} == {
            '.stratbox', '_registry', 'originals', 'readables', 'records', 'universe', 'wiki'}
        folder = store.incoming(COLLECTION)
        assert folder == root / 'originals' / COLLECTION
        assert store.incoming(COLLECTION, issue='2026-11-10') == folder / '2026' / '2026-11-10'
        assert not (folder / 'incoming').exists()
        with pytest.raises(OSError):
            SpaceStore(root)
    with pytest.raises(ValueError, match='closed'):
        store.incoming(COLLECTION)
    with SpaceStore(root) as reopened:
        assert reopened.space_id == store.space_id


def test_source_revisions_and_independent_builds(store):
    ref = original(store, filename="first.json")
    assert ref.relative_path == f'originals/{SOURCE}/r000001/source.json'
    assert original(store, filename="second.json") == ref
    changed = original(store, b'{"rev":2}')
    assert changed.revision == 'r000002'
    assert original(store) == ref
    for role, name in [('readables', 'publication.md'), ('records', 'counters/part-0001.csv')]:
        def build(basis):
            return store.publish(role, SOURCE, {name: b'content'}, metadata={}, basis=basis, parent=ref)[0]
        first = build('v1')
        assert first.relative_path == f'{role}/{SOURCE}/r000001/b000001/{name}'
        assert first.parent_path == ref.relative_path
        assert build('v2').build == 'b000002'
        assert build('v1') == first
    assert store.list('originals', COLLECTION) == (ref, changed)
    assert store.list('records', COLLECTION + '-other') == ()
    with pytest.raises(ValueError):
        store.publish('records', SOURCE + '-other', {'t.csv': b'x'}, metadata={}, basis='v1', parent=ref)


def test_direct_records_and_readables_share_source_identity(store):
    digest = sha256(b'{}').hexdigest()
    for role in ('readables', 'records'):
        ref, = store.publish(role, SOURCE, {'tables/a.csv': b'amount\n9\n'}, basis='1',
                             metadata={'source_sha256': digest})
        assert ref.revision == 'r000001'
    assert store.list(role='originals') == ()
    assert original(store).revision == ref.revision
    with pytest.raises(ValueError):
        original(store, b'{"other":true}', source_sha256=digest)


def test_path_ingestion_and_expected_member_identity(store, tmp_path):
    external = tmp_path / 'input.dbf'
    external.write_bytes(b'123')
    files = {'members/input.dbf': external}
    with pytest.raises(ValueError, match='Unexpected member content'):
        store.publish('originals', SOURCE, files, basis='raw', metadata={
            'member_sha256': {'members/input.dbf': '0' * 64}})
    assert store.list() == ()
    ref, = store.publish('originals', SOURCE, files, basis='raw', metadata={
        'member_sha256': {'members/input.dbf': sha256(b'123').hexdigest()},
        'source_sha256': sha256(b'containing archive').hexdigest()})
    external.write_bytes(b'456')
    assert store.read(ref) == b'123'
    assert store.path(ref).is_absolute()
    assert store.verify(ref)


def test_edition_identity_and_immutable_materials(store):
    def emit(scope='one', value=b'csv'):
        return store.publish('wiki', f'mart/{scope}', {'Book 1.xlsx': value, 'index.json': b'{}'},
                             basis='book', metadata={'input': {'items': ['a']}})
    first = emit()
    assert first == emit()
    assert first[0].relative_path == 'wiki/mart/one/e000001/Book 1.xlsx'
    with pytest.raises(TypeError):
        first[0].metadata['input']['items'] = []
    assert first[0].to_dict()['metadata'] == {'input': {'items': ['a']}}
    assert emit('two')[0].build == 'e000001'
    assert emit(value=b'updated')[0].build == 'e000002'
    for ref in (replace(first[0], sha256='0' * 64), replace(first[0], metadata={}),
                replace(first[0], space_id='foreign')):
        with pytest.raises(ValueError):
            store.read(ref)


def test_missing_repair_and_changed_copy_are_distinct(store):
    ref = original(store)
    path = store.path(ref)
    path.unlink()
    with pytest.raises(FileNotFoundError):
        store.read(ref)
    assert store.restore(ref) == path
    path.write_bytes(b'xx')
    for operation in (store.read, store.path, store.restore):
        with pytest.raises(ValueError, match='changed'):
            operation(ref)
    assert path.read_bytes() == b'xx'
    path.unlink()
    store.restore(ref)
    assert store.read(ref) == b'{}'


def test_snapshot_is_ordered_verified_and_relocatable(tmp_path):
    with SpaceStore(tmp_path / 'data', create=True) as db:
        first, second = original(db), original(db, b'{"new":true}')
        metadata = {'scope': ['second', 'first']}
        snapshot = db.snapshot((second, first), metadata=metadata)
        assert db.snapshot((second, first), metadata=metadata) == snapshot
        assert db.snapshot((first, second), metadata=metadata) != snapshot
        assert db.snapshot_info(snapshot)['metadata'] == metadata
    shifted = tmp_path / 'new-root'
    shutil.move(tmp_path / 'data', shifted)
    with SpaceStore(shifted) as db:
        assert db.load_snapshot(snapshot) == (second, first)
        assert db.path(first).is_relative_to(shifted)
        for receipt in (shifted / '_registry/catalog').rglob('*.json'):
            assert json.loads(receipt.read_bytes())['space_id'] == db.space_id
            assert str(tmp_path) not in receipt.read_text()
        path, = (shifted / '_registry/catalog/snapshots').rglob(snapshot + '.json')
        path.write_text('{}')
        with pytest.raises(ValueError, match='Snapshot identity'):
            db.load_snapshot(snapshot)


def test_recovery_after_first_named_member(tmp_path, monkeypatch):
    root = tmp_path / 'data'
    with SpaceStore(root, create=True) as db:
        write = db._materialize

        def interrupted(ref):
            if ref.member == 'b.txt':
                raise OSError('simulated interruption')
            return write(ref)

        monkeypatch.setattr(db, '_materialize', interrupted)
        with pytest.raises(OSError):
            db.publish('wiki', 'product/test', {'a.txt': b'a', 'b.txt': b'b'}, basis='batch', metadata={})
        assert db.list() == ()
        with pytest.raises(KeyError):
            db.member('wiki/product/test/e000001/a.txt')
    with SpaceStore(root) as db:
        assert [db.read(ref) for ref in db.list()] == [b'a', b'b']
        assert db.publish('wiki', 'product/test', {'a.txt': b'a', 'b.txt': b'b'},
                          basis='batch', metadata={}) == db.list()
        assert {ref.build for ref in db.list()} == {'e000001'}


def test_recovery_after_commit_before_projection(tmp_path, monkeypatch):
    root = tmp_path / 'data'
    with SpaceStore(root, create=True) as db:
        def interrupted(*args):
            raise OSError('projection unavailable')
        monkeypatch.setattr(db, '_document', interrupted)
        with pytest.raises(OSError):
            original(db)
        assert len(db.list()) == 1
    with SpaceStore(root) as db:
        receipt, = (root / '_registry/catalog/receipts').rglob('*.json')
        assert json.loads(receipt.read_bytes())['members'] == [original(db).to_dict()]


def test_threads_converge_on_one_group(store):
    with ThreadPoolExecutor(max_workers=4) as pool:
        refs = tuple(pool.map(lambda i: original(store, str(i % 3).encode()), range(12)))
    assert len(set(refs)) == 3
    assert {ref.revision for ref in store.list()} == {'r000001', 'r000002', 'r000003'}


@pytest.mark.parametrize('bad', [
    '../file', '/absolute', 'x/./file', 'x//file', 'x\\file', 'com1.txt', 'x/nul',
    'c:/folder', 'x:name', 'end.', 'CON .xlsx', 'x | y', 'x/', ' leading', 'a\x01.txt',
])
def test_bad_publication_name(store, bad):
    with pytest.raises(ValueError):
        store.publish('wiki', 'book/test', {bad: b'x'}, basis='book', metadata={})
    assert store.list() == ()


@pytest.mark.parametrize('names', [('a', 'A'), ('a', 'a/file'), ('X/a', 'x/b')])
def test_ambiguous_names(store, names):
    with pytest.raises(ValueError):
        store.publish('wiki', 'book/test', dict.fromkeys(names, b'x'), basis='book', metadata={})


def test_reject_links_and_unregistered_existing_file(store, tmp_path):
    external = tmp_path / 'elsewhere'
    external.mkdir()
    target = store.root / 'wiki' / 'book'
    try:
        target.symlink_to(external, target_is_directory=True)
    except OSError:
        pytest.skip('Cannot create a test symlink')
    with pytest.raises(PermissionError):
        store.publish('wiki', 'book/test', {'x': b'x'}, basis='book', metadata={})
    assert not list(external.iterdir())
    target.unlink()
    (target / 'test/e000001').mkdir(parents=True)
    orphan = target / 'test/e000001/x'
    orphan.write_bytes(b'x')
    with pytest.raises(FileExistsError):
        store.publish('wiki', 'book/test', {'x': b'x'}, basis='book', metadata={})
    assert store.list() == ()


def test_rolling_exact_issues_share_objects_but_not_edition_addresses(store):
    prefix = 'russia/authorities/minfin/fedbud/rolling/annex3-monthly'
    digest = sha256(b'bytes').hexdigest()
    def release(issue):
        ref, = store.publish('originals', prefix, {'source.xlsx': b'bytes'}, basis='raw',
                             metadata={'issue': issue, 'source_sha256': digest})
        build, = store.publish('records', prefix, {'t/a.csv': b'table'}, basis='1', parent=ref,
                               metadata={'issue': issue, 'source_sha256': digest})
        assert ref.revision == build.revision
        return ref
    first = release('2026-03-01')
    second = release('2026-04-01')
    assert first.sha256 == second.sha256 and first.revision != second.revision
    assert release('2026-03-01') == first


def test_reappearance_is_observable_without_duplicate_members(store):
    first = original(store, b'a', filename='a', received_at='t1')
    assert original(store, b'a', filename='a', received_at='t2') == first
    other = original(store, b'b', filename='b', received_at='t3')
    assert original(store, b'a', filename='a', received_at='t4') == first
    assert original(store, b'a', filename='copy', received_at='t5') == first
    assert store.list() == (first, other)
    sightings = store.occurrences(first)
    assert [s['metadata']['received_at'] for s in sightings] == ['t1', 't4', 't5']
    assert [s['sequence'] for s in sightings] == [1, 3, 4]


@pytest.mark.parametrize('issue, expected', [
    ('2026', '2026/2026'), ('2026-11', '2026/2026-11'),
    ('2026-Q3', '2026/2026-q3'), ('2026-11-10', '2026/2026-11-10'),
    ('c20261012t231112z', '2026/c20261012t231112z'),
    ('2026-01-01T00:31:45+03:00', '2025/c20251231t213145z'),
    ('c20261012t231112-000007z', '2026/c20261012t231112-000007z'),
    ('release-42', 'release-42'),
])
def test_direct_original_placement(store, issue, expected):
    folder = store.incoming(COLLECTION, issue=issue)
    assert folder == store.root / 'originals' / COLLECTION / expected
    assert folder.is_dir()


@pytest.mark.parametrize('issue', [
    'rolling', 'issues', 'deliveries', 'incoming', '../slot', '2026/2026-11-10',
    'c20261012t261112z', '2026-13', '2026-02-29', '2026-q5',
])
def test_manual_issue_rejects_reserved_unsafe_and_invalid_partitions(store, issue):
    with pytest.raises(ValueError):
        store.incoming(COLLECTION, issue=issue)


@pytest.mark.parametrize('first,second', [
    (('source.zip',), ('source.zip', 'members/a.dbf', 'members/b.dbf')),
    (('source.zip',), ('members/a.dbf', 'members/b.dbf')),
    (('members/a.dbf', 'members/b.dbf'), ('source.zip',)),
    (('members/a.dbf',), ('members/b.dbf', 'source.zip')),
])
def test_additive_carrier_and_extracted_members_preserve_receipts(store, first, second):
    files = {'source.zip': b'container', 'members/a.dbf': b'a', 'members/b.dbf': b'b'}
    identity = {'source_sha256': sha256(files['source.zip']).hexdigest()}

    def publish(names):
        return store.publish('originals', SOURCE, {name: files[name] for name in names},
                             basis='receipt', metadata=identity)

    earlier = publish(first)
    pinned = store.snapshot(earlier, metadata={'scope': 'before'})
    receipt, = (store.root / '_registry/catalog/receipts').rglob('*.json')
    before = receipt.read_bytes()
    readable, = store.publish('readables', SOURCE, {'table.csv': b'table'}, metadata=identity, basis='format')
    added = publish(second)
    assert {ref.member for ref in added} == set(second)
    assert publish(first) == earlier
    assert publish(second) == added
    all_refs = publish(files)
    assert {ref.member: store.read(ref) for ref in all_refs} == files
    assert {ref.revision for ref in all_refs} == {readable.revision}
    assert {ref.build for ref in all_refs} == {''}
    assert set(store.list('originals')) == set(all_refs)
    assert store.load_snapshot(pinned) == earlier
    assert receipt.read_bytes() == before
    assert len(list((store.root / '_registry/catalog/receipts').rglob('*.json'))) == 3
    with pytest.raises(ValueError, match='Conflicting original member'):
        store.publish('originals', SOURCE, {'members/a.dbf': b'altered'}, metadata=identity, basis='changed')
    with pytest.raises(ValueError, match='Unexpected member content'):
        store.publish('originals', SOURCE, {'source.zip': b'wrong', 'members/c.dbf': b'c'},
                      metadata=identity, basis='different')
    assert set(store.list('originals')) == set(all_refs)


def test_additive_delivery_failure_preserves_accepted_group(tmp_path, monkeypatch):
    metadata = {'source_sha256': sha256(b'container').hexdigest()}
    with SpaceStore(tmp_path, create=True) as db:
        container, = db.publish('originals', SOURCE, {'source.zip': b'container'},
                                metadata=metadata, basis='first')
        write = db._materialize

        def interrupted(ref):
            if ref.member == 'members/b.dbf':
                raise OSError('simulated interruption')
            return write(ref)

        monkeypatch.setattr(db, '_materialize', interrupted)
        with pytest.raises(OSError):
            db.publish('originals', SOURCE, {'members/a.dbf': b'a', 'members/b.dbf': b'b'},
                       metadata=metadata, basis='add')
        assert db.list() == (container,)
        assert db.read(container) == b'container'
    with SpaceStore(tmp_path) as db:
        assert {ref.member for ref in db.list()} == {'source.zip', 'members/a.dbf', 'members/b.dbf'}
        assert db.list()[0] == container
        assert {ref.revision for ref in db.list()} == {container.revision}


def test_deliveries_cross_roles_without_advancing_on_rebuilds(store):
    carrier = original(store, b'a')
    prior, = store.publish('readables', SOURCE, {'p.csv': b'a'}, metadata={}, basis='first', parent=carrier)

    def direct():
        return store.publish('readables', SOURCE, {'p.csv': b'b'}, basis='direct',
                             metadata={'source_sha256': sha256(b'b').hexdigest()})[0]

    later = direct()
    rebuilt, = store.publish('records', SOURCE, {'t/a.csv': b'a'}, metadata={}, basis='table', parent=prior)
    refs = carrier, prior, rebuilt, later

    def ranks():
        order = store.delivery_order(refs)
        return tuple(order[ref.relative_path] for ref in refs)

    assert ranks() == (1, 1, 1, 2)
    assert original(store, b'a') == carrier
    assert ranks() == (3, 3, 3, 2)
    assert direct() == later
    assert direct() == later
    assert ranks() == (3, 3, 3, 4)
    assert store.delivery_order([]) == {}
    with pytest.raises(ValueError):
        store.delivery_order([replace(carrier, space_id='another')])


def test_current_source_revision_follows_redelivery_without_moving_pins(tmp_path):
    from stratbox.sdk import DataSpace
    day, target = '2026-11-10', 'fns.sme'
    with DataSpace.open(tmp_path, mode='offline') as space:
        def deliver(data):
            return space.capture(target, day, data, filename='stats.json')[0]

        def build(parent, basis):
            return space.capture(target, day, role='records', members={'t/a.csv': basis.encode()},
                                 parent=parent, basis=basis)[0]

        first = deliver(b'a')
        build(first, 'a1')
        first_build = build(first, 'a2')
        second = deliver(b'b')
        second_build = build(second, 'b1')
        pinned = space.store.snapshot([second, second_build], metadata={})
        assert space.resolve(target) == second
        assert space.resolve(target, 'records') == second_build
        assert deliver(b'a') == first
        assert space.resolve(target, issue=day) == first
        assert space.resolve(target, 'records') == first_build
        assert space.resolve(target, revision=second.revision) == second
        assert space.resolve(target, snapshot_id=pinned) == second
        assert space.resolve(target, 'records', snapshot_id=pinned) == second_build
        newer, = space.capture(target, '2026-12-10', b'new', filename='stats.json')
        deliver(b'b')
        deliver(b'a')
    with DataSpace.open(tmp_path, mode='offline') as space:
        assert space.resolve(target) == newer
        assert space.resolve(target, issue=day) == first
        assert space.resolve(target, 'records', issue=day) == first_build


def test_subset_extraction_does_not_redeliver_a_carrier(tmp_path):
    from stratbox.sdk import DataSpace
    target, day = 'cbr.reporting_forms.f101', '2026-04-01'
    with DataSpace.open(tmp_path, mode='offline') as space:
        def capture(files):
            return space.capture(target, day, members=files, metadata={'source_sha256': sha256(b'a').hexdigest()})

        files = {'source.zip': b'a', 'members/first.dbf': b'data'}
        _, first = capture(files)
        second, = space.capture(target, day, b'b', filename='test.zip')
        capture({'members/first.dbf': b'data'})
        capture({'members/extra.dbf': b'extra'})
        assert space.resolve(target) == second
        with pytest.raises(FileNotFoundError):
            space.resolve(target, member='members/first.dbf')
        assert len(space.store.occurrences(first)) == 1
        capture({**files, 'members/extra.dbf': b'extra'})
        assert space.resolve(target) == first
        assert space.read(target, member='members/extra.dbf') == b'extra'
        assert len(space.store.occurrences(first)) == 2


def test_pending_delivery_is_invisible_until_confirmed(tmp_path, monkeypatch):
    metadata = {'source_sha256': sha256(b'a').hexdigest()}
    with SpaceStore(tmp_path, create=True) as db:
        first = original(db, b'a')
        second = original(db, b'b')
        before = db.delivery_order([first, second])

        def interrupted(ref):
            raise OSError('simulated interruption')

        monkeypatch.setattr(db, '_materialize', interrupted)
        with pytest.raises(OSError):
            db.publish('originals', SOURCE, {'source.json': b'a', 'members/new.dbf': b'data'},
                       metadata=metadata, basis='group')
        assert db.delivery_order([first, second]) == before
        assert len(db.occurrences(first)) == 1
    with SpaceStore(tmp_path) as db:
        order = db.delivery_order([first, second])
        assert order[first.relative_path] > order[second.relative_path]
        assert len(db.occurrences(first)) == 2


def test_version_one_catalog_reconstructs_delivery_index_without_rewriting_receipts(tmp_path):
    import sqlite3
    with SpaceStore(tmp_path, create=True) as db:
        first = original(db, b'a')
        second = original(db, b'b')
        assert original(db, b'a') == first
        direct, = db.publish('records', SOURCE, {'a.csv': b'c'}, metadata={}, basis='direct')
        pinned = db.snapshot([first, second, direct], metadata={})
        evidence = db.occurrences(first)
    # Model a v1 owner that journaled only originals.
    catalog = sqlite3.connect(tmp_path / '.stratbox/catalog.sqlite3')
    with catalog:
        catalog.execute('DROP TABLE deliveries')
        catalog.execute("DELETE FROM sightings WHERE edition IN (SELECT id FROM editions WHERE role!='originals')")
    catalog.close()
    with SpaceStore(tmp_path) as db:
        refs = db.load_snapshot(pinned)
        order = db.delivery_order(refs)
        assert order[direct.relative_path] > order[first.relative_path] > order[second.relative_path]
        assert db.occurrences(first) == evidence
    with SpaceStore(tmp_path) as db:
        assert db.delivery_order(db.list()) == order
