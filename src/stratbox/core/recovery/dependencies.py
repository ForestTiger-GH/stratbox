"""Complete immutable physical dependency closure for a recovery cut."""
from __future__ import annotations
from stratbox.shared.errors import StratboxTypeError, StratboxValueError
from collections.abc import Mapping
from dataclasses import fields, is_dataclass
import json
import os
from pathlib import Path
import sqlite3
import tempfile
from stratbox.core.storage.streams import copy_stream, scan_identity, open_provider
from stratbox.shared.data.materials.carriers import ImmutableMaterialRef
from stratbox.shared.data.datasets.models import SnapshotRef
from stratbox.shared.data.codecs.canonical import canonical_tree
from stratbox.shared.data.codecs.portable import restore_tree
from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.identity import ByteIdentity
from stratbox.core.storage.checkpoints import json_bytes as _json, file_identity as _file_identity
from stratbox.core.recovery.io import _export_remaining, _relative
from stratbox.core.materials.references import compact_reference

def _references(value, *, depth=0):
    if depth > 32:
        raise StratboxValueError('recovery.dependency_nesting_limit')
    if isinstance(value, (ImmutableMaterialRef, SnapshotRef)):
        yield value
    elif isinstance(value, Mapping):
        for part in value.values():
            yield from _references(part, depth=depth + 1)
    elif isinstance(value, (tuple, list)):
        for part in value:
            yield from _references(part, depth=depth + 1)
    elif is_dataclass(value):
        for field in fields(value):
            yield from _references(getattr(value, field.name), depth=depth + 1)


def _dependency_stream(state, effects, supplied, *, store):
    # Canonical accepted authority outlives its derivative projection and
    # individual journal facts. Traverse its bounded reference inventory.
    yield from store.retained_references()
    yield from state.retained_references()
    after = ''
    while page := effects.page(after=after, limit=256):
        for item in page:
            receipt = effects.get(item['effect_id'])
            # A receipt can be durable even when the following journal append
            # or output acceptance fails. Projection-only discovery would lose
            # those confirmed retained bytes from an otherwise valid backup.
            if receipt.status == 'confirmed':
                yield from _references(receipt.value)
                if isinstance(receipt.intent, (ImmutableMaterialRef, SnapshotRef)):
                    yield receipt.intent
            # Unresolved/rejected actions can depend on retained ancestors and
            # prerequisite artifacts. Their proposed destination is not proof
            # of available content and must never enter this dependency set.
            intent = receipt.intent
            ancestor = (intent.get('retained_ancestor') if isinstance(intent, Mapping)
                        else getattr(intent, 'retained_ancestor', None))
            if ancestor is not None:
                yield from _references(ancestor)
            prerequisites = (intent.get('prerequisites', ()) if isinstance(intent, Mapping)
                             else getattr(intent, 'prerequisites', ()))
            yield from _references(prerequisites)
        after = page[-1]['effect_id']
    yield from supplied


