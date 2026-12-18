"""Fail-closed exact verification of a complete recovery package."""
from __future__ import annotations
from stratbox.shared.errors import StratboxValueError
from hashlib import sha256
import json
import os
from pathlib import Path
import sqlite3
import tempfile
from stratbox.shared.data.materials.carriers import ImmutableMaterialRef
from stratbox.shared.data.datasets.models import SnapshotRef
from stratbox.shared.data.codecs.portable import restore_tree
from stratbox.shared.identity import ByteIdentity
from stratbox.core.storage.checkpoints import json_bytes as _json, read_json as _read_json, file_identity as _file_identity
from stratbox.core.recovery.contracts import RecoveryLimits
from stratbox.core.recovery.io import _relative, _file_entries
from stratbox.core.recovery.checkpoint import _validate_cut

def validate_recovery_package(directory, *, limits=None, admitted_types=None, payload_codecs=None):
    """Verify identities and coverage before exposing any restored provider."""
    limits, root = limits or RecoveryLimits(), Path(directory).resolve()
    if any((root / name).is_symlink() or not (root / name).is_file()
           for name in ('manifest.json', 'files.jsonl')):
        raise StratboxValueError('recovery.regular_file_required')
    manifest = _read_json(root / 'manifest.json', limits.max_manifest_bytes)
    required = {'format', 'core_version', 'created_at', 'profile', 'owners', 'files', 'bytes',
                'index_sha256', 'index_bytes', 'dependencies', 'dependency_bytes', 'completeness',
                'restore_effect_policy', 'artifact_policy', 'guarantee', 'limits', 'package_id'}
    if (not isinstance(manifest, dict) or set(manifest) != required
            or not isinstance(manifest['owners'], dict)
            or not {'journal', 'source_state', 'effect_state'} <= manifest['owners'].keys()
            or manifest['owners'].keys() - {'journal', 'source_state', 'effect_state', 'notification_state'}
            or any(not isinstance(owner, dict) for owner in manifest['owners'].values())
            or any(type(manifest[name]) is not int or manifest[name] < 0
                   for name in ('files', 'bytes', 'index_bytes', 'dependencies', 'dependency_bytes'))
            or manifest['profile'] != 'local_single_coordinator'
            or manifest['completeness'] != 'verified_at_cut'):
        raise StratboxValueError('recovery.manifest_identity_invalid')
    claimed = manifest.get('package_id')
    if (manifest.get('format') != 'stratbox.recovery.v4'
            or manifest.get('restore_effect_policy') != 'close_prior_occurrence_namespace'
            or manifest.get('artifact_policy') != 'verify_original_provider_scopes'
            or manifest.get('guarantee') not in {'self-contained', 'external-dependent'}
            or claimed != sha256(_json({key: value for key, value in manifest.items() if key != 'package_id'})).hexdigest()):
        raise StratboxValueError('recovery.manifest_identity_invalid')
    index = _file_identity(root / 'files.jsonl', limits.max_index_bytes)
    if (index.sha256, index.size) != (manifest['index_sha256'], manifest['index_bytes']):
        raise StratboxValueError('recovery.index_identity_conflict')
    count = total = 0
    # Exact duplicate-path detection uses a temporary disk index, not a growing
    # Python set. This validator accepts packages larger than process memory.
    with tempfile.TemporaryDirectory(prefix='stratbox-recovery-verify-') as temp:
        with sqlite3.connect(Path(temp) / 'paths.sqlite') as db:
            db.execute('CREATE TABLE paths(path TEXT PRIMARY KEY, sha256 TEXT NOT NULL, size INTEGER NOT NULL)')
            for item in _file_entries(root, limits):
                if item['path'] in {'manifest.json', 'files.jsonl'}:
                    raise StratboxValueError('recovery.file_entry_invalid')
                try:
                    db.execute('INSERT INTO paths VALUES(?,?,?)', (item['path'], item['sha256'], item['size']))
                except sqlite3.IntegrityError:
                    raise StratboxValueError('recovery.duplicate_path') from None
                identity = _file_identity(_relative(root, item['path']), limits.max_file_bytes)
                if (identity.sha256, identity.size) != (item['sha256'], item['size']):
                    raise StratboxValueError('recovery.file_identity_conflict')
                count += 1; total += identity.size
                if count > limits.max_files or total > limits.max_bytes:
                    raise StratboxValueError('recovery.package_limit')
            required = ['journal/schema.json', 'journal/stream-id', 'journal/ledger.sqlite', 'source-state.sqlite',
                        'effects/effects.sqlite', 'effects/checkpoint.json', 'effects/cold-index.jsonl', 'dependencies.jsonl']
            if 'notification_state' in manifest['owners']:
                required.append('notifications/dispatch.sqlite')
            if any(db.execute('SELECT 1 FROM paths WHERE path=?', (name,)).fetchone() is None for name in required):
                raise StratboxValueError('recovery.required_owner_missing')
            for directory, directories, files in os.walk(root):
                if any((Path(directory) / name).is_symlink() for name in directories):
                    raise StratboxValueError('recovery.regular_file_required')
                for name in files:
                    path = Path(directory) / name
                    relative = path.relative_to(root).as_posix()
                    if path.is_symlink() or not path.is_file():
                        raise StratboxValueError('recovery.regular_file_required')
                    if relative not in {'manifest.json', 'files.jsonl'} and db.execute(
                            'SELECT 1 FROM paths WHERE path=?', (relative,)).fetchone() is None:
                        raise StratboxValueError('recovery.unindexed_file')
            dependency_count = dependency_bytes = index_bytes = 0
            db.execute('CREATE TABLE used_objects(path TEXT PRIMARY KEY)')
            with (root / 'dependencies.jsonl').open('rb') as dependencies:
                while raw := dependencies.readline(1024**2 + 1):
                    index_bytes += len(raw)
                    if len(raw) > 1024**2 or index_bytes > limits.max_index_bytes:
                        raise StratboxValueError('recovery.dependency_index_limit')
                    item = json.loads(raw)
                    if set(item) != {'kind', 'reference', 'path', 'sha256', 'size'}:
                        raise StratboxValueError('recovery.dependency_invalid')
                    stored = db.execute('SELECT sha256,size FROM paths WHERE path=?', (item['path'],)).fetchone()
                    if stored != (item['sha256'], item['size']) or not item['path'].startswith('objects/'):
                        raise StratboxValueError('recovery.dependency_not_in_inventory')
                    reference = restore_tree(item['reference'])
                    if (isinstance(reference, ImmutableMaterialRef) and
                            (item['kind'] != 'material' or reference.identity != ByteIdentity(item['sha256'], item['size']))
                            or isinstance(reference, SnapshotRef) and item['kind'] != 'dataset'
                            or not isinstance(reference, (ImmutableMaterialRef, SnapshotRef))):
                        raise StratboxValueError('recovery.dependency_binding_invalid')
                    dependency_count += 1
                    if db.execute('INSERT OR IGNORE INTO used_objects VALUES(?)', (item['path'],)).rowcount:
                        dependency_bytes += item['size']
                    if dependency_count > limits.max_files or dependency_bytes > limits.max_bytes:
                        raise StratboxValueError('recovery.dependency_limit')
            if (dependency_count, dependency_bytes) != (manifest['dependencies'], manifest['dependency_bytes']):
                raise StratboxValueError('recovery.dependency_inventory_conflict')
            if (manifest['guarantee'] == 'self-contained') != (dependency_count == 0):
                raise StratboxValueError('recovery.guarantee_conflict')
    if (count, total) != (manifest['files'], manifest['bytes']):
        raise StratboxValueError('recovery.package_inventory_conflict')
    _validate_cut(manifest['owners'])
    if (root / 'journal' / 'stream-id').read_text().strip() != manifest['owners']['journal']['checkpoint']['stream_id']:
        raise StratboxValueError('recovery.journal_identity_conflict')
    _validate_owners(root, manifest, limits=limits, admitted_types=admitted_types,payload_codecs=payload_codecs)
    return manifest


