"""One source inventory, one selection, two recipient representations, zero repairs."""
from dataclasses import replace
from hashlib import sha256
from zipfile import ZipFile

import pytest

from stratbox.core.formats.archives.members import ArchiveError
from stratbox.sdk import DataSpace
from stratbox.sdk.space.results.scratch import Scratch


def _inventory(root):
    return {path.relative_to(root): sha256(path.read_bytes()).hexdigest()
            for path in root.rglob('*') if path.is_file() and path.name != "space.lock"}


def _publish(space, name='report.json', body=b'first'):
    ref, = space.capture('fns.sme', '2026-01-10', body, filename=name)
    return ref


def test_files_zip_same_selection(tmp_path):
    root = tmp_path / 'data'
    with DataSpace.open(root, mode='offline') as space:
        first = _publish(space)
        original = root / first.relative_path
        original.unlink()
        assert space.store.probe(first) == 'restorable'
        before = _inventory(root)
        frozen = space.freeze((first,))
        with space.offer(frozen) as files:
            assert files.state == 'offered' and files.path != original
            assert files.path.is_file() and not files.path.is_relative_to(root)
            values = {name: b''.join(files.chunks(name)) for name in files.members}
            assert values == {'report.json': b'first'}
            assert files.state == 'consumed'
            with space.offer(frozen, operation='operation.delivery.zip') as archive:
                assert archive.members == files.members
                assert archive.descriptor.selection_digest == files.descriptor.selection_digest
                assert archive.descriptor.package_digest != files.descriptor.package_digest
                with ZipFile(archive.path) as zipped:
                    assert values == {name: zipped.read(name) for name in zipped.namelist()}
                assert archive.state == 'offered'
        assert files.closed and archive.closed and not files.path.exists() and not archive.path.exists()
        assert _inventory(root) == before and not original.exists()


def test_frozen_names_across_redelivery(tmp_path):
    with DataSpace.open(tmp_path) as space:
        first = _publish(space)
        second = _publish(space, body=b'second')
        selected = space.freeze((first, second))
        visible = space.freeze('originals')
        assert len(set(selected.members)) == 2
        assert _publish(space) == first
        assert space.folder('originals').members == (first,)
        with space.export_files(visible) as prior:
            assert prior.path.read_bytes() == b'second'
        with space.export_files(selected) as files, space.export_zip(selected) as archive:
            with ZipFile(archive.path) as encoded:
                assert set(path.read_bytes() for path in files.paths) == {b'first', b'second'}
                assert [encoded.read(name) for name in files.members] == [p.read_bytes() for p in files.paths]


def test_unopened_inventory_and_detached_lease(tmp_path):
    root = tmp_path / 'data'
    with DataSpace.open(root) as space:
        ref = _publish(space)
    before = _inventory(root)
    with DataSpace.read_only(root) as reader:
        assert reader.member(ref.key) == ref
        with reader.offer(ref) as offered:
            reader.close()
            assert b''.join(offered.chunks()) == b'first'
            with pytest.raises(ValueError):
                reader.offer(ref)
    assert before == _inventory(root)
    assert not offered.path.exists()
    with pytest.raises(FileNotFoundError):
        DataSpace.read_only(tmp_path / 'missing')
    assert not (tmp_path / 'missing').exists()


def test_transfer_cleanup(tmp_path):
    root, scratch = tmp_path / 'data', tmp_path / 'scratch'
    scratch.mkdir()
    with DataSpace.open(root) as space:
        ref = _publish(space)
        with pytest.raises(ValueError), space.offer(ref, scratch=root):
            pytest.fail('A data-space child was used as transfer scratch.')
        with pytest.raises(ArchiveError), space.offer(ref, max_scratch_bytes=1, scratch=scratch):
            pytest.fail('A scratch limit was ignored.')
        with pytest.raises(InterruptedError), space.export_zip(ref, scratch=scratch) as item:
            raise InterruptedError('Disconnected.')
        assert item.closed and not item.path.exists()
        with space.offer(ref, scratch=scratch) as lease:
            stream = lease.chunks()
            assert next(stream) == b'first'
            lease.cancel()
            assert lease.state == 'cancelled'
            assert not lease.path.exists()
            with pytest.raises(ValueError):
                next(stream)
        assert not [path for path in scratch.rglob('*') if path.is_file()]


def test_crash_cleanup_respects_live_locks(tmp_path):
    with DataSpace.open(tmp_path / 'data') as space:
        active = Scratch.allocate(space.root, space.space_id, tmp_path, -1)
        try:
            assert space.clean_transfers(scratch=tmp_path) == 0
            assert active.path.exists()
            active.lock.close()
            active.lock = None
            assert space.clean_transfers(scratch=tmp_path) == 1
            assert not active.path.exists()
        finally:
            active.close()


