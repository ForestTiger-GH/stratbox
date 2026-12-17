"""Restart explicit layout changes without adopting or destroying local edits."""

import pytest

from stratbox.sdk import DataSpace
from tests.integration.space.test_publication_views import BOOK, FIRST, PRODUCT, _legacy


def _interrupt(space, monkeypatch):
    def stop():
        raise OSError('interrupted after recording the move')

    with monkeypatch.context() as patch:
        patch.setattr(space.store, '_sync_views', stop)
        with pytest.raises(OSError, match='interrupted'):
            space.migrate_layout(apply=True)


def test_same_session_can_inspect_then_finish_durable_move(tmp_path, monkeypatch):
    with DataSpace.open(tmp_path) as space:
        old = _legacy(space)
        _interrupt(space, monkeypatch)
        pending = space.migrate_layout()
        assert {p.key for p in pending if p.state == 'pending'} == {ref.key for ref in old}
        assert {f.key for f in space.audit_layout() if f.state == 'pending'} == {ref.key for ref in old}
        assert not (tmp_path / FIRST).exists() and all((tmp_path / r.key).exists() for r in old)
        assert space.migrate_layout(apply=True) == pending
        assert (tmp_path / FIRST).read_bytes() == b'old'
        assert not any((tmp_path / r.key).exists() for r in old)
        assert not space.migrate_layout()


@pytest.mark.parametrize('alias', (False, True))
def test_reopening_preserves_manual_edit_after_interruption(tmp_path, monkeypatch, alias):
    with DataSpace.open(tmp_path) as space:
        if alias:
            old, = space.store.publish('wiki', 'banking-forms/default', {BOOK: b'old'},
                metadata={'target': PRODUCT}, basis='initial', display={BOOK: 'default/' + BOOK})
        else:
            old = _legacy(space)[0]
        dest = next(item.relative_path for item in space.migrate_layout() if item.key == old.key)
        _interrupt(space, monkeypatch)
        source = tmp_path / old.relative_path
        assert any(row.path == old.relative_path and row.state == 'pending' for row in space.audit_layout())
        source.write_bytes(b'local edit')
    for _ in range(2):
        with DataSpace.open(tmp_path, create=False) as space:
            assert source.read_bytes() == b'local edit'
            assert (tmp_path / dest).read_bytes() == space.read(old) == b'old'
            assert not space.migrate_layout()
            assert any(row.path == old.relative_path and row.state == 'review' for row in space.audit_layout())


def test_conflicting_destination_takes_precedence_over_restorable_source(tmp_path):
    with DataSpace.open(tmp_path) as space:
        old = _legacy(space)[0]
        (tmp_path / old.key).unlink()
        (tmp_path / FIRST).write_bytes(b'manual')
        plan = next(item for item in space.migrate_layout() if item.key == old.key)
        finding = next(item for item in space.audit_layout() if item.key == old.key)
        assert plan.state == finding.state == 'conflict'
        assert plan.reason == finding.reason and finding.relative_path == FIRST
        with pytest.raises(FileExistsError):
            space.migrate_layout(apply=True)
        assert (tmp_path / FIRST).read_bytes() == b'manual'


@pytest.mark.parametrize('interrupted', (False, True))
def test_case_variant_blocks_initial_plan_and_replay(tmp_path, monkeypatch, interrupted):
    with DataSpace.open(tmp_path) as space:
        old = _legacy(space)
        if interrupted:
            _interrupt(space, monkeypatch)
        other = (tmp_path / FIRST).with_suffix('.CSV')
        other.write_bytes(b'local')
        plan = next(row for row in space.migrate_layout() if row.key == old[0].key)
        assert plan.state == 'conflict' and 'Case-insensitive' in plan.reason
        assert any(row.key == old[0].key and row.state == 'conflict' for row in space.audit_layout())
        with pytest.raises(FileExistsError, match='Case-insensitive'):
            space.migrate_layout(apply=True)
        assert other.read_bytes() == b'local' and all((tmp_path / ref.key).exists() for ref in old)
        other.unlink()
        assert space.migrate_layout(apply=True)
        assert (tmp_path / FIRST).read_bytes() == b'old'


def test_recovery_rechecks_retained_bytes_even_with_existing_target(tmp_path, monkeypatch):
    with DataSpace.open(tmp_path) as space:
        old = _legacy(space)[0]
        _interrupt(space, monkeypatch)
        (tmp_path / FIRST).write_bytes(b'old')
        space.store._object(old.sha256).write_bytes(b'corrupted')
        with pytest.raises(ValueError, match='changed'):
            space.migrate_layout(apply=True)
        assert (tmp_path / old.key).read_bytes() == (tmp_path / FIRST).read_bytes() == b'old'


def test_replay_rechecks_every_destination_before_writing_first(tmp_path, monkeypatch):
    with DataSpace.open(tmp_path) as space:
        old = _legacy(space)
        plan = space.migrate_layout()
        _interrupt(space, monkeypatch)
        last = tmp_path / plan[-1].relative_path
        last.write_bytes(b'local')
        with pytest.raises(FileExistsError):
            space.migrate_layout(apply=True)
        assert last.read_bytes() == b'local'
        assert all((tmp_path / ref.key).exists() for ref in old)
        assert not any((tmp_path / row.relative_path).exists() for row in plan[:-1])