def _export_dependencies(root, state, effects, providers, supplied, limits, *, store):
    from stratbox.core.materials.references import provider_scope
    available_files, available_bytes = _export_remaining(root, limits)
    # A disk-backed exact set bounds memory even for a large immutable archive.
    db = sqlite3.connect(root / 'dependency-set.sqlite')
    db.execute('CREATE TABLE seen(identity TEXT PRIMARY KEY)')
    db.execute('CREATE TABLE verified(identity TEXT PRIMARY KEY,sha256 TEXT NOT NULL,size INTEGER NOT NULL)')
    db.execute('CREATE TABLE objects(sha256 TEXT PRIMARY KEY,size INTEGER NOT NULL)')
    count = total = index_bytes = object_count = 0
    try:
        with (root / 'dependencies.jsonl').open('xb') as index:
            for reference in _dependency_stream(state, effects, supplied, store=store):
                if not isinstance(reference, (ImmutableMaterialRef, SnapshotRef)):
                    raise StratboxTypeError('recovery.retained_reference_required')
                if isinstance(reference, ImmutableMaterialRef):
                    reference = compact_reference(reference)
                key = fingerprint(reference)
                if not db.execute('INSERT OR IGNORE INTO seen VALUES(?)', (key,)).rowcount:
                    continue
                if isinstance(reference, ImmutableMaterialRef):
                    provider = providers.get('filestore')
                    if provider is None or reference.provider_scope != provider_scope(provider, reference.location):
                        raise StratboxValueError('recovery.artifact_scope_mismatch')
                    location, expected, kind = reference.location, reference.identity, 'material'
                else:
                    provider = providers.get('datasets')
                    if (provider is None or reference.provider_id != getattr(provider, 'provider_id', None)
                            or reference.provider_scope != getattr(provider, 'scope_id', None)):
                        raise StratboxValueError('recovery.dataset_scope_mismatch')
                    if not hasattr(provider, 'store'):
                        raise StratboxValueError('recovery.dataset_export_unsupported')
                    location, expected, kind = reference.snapshot_id, None, 'dataset'
                physical_key = fingerprint((kind, reference.provider_id, reference.provider_scope, location,
                                            reference.identity))
                verified = db.execute('SELECT sha256,size FROM verified WHERE identity=?', (physical_key,)).fetchone()
                if verified is not None:
                    identity = ByteIdentity(*verified)
                else:
                    if kind == 'dataset':
                        # Qualify semantic identity once per actual snapshot,
                        # independently of reference/witness attachment aliases.
                        provider.query(reference, None)
                        provider = provider.store
                        cached_size = db.execute('SELECT size FROM objects WHERE sha256=?', (Path(location).name,)).fetchone()
                        if cached_size is not None:
                            expected = ByteIdentity(Path(location).name, cached_size[0])
                    known_object = db.execute('SELECT size FROM objects WHERE sha256=?',
                        (expected.sha256,)).fetchone() if expected is not None else None
                    if known_object is not None:
                        with open_provider(provider, location) as incoming:
                            identity = scan_identity(incoming, limit=expected.size)
                        if identity != expected:
                            raise StratboxValueError('recovery.artifact_identity_conflict')
                    else:
                        if object_count + 2 > available_files:
                            raise StratboxValueError('recovery.dependency_limit')
                        partial = root / 'objects' / ('.partial-' + key)
                        partial.parent.mkdir(exist_ok=True)
                        with open_provider(provider, location) as incoming, partial.open('xb') as outgoing:
                            identity = copy_stream(incoming, outgoing, expected=expected,
                                limit=min(limits.max_file_bytes, available_bytes - total - index_bytes))
                            outgoing.flush(); os.fsync(outgoing.fileno())
                        target = root / 'objects' / identity.sha256
                        if target.exists():
                            partial.unlink()
                        else:
                            partial.rename(target)
                            total += identity.size
                            object_count += 1
                        db.execute('INSERT OR IGNORE INTO objects VALUES(?,?)', (identity.sha256, identity.size))
                    db.execute('INSERT INTO verified VALUES(?,?,?)', (physical_key, identity.sha256, identity.size))
                name = 'objects/' + identity.sha256
                count += 1
                if count > limits.max_files or total + index_bytes > available_bytes:
                    raise StratboxValueError('recovery.dependency_limit')
                raw = _json({'kind': kind, 'reference': canonical_tree(reference), 'path': name,
                             'sha256': identity.sha256, 'size': identity.size}) + b'\n'
                index_bytes += len(raw)
                if len(raw) > 1024**2 or index_bytes > limits.max_index_bytes:
                    raise StratboxValueError('recovery.dependency_index_limit')
                if total + index_bytes > available_bytes:
                    raise StratboxValueError('recovery.dependency_limit')
                index.write(raw)
            index.flush(); os.fsync(index.fileno())
    finally:
        db.close()
        (root / 'dependency-set.sqlite').unlink(missing_ok=True)
    return count, total


def _verify_dependencies(root, providers, limits):
    from stratbox.core.materials.references import provider_scope
    with (root / 'dependencies.jsonl').open('rb') as stream:
        count = size = 0
        while raw := stream.readline(1024**2 + 1):
            count += 1; size += len(raw)
            if len(raw) > 1024**2 or count > limits.max_files or size > limits.max_index_bytes:
                raise StratboxValueError('recovery.dependency_index_limit')
            item = json.loads(raw)
            reference = restore_tree(item['reference'])
            packed = _relative(root, item['path'])
            expected = ByteIdentity(item['sha256'], item['size'])
            if _file_identity(packed, limits.max_file_bytes) != expected:
                raise StratboxValueError('recovery.dependency_identity_conflict')
            if isinstance(reference, ImmutableMaterialRef):
                provider = providers.get('filestore')
                if provider is None or reference.provider_scope != provider_scope(provider, reference.location):
                    raise StratboxValueError('recovery.artifact_scope_mismatch')
                # Restore never repairs a historical external action as a side
                # effect. The caller must fulfil a new repair occurrence first.
                with open_provider(provider, reference.location) as incoming:
                    if scan_identity(incoming, limit=reference.identity.size) != reference.identity or expected != reference.identity:
                        raise StratboxValueError('recovery.artifact_unavailable')
            elif isinstance(reference, SnapshotRef):
                provider = providers.get('datasets')
                if provider is None:
                    raise StratboxValueError('recovery.dataset_provider_required')
                provider.query(reference, None)
            else:
                raise StratboxValueError('recovery.reference_invalid')


