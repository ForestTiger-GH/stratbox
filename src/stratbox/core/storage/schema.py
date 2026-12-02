"""Explicit storage cutover: reject a foreign owner before opening it for writes."""
from __future__ import annotations
from stratbox.shared.errors import StratboxValueError

import json
import os
from pathlib import Path
import sqlite3

STORAGE_EPOCH = 4
_DIRECTORY_SCHEMA = 'stratbox.storage/1'
_DIRECTORY_FEATURES = {'journal': frozenset({'disjoint-mapping/1'})}


def validate_directory_schema(directory, owner, *, ignored=()):
    directory = Path(directory)
    if not directory.exists():
        return False
    path = directory / 'schema.json'
    if path.is_symlink() or directory.is_symlink():
        raise StratboxValueError('storage.schema_path_invalid')
    if path.exists():
        if path.stat().st_size > 4096:
            raise StratboxValueError('storage.schema_incompatible')
        try:
            value = json.loads(path.read_bytes())
        except (ValueError, UnicodeError) as error:
            raise StratboxValueError('storage.schema_incompatible') from error
        expected = {'schema': _DIRECTORY_SCHEMA, 'epoch': STORAGE_EPOCH, 'owner': owner}
        features = value.get('features') if isinstance(value, dict) else None
        if (type(value) is not dict or type(value.get('epoch')) is not int
                or {key: part for key, part in value.items() if key != 'features'} != expected
                or 'features' in value and features is None
                or features is not None and (not isinstance(features, list) or not features
                    or any(not isinstance(item, str) for item in features)
                    or features != sorted(set(features))
                    or not set(features) <= _DIRECTORY_FEATURES.get(owner, frozenset()))):
            raise StratboxValueError('storage.schema_incompatible')
        return True
    if any(item.name not in ignored for item in directory.iterdir()):
        raise StratboxValueError('storage.schema_incompatible')
    return False


def require_directory_feature(directory, owner, feature):
    """Publish a reader guard while the existing owner writer fence is held.

    Older exact-marker readers reject the additional key before opening their
    writable database. Feature publication precedes creation of any such body;
    a crash may leave an unnecessarily strict guard, never an unguarded body.
    """
    directory = Path(directory)
    if feature not in _DIRECTORY_FEATURES.get(owner, frozenset()):
        raise StratboxValueError('storage.schema_incompatible')
    if not validate_directory_schema(directory, owner):
        raise StratboxValueError('storage.schema_incompatible')
    path = directory / 'schema.json'
    value = json.loads(path.read_bytes())
    if feature in value.get('features', ()):
        return
    value['features'] = sorted({*value.get('features', ()), feature})
    import tempfile
    descriptor, name = tempfile.mkstemp(prefix='.schema-', dir=directory)
    temporary = Path(name)
    try:
        with os.fdopen(descriptor, 'wb') as stream:
            stream.write(json.dumps(value, sort_keys=True, separators=(',', ':')).encode())
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary, path)
        if os.name != 'nt':
            descriptor = os.open(directory, os.O_RDONLY | getattr(os, 'O_DIRECTORY', 0))
            try:
                os.fsync(descriptor)
            finally:
                os.close(descriptor)
    finally:
        temporary.unlink(missing_ok=True)


def ensure_directory_schema(directory, owner, *, ignored=()):
    if validate_directory_schema(directory, owner, ignored=ignored):
        return
    directory = Path(directory)
    directory.mkdir(parents=True, exist_ok=True)
    raw = json.dumps({'schema': _DIRECTORY_SCHEMA, 'epoch': STORAGE_EPOCH, 'owner': owner},
                     sort_keys=True, separators=(',', ':')).encode()
    try:
        with (directory / 'schema.json').open('xb') as stream:
            stream.write(raw)
            stream.flush()
            os.fsync(stream.fileno())
        if os.name != 'nt':
            descriptor = os.open(directory, os.O_RDONLY | getattr(os, 'O_DIRECTORY', 0))
            try:
                os.fsync(descriptor)
            finally:
                os.close(descriptor)
    except FileExistsError:
        validate_directory_schema(directory, owner, ignored=ignored)


def validate_sqlite_schema(path, owner):
    """Read-only admission leaves incompatible databases and WALs intact."""
    path = Path(path).resolve()
    if not path.exists() or path.stat().st_size == 0:
        if any(Path(str(path) + suffix).exists() for suffix in ('-wal', '-shm', '-journal')):
            raise StratboxValueError('storage.schema_incompatible')
        return
    try:
        # The marker is committed before WAL mode is enabled. Immutable reads
        # prevent SQLite from creating shared-memory sidecars during admission.
        with sqlite3.connect(path.as_uri() + '?mode=ro&immutable=1', uri=True) as db:
            version = db.execute('PRAGMA user_version').fetchone()[0]
            tables = {row[0] for row in db.execute("SELECT name FROM sqlite_master WHERE type='table'")}
            if version != STORAGE_EPOCH or 'stratbox_schema' not in tables:
                raise StratboxValueError('storage.schema_incompatible')
            rows = [tuple(row) for row in db.execute('SELECT owner,epoch FROM stratbox_schema')]
            if rows != [(owner, STORAGE_EPOCH)]:
                raise StratboxValueError('storage.schema_incompatible')
    except sqlite3.DatabaseError as error:
        raise StratboxValueError('storage.schema_incompatible') from error


def claim_sqlite_schema(db, owner):
    tables = {row[0] for row in db.execute("SELECT name FROM sqlite_master WHERE type='table'")}
    if tables:
        if 'stratbox_schema' not in tables or db.execute('PRAGMA user_version').fetchone()[0] != STORAGE_EPOCH:
            raise StratboxValueError('storage.schema_incompatible')
        if [tuple(row) for row in db.execute('SELECT owner,epoch FROM stratbox_schema')] != [(owner, STORAGE_EPOCH)]:
            raise StratboxValueError('storage.schema_incompatible')
        return
    db.execute('CREATE TABLE stratbox_schema(owner TEXT NOT NULL, epoch INTEGER NOT NULL)')
    db.execute('INSERT INTO stratbox_schema VALUES (?,?)', (owner, STORAGE_EPOCH))
    db.execute(f'PRAGMA user_version={STORAGE_EPOCH}')
