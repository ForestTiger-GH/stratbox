"""Bounded checkpoint metadata and durable file-copy primitives."""
from __future__ import annotations
from stratbox.shared.errors import StratboxValueError
from collections.abc import Mapping
from dataclasses import fields, is_dataclass
import json
import os
from pathlib import Path
import tempfile
from stratbox.core.storage.streams import copy_stream, scan_identity

def json_bytes(value):
    return json.dumps(value, ensure_ascii=True, sort_keys=True, separators=(',', ':')).encode()


def atomic_json(path, value):
    """Publish compact checkpoint metadata and sync the directory entry."""
    path = Path(path)
    descriptor, temporary = tempfile.mkstemp(dir=path.parent, prefix='checkpoint-')
    try:
        with os.fdopen(descriptor, 'wb') as stream:
            stream.write(json_bytes(value))
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary, path)
        fsync_directory(path.parent)
    finally:
        Path(temporary).unlink(missing_ok=True)


def metadata(value):
    if is_dataclass(value):
        return {field.name: metadata(getattr(value, field.name)) for field in fields(value)}
    if isinstance(value, Mapping):
        return {key: metadata(part) for key, part in value.items()}
    if isinstance(value, (tuple, list)):
        return [metadata(part) for part in value]
    if value is None or type(value) in (str, int, float, bool):
        return value
    raise StratboxValueError('recovery.metadata_type_invalid')


def read_json(path, limit):
    with Path(path).open('rb') as stream:
        raw = stream.read(limit + 1)
    if len(raw) > limit:
        raise StratboxValueError('recovery.manifest_limit')
    return json.loads(raw)


def file_identity(path, limit):
    with Path(path).open('rb') as stream:
        return scan_identity(stream, limit=limit)


def copy_file(source, target, limit, expected=None):
    target.parent.mkdir(parents=True, exist_ok=True)
    with Path(source).open('rb') as incoming, target.open('xb') as outgoing:
        identity = copy_stream(incoming, outgoing, limit=limit, expected=expected)
        outgoing.flush(); os.fsync(outgoing.fileno())
    return identity


def restore_file(source, target, limits, expected=None):
    """Publish each copied file atomically so an interrupted restore can resume."""
    target.parent.mkdir(parents=True, exist_ok=True)
    partial = target.with_name(target.name + '.restore-partial')
    partial.unlink(missing_ok=True)
    try:
        identity = copy_file(source, partial, limits.max_file_bytes, expected)
        os.replace(partial, target)
        fsync_directory(target.parent)
        return identity
    finally:
        partial.unlink(missing_ok=True)


def fsync_directory(directory):
    if os.name == "nt":
        return
    descriptor = os.open(directory, os.O_RDONLY | getattr(os, "O_DIRECTORY", 0))
    try:
        os.fsync(descriptor)
    finally:
        os.close(descriptor)

