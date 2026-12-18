"""Downloads are verified read-only selections, independent of publication."""

from dataclasses import replace
from hashlib import sha256
from pathlib import PurePosixPath
from types import SimpleNamespace
from zipfile import ZipFile

import pytest

from stratbox.core.formats.archives.members import ArchiveError
from stratbox.core.storage.space import SpaceStore
from stratbox.sdk import DataSpace
from stratbox.sdk.space.results.export import export_zip, folder


@pytest.fixture
def space(tmp_path):
    store = SpaceStore(tmp_path / 'data', create=True)
    try:
        for i in (1, 2):
            store.publish('originals', f'russia/authorities/fns/sme/2026/2026-0{i}-10/statistics',
                          {'source.json': str(i).encode()}, basis=str(i),
                          metadata={'original_names': {'source.json': f'{i}.json'}})
        store.publish('wiki', 'product/test', {'a.txt': b'a', 'more/b.txt': b'b'}, metadata={}, basis='book')
        yield SimpleNamespace(store=store)
    finally:
        store.close()


def test_folder_is_frozen_and_explicit_selection_preserves_paths(space):
    path = 'originals/russia/authorities/fns/sme'
    manual = space.store.root / path / 'awaiting-review.xlsx'
    manual.write_bytes(b'unregistered manual delivery')
    selected = folder(space, path)
    assert selected.size == 2
    assert {ref.relative_path for ref in selected.members} == {path + '/1.json', path + '/2.json'}
    assert all(not ref.relative_path.endswith(manual.name) for ref in selected.members)
    space.store.publish('originals', 'russia/authorities/fns/sme/2026/2026-03-10/statistics',
                        {'source.json': b'3'}, basis='3', metadata={'original_names': {'source.json': '3.json'}})
    assert folder(space, path).size == 3
    before = space.store.list()
    for chosen in (selected, selected.select(member_ids=[selected.members[1].relative_path])):
        expected = {PurePosixPath(ref.relative_path).relative_to(path).as_posix(): space.store.read(ref)
                    for ref in chosen.members}
        progress = []
        with export_zip(space, chosen, progress=progress.append) as download:
            assert progress == list(range(len(chosen.members) + 1))
            assert download.sha256 == sha256(download.path.read_bytes()).hexdigest()
            assert download.size == download.path.stat().st_size
            with ZipFile(download.path) as archive:
                assert tuple(archive.namelist()) == download.members
                assert {name: archive.read(name) for name in archive.namelist()} == expected
        assert not download.path.exists()
    assert before == space.store.list()


def test_original_folder_exports_current_name_and_frozen_selection_pins_old_bytes(tmp_path):
    path = 'originals/russia/authorities/cbr/funding'
    target = 'cbr.funding.dep_corp'
    with DataSpace.open(tmp_path, mode='offline') as profile:
        old, = profile.capture(target, '', b'old', filename='Foo.XLSX')
        frozen = profile.folder(path)
        current, = profile.capture(target, '', b'new', filename='Foo.XLSX')
        assert old.key != current.key
        assert old.relative_path == current.relative_path == path + '/Foo.XLSX'

    with DataSpace.open(tmp_path, create=False, mode='offline') as profile:
        selected = profile.folder(path).select([current.relative_path])
        for choice, ref, expected in ((path, current, b'new'), (selected, current, b'new'), (frozen, old, b'old')):
            with profile.export_zip(choice, recursive=False) as download:
                assert download.members == ('Foo.XLSX',)
                assert download.sources == (ref,)
                with ZipFile(download.path) as archive:
                    assert archive.read('Foo.XLSX') == expected

        with profile.export_zip((current, old)) as download:
            digest = download.sha256
            with ZipFile(download.path) as archive:
                assert {name: archive.read(name) for name in archive.namelist()} == {
                    f'dep-corp/{old.revision}/Foo.XLSX': b'old',
                    f'dep-corp/{current.revision}/Foo.XLSX': b'new',
                }
        with profile.export_zip((old, current)) as download:
            assert download.sha256 == digest
        # A publisher can revert to an earlier file. Revision numbers alone
        # cannot determine what a new folder selection should contain.
        reverted, = profile.capture(target, '', b'old', filename='Foo.XLSX')
        assert reverted == old
        assert profile.folder(path).members == (old,)
        with profile.export_zip(selected) as download:
            with ZipFile(download.path) as archive:
                assert archive.read('Foo.XLSX') == b'new'