def _validate_owners(root, manifest, *, limits, admitted_types=None, payload_codecs=None):
    """Check owner semantics independently of file hashes and manifest claims."""
    from contextlib import closing
    from stratbox.core.storage.evidence.store import StateEvidenceStore
    from stratbox.core.storage.source_state import SQLiteSourceState
    from stratbox.core.storage.checkpoints import metadata
    from stratbox.core.recovery.owner_validation import validate_effects, validate_notification_cut, validate_products
    from stratbox.core.recovery.dependencies import _validate_dependency_closure
    with (
        StateEvidenceStore.checkpoint_view(root / 'journal', payload_codecs=payload_codecs,
            **manifest['owners']['journal']['limits']) as store,
        SQLiteSourceState.checkpoint_view(root / 'source-state.sqlite',
            **manifest['owners']['source_state']['limits']) as state,
    ):
        for role, checkpoint, relocated, failure in (
                ('journal', store, {'directory'}, 'recovery.journal_checkpoint_conflict'),
                ('source_state', state, {'database', 'path'}, 'recovery.source_state_checkpoint_conflict')):
            expected = manifest['owners'][role]
            checkpoint.validate_integrity()
            actual = metadata(checkpoint.recovery_metadata())
            if ({key: value for key, value in actual.items() if key not in relocated}
                    != {key: value for key, value in expected.items() if key not in relocated}):
                raise StratboxValueError(failure)
        state.validate_against(store.journal, evidence=store.evidence, max_bytes=limits.max_bytes,
            max_object_bytes=min(limits.max_file_bytes, store.max_object_bytes))
        effects = validate_effects(root, manifest['owners']['effect_state'], admitted_types=admitted_types)
        validate_products(store.product_recovery_snapshot(), effects)
        _validate_dependency_closure(root, state, effects, limits, store=store)
        # Qualify the independent receipt and outbox databases before transfer.
        for name in ('effects/effects.sqlite', 'notifications/dispatch.sqlite'):
            path = root / name
            if not path.exists():
                continue
            with closing(sqlite3.connect(path.as_uri() + '?mode=ro&immutable=1', uri=True)) as db:
                if (db.execute('PRAGMA integrity_check').fetchone()[0] != 'ok'
                        or db.execute('PRAGMA foreign_key_check').fetchone() is not None):
                    raise StratboxValueError('recovery.owner_checkpoint_integrity')
        if 'notification_state' in manifest['owners']:
            from stratbox.core.notifications.snapshot import open_snapshot
            with open_snapshot(root / 'notifications' / 'dispatch.sqlite',
                               manifest['owners']['notification_state']) as snapshot:
                validate_notification_cut(snapshot, store.journal, store.evidence, effects)
