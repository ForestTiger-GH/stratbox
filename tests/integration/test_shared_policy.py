"""Shared publication decisions and local receipt inspection, without a network."""
from concurrent.futures import ThreadPoolExecutor
from contextlib import nullcontext
import os

import pytest

from stratbox.sdk.space import DataSpace, SharedRoot, SpaceResult
from stratbox.sdk.space.results.receipts import receipt
from tests.domains_target.fns.fixtures import encoded, fixture
from tests.integration.test_shared_location import Files


TASK = 'scenario.series.refresh'
SOURCE = {'target': 'fns.sme', 'issue': '2026-11-10'}


@pytest.fixture
def files(tmp_path):
    folder = tmp_path / 'exchange'
    folder.mkdir()
    return Files(folder)


def root(tmp_path, files, user='one', **policy):
    return SharedRoot(lambda: nullcontext(files), state=tmp_path / user, **policy)


def seed(space):
    (space.incoming('fns.sme') / 'manual.json').write_bytes(encoded(fixture(count=2)))


def original(space, name='one'):
    ref, = space.store.publish('originals', 'russia/authorities/cbr/category/rolling/' + name,
                               {'source.xlsx': name.encode()}, basis='local',
                               metadata={'original_names': {'source.xlsx': name + '.xlsx'}})
    return ref


@pytest.mark.parametrize('policy', [
    {'publication': 'sometimes'}, {'partial': True}, {'intake': 1},
    {'roles': []}, {'roles': 'wiki'}, {'roles': ['wiki', 'universe']},
    {'roles': [['originals']]},
])
def test_bad_policy_is_rejected_before_connection(tmp_path, policy):
    with pytest.raises(ValueError, match='directory.invalid'):
        SharedRoot(lambda: pytest.fail('unexpected connection'), state=tmp_path, **policy)


def test_manual_publication_cannot_expand_roles(tmp_path, files):
    allowed = ['originals']
    location = root(tmp_path, files, publication='manual', roles=allowed)
    allowed.append('records')
    with DataSpace.open(location, mode='offline') as space:
        seed(space)
        result = space.run(TASK, **SOURCE)
        assert result.records_refs and result.original_refs
        assert location.last is None and not files.writes
        with pytest.raises(PermissionError, match='roles_forbidden'):
            location.publish(space, result, roles=('records', 'originals'))
        assert not files.writes
        report = location.publish(space, result)
        assert report.status == 'confirmed' and report.total == 1
        assert files.writes[0] == result.original_ref.relative_path
        assert not (files.base / 'records').exists()


def test_submit_filters_before_transfer_and_reopening_only_reads(tmp_path, files):
    location = root(tmp_path, files, roles=('originals',))
    with DataSpace.open(location, mode='offline') as space:
        seed(space)
        result = space.submit(TASK, **SOURCE).result(timeout=30)
        assert result.records_refs and location.last.confirmed == 1
        assert files.writes[0] == result.original_ref.relative_path
        assert not (files.base / 'records').exists()
        before = location.last
        assert space.open_result(TASK, result.run_id).snapshot_id == result.snapshot_id
        assert location.last is before


def test_read_only_directory_and_opt_in_refresh(tmp_path, files, monkeypatch):
    writer = root(tmp_path, files)
    with DataSpace.open(writer, mode='offline') as space:
        writer.publish(space, receipt(space, 'sample', (original(space),)))
    before = tuple(files.writes)
    reader = root(tmp_path, files, 'two', intake=False, publication='never')
    with monkeypatch.context() as patch:
        patch.setattr(files, 'stat', lambda *_: pytest.fail('unexpected automatic intake'))
        space = DataSpace.open(reader, mode='offline')
    with space:
        assert reader.imported == 0 and space.store.list() == ()
        assert reader.refresh(space) == 1
        result = receipt(space, 'sample', space.store.list())
        assert space._complete(result) is result
        with pytest.raises(PermissionError, match='publication_forbidden'):
            reader.publish(space, result)
        assert tuple(files.writes) == before


@pytest.mark.parametrize('role', ['readables', 'records', 'wiki'])
def test_exact_subset_keeps_computation_without_sending_other_members(tmp_path, files, role):
    location = root(tmp_path, files)
    with DataSpace.open(location, mode='offline') as space:
        one, two = space.store.publish(role, 'sample/edition',
            {'a.csv': b'a', 'b.csv': b'b'}, basis='pair', metadata={})
        subset = receipt(space, 'sample', (one,))
        assert space._complete(subset) is subset
        assert location.last.status == 'skipped'
        assert location.last.details['code'] == 'directory.incomplete_edition'
        assert not location.last.attempt and not files.writes
        with pytest.raises(ValueError, match='incomplete_edition'):
            location.publish(space, subset)
        assert not files.writes
        full = receipt(space, 'sample', (one, two))
        assert location.publish(space, full).confirmed == 2


def test_primary_projection_cannot_silently_add_a_companion(tmp_path, files):
    location = root(tmp_path, files, publication='manual')
    with DataSpace.open(location, mode='offline') as space:
        refs = space.store.publish('readables', 'sample/forms',
            {'a.csv': b'a', 'a.csv.preservation.json': b'{}'}, basis='pair', metadata={})
        result = receipt(space, 'dbf_csv', refs)
        assert len(result.primary()) == 1
        with pytest.raises(ValueError, match='incomplete_edition'):
            location.publish(space, result, primary=True)
        assert not files.writes