def test_distinct_issues_with_the_same_public_name_and_revision_number(tmp_path):
    with DataSpace.open(tmp_path, mode='offline') as profile:
        first, = profile.capture('fns.sme', '2026-01-10', b'first', filename='report.json')
        second, = profile.capture('fns.sme', '2026-02-10', b'second', filename='report.json')
        other, = profile.capture('fns.sme', '2026-03-10', b'other', filename='March.json')
        assert first.revision == second.revision
        with profile.export_zip((first, second, other)) as download:
            with ZipFile(download.path) as archive:
                assert {name: archive.read(name) for name in archive.namelist()} == {
                    f'2026/2026-01-10/statistics/{first.revision}/report.json': b'first',
                    f'2026/2026-02-10/statistics/{second.revision}/report.json': b'second',
                    'March.json': b'other',
                }


def test_shallow_and_cross_folder_exports(space):
    books = folder(space, 'wiki/product')
    edition = PurePosixPath(books.members[0].relative_path).parts[3]
    with export_zip(space, f'wiki/product/test/{edition}', recursive=False) as download:
        assert download.members == ('a.txt',)
    with export_zip(space, space.store.list()) as download:
        assert {name.split('/')[0] for name in download.members} == {'originals', 'wiki'}
        assert len(download.members) == 4


@pytest.mark.parametrize('bad', [
    'wiki/product/../private', 'wiki/product/./files', '/wiki/private', 'wiki//reports',
    '.stratbox', '_registry/catalog', 'universe/economy/database', 'originals/russia/.private',
])
def test_internal_and_unsafe_selections_are_rejected(space, bad):
    with pytest.raises(ValueError):
        folder(space, bad)


def test_refuse_forged_refs_duplicates_and_limits(space):
    selected = folder(space, 'originals')
    first = selected.members[0]
    with pytest.raises(ValueError):
        selected.select([first.relative_path, first.relative_path])
    with pytest.raises(ValueError):
        selected.select([folder(space, 'wiki').members[0].relative_path])
    for refs in ((replace(first, sha256='0' * 64),), (replace(first, space_id='other'),),
                 replace(selected, path='wiki'), replace(selected, space_id='other')):
        with pytest.raises(ValueError), export_zip(space, refs):
            pytest.fail('A fabricated selection produced a download.')
    with pytest.raises(ArchiveError), export_zip(space, [first, first]):
        pytest.fail('A duplicate member produced a download.')
    for limits in ({'max_members': 1}, {'max_bytes': 1}, {'max_output_bytes': 10}):
        with pytest.raises(ArchiveError), export_zip(space, selected, **limits):
            pytest.fail('An over-budget selection produced a download.')


def test_modified_file_or_link_is_never_delivered(space, tmp_path):
    selected = folder(space, 'originals')
    ref = selected.members[0]
    source = space.store.path(ref)
    original = source.read_bytes()
    for data in (b'0', b'changed'):
        source.write_bytes(data)
        with pytest.raises((ValueError, OSError, RuntimeError)), export_zip(space, selected):
            pytest.fail('An altered member produced a download.')
    target = tmp_path / 'replacement.json'
    target.write_bytes(original)
    source.unlink()
    try:
        source.symlink_to(target)
    except OSError:
        pytest.skip('Creating symbolic links is unavailable.')
    with pytest.raises((ValueError, OSError, RuntimeError)), export_zip(space, selected):
        pytest.fail('A linked member produced a download.')


def test_consumer_failure_and_cancel_leave_no_edition(space):
    refs = space.store.list()
    with pytest.raises(InterruptedError), export_zip(space, refs) as download:
        raise InterruptedError('browser closed')
    assert not download.path.exists()
    count = 0

    def cancel():
        nonlocal count
        count += 1
        if count == 3:
            raise InterruptedError('cancel encoding')

    with pytest.raises(InterruptedError), export_zip(space, refs, checkpoint=cancel):
        pytest.fail('A cancelled operation produced a download.')
    assert space.store.list() == refs
