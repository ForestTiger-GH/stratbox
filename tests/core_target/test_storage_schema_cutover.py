"""Foreign persisted formats fail admission without modifying prior evidence."""
import json
import sqlite3

import pytest

from stratbox.core.effects.state import FileEffectState
from stratbox.core.notifications.state import FileNotificationState
from stratbox.core.storage.evidence.store import StateEvidenceStore
from stratbox.core.storage.datasets.stores import FileDatasetStore
from stratbox.core.storage.schema import STORAGE_EPOCH, ensure_directory_schema, validate_directory_schema, validate_sqlite_schema
from stratbox.core.storage.source_state.sqlite import SQLiteSourceState
from stratbox.sdk import LocalProfile


def contents(root):
    return {str(path.relative_to(root)): path.read_bytes() for path in root.rglob('*') if path.is_file()}


@pytest.mark.parametrize('owner', ['source_state', 'effects', 'notifications'])
def test_unmarked_sqlite_is_rejected_before_writes_or_sidecars(tmp_path, owner):
    directory = tmp_path / 'owner'
    directory.mkdir()
    name = {'source_state': 'source.sqlite', 'effects': 'effects.sqlite', 'notifications': 'dispatch.sqlite'}[owner]
    path = directory / name
    with sqlite3.connect(path) as db:
        db.execute('CREATE TABLE old_receipts(id TEXT, payload TEXT)')
        db.execute('INSERT INTO old_receipts VALUES (?,?)', ('unknown-effect', 'must survive'))
    before = contents(tmp_path)
    factory = {'source_state': lambda: SQLiteSourceState(path), 'effects': lambda: FileEffectState(directory),
        'notifications': lambda: FileNotificationState(directory)}[owner]
    with pytest.raises(ValueError, match='storage.schema_incompatible'):
        factory()
    assert contents(tmp_path) == before
    assert not (directory / 'archive').exists()


@pytest.mark.parametrize('factory', [StateEvidenceStore.open, FileDatasetStore])
def test_unmarked_directory_retains_all_bytes(factory, tmp_path):
    old = tmp_path / 'old'
    old.mkdir()
    (old / 'original.data').write_bytes(b'original immutable bytes and old evidence')
    before = contents(tmp_path)
    with pytest.raises(ValueError, match='storage.schema_incompatible'):
        factory(old)
    assert contents(tmp_path) == before


def test_profile_refuses_old_state_before_creating_artifact_roots(tmp_path):
    old = tmp_path / 'old'
    old.mkdir()
    (old / 'source-state.sqlite').write_bytes(b'old database')
    before = contents(tmp_path)
    with pytest.raises(ValueError, match='storage.schema_incompatible'):
        LocalProfile(old, artifact_root=tmp_path / 'artifacts')
    assert contents(tmp_path) == before and not (tmp_path / 'artifacts').exists()


def test_schema_owner_and_epoch_are_both_required(tmp_path):
    ensure_directory_schema(tmp_path / 'journal', 'journal')
    assert validate_directory_schema(tmp_path / 'journal', 'journal')
    with pytest.raises(ValueError, match='storage.schema_incompatible'):
        validate_directory_schema(tmp_path / 'journal', 'datasets')
    path = tmp_path / 'journal' / 'schema.json'
    value = json.loads(path.read_text())
    value['epoch'] = STORAGE_EPOCH + 1
    path.write_text(json.dumps(value))
    before = contents(tmp_path)
    with pytest.raises(ValueError, match='storage.schema_incompatible'):
        StateEvidenceStore.open(path.parent)
    assert contents(tmp_path) == before


def test_new_sqlite_reopens_and_rejects_foreign_owner(tmp_path):
    path = tmp_path / 'state.sqlite'
    state = SQLiteSourceState(path)
    state.close()
    validate_sqlite_schema(path, 'source_state')
    with pytest.raises(ValueError, match='storage.schema_incompatible'):
        validate_sqlite_schema(path, 'effects')
    reopened = SQLiteSourceState(path)
    reopened.close()


def test_unindexed_wal_cannot_be_reinterpreted_as_an_empty_database(tmp_path):
    path = tmp_path / 'source.sqlite'
    (tmp_path / 'source.sqlite-wal').write_bytes(b'prior uncheckpointed evidence')
    before = contents(tmp_path)
    with pytest.raises(ValueError, match='storage.schema_incompatible'):
        SQLiteSourceState(path)
    assert contents(tmp_path) == before
