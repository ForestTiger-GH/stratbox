"""Explicit storage cutover: reject a foreign owner before opening it for writes."""
from __future__ import annotations
from stratbox.shared.errors import StratboxValueError

import json
import os
from pathlib import Path
import sqlite3

STORAGE_EPOCH = 1
_DIRECTORY_SCHEMA = 'stratbox.storage/1'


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
        if (type(value) is not dict or type(value.get('epoch')) is not int
                or value != {'schema': _DIRECTORY_SCHEMA, 'epoch': STORAGE_EPOCH, 'owner': owner}):
            raise StratboxValueError('storage.schema_incompatible')
        return True
    if any(item.name not in ignored for item in directory.iterdir()):
        raise StratboxValueError('storage.schema_incompatible')
    return False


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