def _validate_dependency_closure(root, state, effects, limits, *, store):
    """Require every owner-held external reference in the exact inventory."""
    with tempfile.TemporaryDirectory(prefix='stratbox-package-dependencies-') as temporary:
        with sqlite3.connect(Path(temporary) / 'references.sqlite') as db:
            db.execute('CREATE TABLE declared(identity TEXT PRIMARY KEY)')
            db.execute('CREATE TABLE required(identity TEXT PRIMARY KEY)')
            count = size = 0
            with (root / 'dependencies.jsonl').open('rb') as stream:
                while raw := stream.readline(1024**2 + 1):
                    count, size = count + 1, size + len(raw)
                    if len(raw) > 1024**2 or count > limits.max_files or size > limits.max_index_bytes:
                        raise StratboxValueError('recovery.dependency_index_limit')
                    reference = restore_tree(json.loads(raw)['reference'])
                    try:
                        db.execute('INSERT INTO declared VALUES(?)', (fingerprint(reference),))
                    except sqlite3.IntegrityError:
                        raise StratboxValueError('recovery.dependency_inventory_conflict') from None
            count = 0
            for reference in _dependency_stream(state, effects, (), store=store):
                if not isinstance(reference, (ImmutableMaterialRef, SnapshotRef)):
                    raise StratboxValueError('recovery.reference_invalid')
                if isinstance(reference, ImmutableMaterialRef):
                    reference = compact_reference(reference)
                key = fingerprint(reference)
                if not db.execute('INSERT OR IGNORE INTO required VALUES(?)', (key,)).rowcount:
                    continue
                count += 1
                if count > limits.max_files:
                    raise StratboxValueError('recovery.dependency_limit')
                if db.execute('SELECT 1 FROM declared WHERE identity=?', (key,)).fetchone() is None:
                    raise StratboxValueError('recovery.dependency_closure_incomplete')


def _verify_projected_references(state, effects, providers, limits, *, store):
    from stratbox.core.materials.references import provider_scope, same_physical_reference
    with tempfile.TemporaryDirectory(prefix='stratbox-restored-dependencies-') as temporary:
        with sqlite3.connect(Path(temporary) / 'seen.sqlite') as db:
            db.execute('CREATE TABLE seen(identity TEXT PRIMARY KEY)')
            db.execute('CREATE TABLE snapshots(identity TEXT PRIMARY KEY)')
            after = ''
            while page := effects.page(after=after, limit=256, status='confirmed'):
                for item in page:
                    receipt = effects.get(item['effect_id'])
                    if receipt.kind == 'dataset.write' and isinstance(receipt.value, SnapshotRef):
                        db.execute('INSERT OR IGNORE INTO snapshots VALUES(?)', (fingerprint(receipt.value),))
                after = page[-1]['effect_id']
            count = total = 0
            for reference in _dependency_stream(state, effects, (), store=store):
                # Every logical binding needs its own exact occurrence proof.
                # Only the expensive physical-byte verification is deduplicated.
                if isinstance(reference, ImmutableMaterialRef):
                    receipt = effects.get(reference.effect_id) if reference.effect_id else None
                    if (receipt is None or receipt.status != 'confirmed'
                            or not same_physical_reference(reference, receipt.value)):
                        raise StratboxValueError('recovery.retained_effect_authority_missing')
                elif isinstance(reference, SnapshotRef):
                    if db.execute('SELECT 1 FROM snapshots WHERE identity=?', (fingerprint(reference),)).fetchone() is None:
                        raise StratboxValueError('recovery.retained_effect_authority_missing')
                else:
                    raise StratboxValueError('recovery.reference_invalid')
                location = getattr(reference, 'location', getattr(reference, 'snapshot_id', None))
                key = fingerprint((type(reference).__name__, reference.provider_id,
                    reference.provider_scope, location, reference.identity))
                if not db.execute('INSERT OR IGNORE INTO seen VALUES(?)', (key,)).rowcount:
                    continue
                count += 1
                if count > limits.max_files:
                    raise StratboxValueError('recovery.projected_dependency_limit')
                if isinstance(reference, ImmutableMaterialRef):
                    provider = providers.get('filestore')
                    if provider is None or reference.provider_scope != provider_scope(provider, reference.location):
                        raise StratboxValueError('recovery.artifact_scope_mismatch')
                    if reference.identity.size > limits.max_file_bytes:
                        raise StratboxValueError('recovery.projected_dependency_limit')
                    with open_provider(provider, reference.location) as incoming:
                        if scan_identity(incoming, limit=reference.identity.size) != reference.identity:
                            raise StratboxValueError('recovery.artifact_unavailable')
                    total += reference.identity.size
                elif isinstance(reference, SnapshotRef):
                    provider = providers.get('datasets')
                    if (provider is None or reference.provider_id != getattr(provider, 'provider_id', None)
                            or reference.provider_scope != getattr(provider, 'scope_id', None)):
                        raise StratboxValueError('recovery.dataset_scope_mismatch')
                    provider.query(reference, None)
                    with open_provider(provider.store, reference.snapshot_id) as incoming:
                        total += scan_identity(incoming, limit=limits.max_file_bytes).size
                if total > limits.max_bytes:
                    raise StratboxValueError('recovery.projected_dependency_limit')