def test_revalidate_frozen_membership_and_reject_bad_receipt(tmp_path):
    with DataSpace.open(tmp_path) as space:
        ref = _publish(space)
        frozen = space.freeze(ref)
        forged = replace(frozen, entries=(replace(frozen.entries[0], name='forged.txt'),))
        with pytest.raises(ValueError), space.offer(forged):
            pytest.fail('A fabricated name passed revalidation.')
        path, = (tmp_path / '_registry/catalog/receipts').rglob('*.json')
        path.write_bytes(b'{}')
        with pytest.raises(ValueError), space.offer(frozen):
            pytest.fail('An incomplete publication receipt was accepted.')


def test_publisher_zip_is_an_opaque_member(tmp_path):
    with DataSpace.open(tmp_path) as space:
        ref, = space.capture('cbr.reporting_forms.f101', '2026-04-01', b'publisher',
                             filename='101-20260401.zip')
        with space.offer(ref) as files, space.export_zip(ref) as bundle:
            with ZipFile(bundle.path) as zipped:
                assert files.path.read_bytes() == zipped.read(files.members[0]) == b'publisher'


def test_form_records_reopened_as_files_and_zip(tmp_path):
    from tests.integration.standard_routes.test_selected_cbr_forms import form_archive

    task, target = 'scenario.series.refresh', 'cbr.reporting_forms.f101'
    with DataSpace.open(tmp_path, mode='offline') as space:
        (space.incoming(target) / '101-20260401.zip').write_bytes(form_archive())
        run = space.run(task, target=target, issue='2026-04-01')
        assert len(run.technical_refs) == 2 and len(run.records_refs) == 1
        exact = run.records_refs[0]
        (tmp_path / exact.relative_path).unlink()
    before = _inventory(tmp_path)
    with DataSpace.read_only(tmp_path) as reader:
        opened = reader.open_result(task, run.run_id)
        assert opened.primary() == (exact,)
        frozen = reader.freeze(opened)
        with reader.export_files(frozen) as files, reader.export_zip(frozen) as bundle:
            assert files.sources == bundle.sources == (exact,)
            with ZipFile(bundle.path) as archive:
                assert archive.namelist() == list(files.members)
                assert archive.read(files.members[0]) == files.path.read_bytes() == reader.read(exact)
        with reader.export_zip(opened.technical_refs[:1], mode='replay') as companion:
            assert set(companion.sources) == set(opened.technical_refs)
    assert before == _inventory(tmp_path)


def test_changed_during_copy_and_rejected_scratch_leave_no_files(tmp_path):
    root, scratch = tmp_path / 'data', tmp_path / 'scratch'
    scratch.mkdir()
    with DataSpace.open(root) as space:
        ref = _publish(space)

        def replace_before_copy(count):
            if count == 0:
                (root / ref.relative_path).write_bytes(b'wrong')

        with pytest.raises((ValueError, RuntimeError, OSError)):
            with space.offer(ref, progress=replace_before_copy, scratch=scratch):
                pytest.fail('Changed bytes reached an offer.')
        assert not [path for path in scratch.rglob('*') if path.is_file()]


def test_writable_session_rejects_an_incomplete_edition_but_allows_exact_use(tmp_path):
    with DataSpace.open(tmp_path) as space:
        one, two = space.store.publish('wiki', 'sample/edition', {'a.txt': b'a', 'b.txt': b'b'},
                                       basis='first', metadata={})
        with pytest.raises(ValueError), space.offer(one, mode='edition'):
            pytest.fail('Incomplete edition.')
        with space.offer(one, mode='exact') as single:
            assert single.path.read_bytes() == b'a'
        with space.export_zip((one, two), mode='edition') as complete:
            assert complete.members == ('a.txt', 'b.txt')


def test_query_sends_only_one_pinned_csv(tmp_path):
    from tests.integration.space.test_universe import approved, records

    with DataSpace.open(tmp_path) as space:
        model = space.universe
        snapshot = model.integrate((records(space.store),), strict=True, **approved(model))
        frozen = space.freeze(snapshot.snapshot_id, mode='query')
    before = _inventory(tmp_path)
    with DataSpace.read_only(tmp_path) as reader:
        with reader.export_files(frozen) as files, reader.export_zip(frozen) as archive:
            assert files.members == archive.members == ('query.csv',)
            assert not files.sources
            with ZipFile(archive.path) as zipped:
                assert zipped.namelist() == ['query.csv']
                body = zipped.read('query.csv')
                assert body == files.path.read_bytes() and b'enterprise-count' in body
    assert _inventory(tmp_path) == before