def test_private_evidence_does_not_leave_the_space(tmp_path, files):
    location = root(tmp_path, files, roles=('wiki',))
    with DataSpace.open(location, mode='offline') as space:
        refs = space.store.publish('wiki', 'sample/reports',
            {'a.csv': b'a', 'note.json': b'{}'}, basis='pair', metadata={},
            display={'a.csv': 'a.csv', 'note.json': '.evidence/note.json'})
        result = receipt(space, 'sample', refs)
        assert location.publish(space, result).confirmed == 1
        assert not any('note.json' in path for path in files.writes)
        assert not (files.base / '.stratbox').exists()


@pytest.mark.parametrize('partial', ['sources', 'never'])
def test_partial_results_never_advance_the_release(tmp_path, files, partial):
    location = root(tmp_path, files, partial=partial)
    with DataSpace.open(location, mode='offline') as space:
        book, = space.store.publish('wiki', 'sample/reports', {'a.csv': b'a'}, basis='test', metadata={})
        result = receipt(space, TASK, (original(space), book), outcome='partial', request={'product': True})
        assert space._complete(result) is result
        assert not (files.base / 'wiki').exists()
        assert location.releases() == ()
        if partial == 'sources':
            assert location.last.status == 'partial'
            assert files.writes == [result.original_ref.relative_path]
        else:
            assert location.last.status == 'skipped'
            assert location.last.details['code'] == 'directory.partial_forbidden'
            with pytest.raises(PermissionError, match='partial_forbidden'):
                location.publish(space, result)
            assert not files.writes


def test_auto_without_allowed_output_is_a_local_skip(tmp_path, files):
    location = root(tmp_path, files, roles=('wiki',))
    with DataSpace.open(location, mode='offline') as space:
        result = receipt(space, 'sample', (original(space),))
        assert space._complete(result) is result
        assert location.last.details['code'] == 'directory.no_public_files'
        assert not files.writes


def test_resumed_batch_releases_writer_gate_before_staging(tmp_path, files, monkeypatch):
    location = root(tmp_path, files, roles=('originals',))
    with DataSpace.open(location, mode='offline') as space:
        seed(space)
        plan = space.prepare('sources_batch', members=[
            SOURCE, {'target': 'fns.1yur', 'issue': '2026-11-01', 'required': False}])
        first = space.run(plan)
        assert first.outcome == 'partial'
        complete = space._complete

        def gate_available():
            if not space._gate.acquire(timeout=3):
                return False
            space._gate.release()
            return True

        def check_gate(result):
            with ThreadPoolExecutor(max_workers=1) as pool:
                assert pool.submit(gate_available).result(timeout=6)
            return complete(result)

        monkeypatch.setattr(space, '_complete', check_gate)
        second = space.resume_batch(plan, first.run_id)
        assert second.run_id != first.run_id
        assert location.last.run_id == second.run_id
        assert location.last.status == 'partial' and location.last.confirmed == 1


def test_saved_runs_reject_changed_manifest_and_edition_receipt(tmp_path):
    with DataSpace.open(tmp_path, mode='offline') as space:
        output = original(space)
        ok = receipt(space, 'sample', (output,))
        broken = receipt(space, 'sample', (output,))
        manifest = broken.manifest_path
        body = manifest.read_text(encoding='utf-8')
        assert '"position": "originals"' in body
        manifest.write_text(body.replace('"position": "originals"', '"position": "wiki"'), encoding='utf-8')
        assert [row.run_id for row in space.saved_runs('sample')] == [ok.run_id]
        receipt_path, = (space.root / '_registry/catalog/receipts').rglob('*.json')
        receipt_path.write_text('{}', encoding='utf-8')
        assert space.saved_runs('sample') == ()


def test_saved_runs_ignore_corruption_and_order_valid_receipts_by_mtime(tmp_path):
    with DataSpace.open(tmp_path, mode='offline') as space:
        assert space.saved_runs('sample') == ()
        assert not (space.root / '.stratbox/runs/sample').exists()
        for limit in (True, 0, -1, 1.5):
            with pytest.raises(ValueError):
                space.saved_runs('sample', limit=limit)
        with pytest.raises(ValueError):
            space.saved_runs('../sample')
        good = original(space)
        older = receipt(space, 'sample', (good,), run_id='zzz')
        newer = receipt(space, 'sample', (good,), run_id='aaa')
        os.utime(older.manifest_path, (1000000000, 1000000000))
        os.utime(newer.manifest_path, (1100000000, 1100000000))
        receipt(space, 'other', (good,))
        receipt(space, 'sample', (good,), outcome='partial')
        receipt(space, 'sample', (good,), outcome='failed')
        broken = receipt(space, 'sample', (good,))
        broken.manifest_path.write_text('{', encoding='utf-8')
        changed = original(space, 'changed')
        receipt(space, 'sample', (changed,))
        space.store.path(changed).write_bytes(b'wrong')
        view = space.store.path(good)
        view.unlink()
        rows = space.saved_runs('sample')
        assert isinstance(rows, tuple) and all(isinstance(item, SpaceResult) for item in rows)
        assert [item.run_id for item in rows] == ['aaa', 'zzz']
        assert space.saved_runs('sample', limit=1)[0].snapshot_id == newer.snapshot_id
        assert not view.exists()
    with DataSpace.open(tmp_path, create=False, mode='offline') as space:
        assert [item.run_id for item in space.saved_runs('sample')] == ['aaa', 'zzz']
