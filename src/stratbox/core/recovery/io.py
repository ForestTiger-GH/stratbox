"""Recovery package paths, bounded inventories and manifest writes."""
from __future__ import annotations
from stratbox.shared.errors import StratboxValueError
import json
import os
from pathlib import Path
from stratbox.shared.identity import ByteIdentity
from stratbox.core.storage.checkpoints import json_bytes as _json, file_identity as _file_identity

def _relative(root, name):
    if not isinstance(name, str) or not name or '\\' in name:
        raise StratboxValueError('recovery.path_invalid')
    path = Path(name)
    if (path.is_absolute() or path.as_posix() != name
            or any(part in {'', '.', '..'} for part in path.parts)):
        raise StratboxValueError('recovery.path_invalid')
    result = root / path
    if not result.resolve().is_relative_to(root.resolve()) or any(part.is_symlink() for part in (result, *result.parents) if part != root.parent):
        raise StratboxValueError('recovery.path_invalid')
    return result


def _write_json(path, value, limit):
    raw = _json(value)
    if len(raw) > limit:
        raise StratboxValueError('recovery.manifest_limit')
    with path.open('xb') as stream:
        stream.write(raw); stream.flush(); os.fsync(stream.fileno())


def _index_files(root, limits):
    count = size = index_size = 0
    with (root / 'files.jsonl').open('xb') as index:
        for directory, directories, files in os.walk(root):
            directories.sort()
            if any((Path(directory) / name).is_symlink() for name in directories):
                raise StratboxValueError('recovery.regular_file_required')
            for name in sorted(files):
                path = Path(directory) / name
                relative = path.relative_to(root).as_posix()
                if relative in {'manifest.json', 'files.jsonl'}:
                    continue
                if path.is_symlink() or not path.is_file():
                    raise StratboxValueError('recovery.regular_file_required')
                identity = _file_identity(path, limits.max_file_bytes)
                count += 1; size += identity.size
                raw = _json({'path': relative, 'sha256': identity.sha256, 'size': identity.size}) + b'\n'
                index_size += len(raw)
                if count > limits.max_files or size > limits.max_bytes or index_size > limits.max_index_bytes:
                    raise StratboxValueError('recovery.package_limit')
                index.write(raw)
        index.flush(); os.fsync(index.fileno())
    return count, size, _file_identity(root / 'files.jsonl', limits.max_index_bytes)


def _export_remaining(root, limits):
    """Apply aggregate data-file limits before starting another owner copy."""
    count = size = 0
    for directory, _directories, files in os.walk(root):
        for name in files:
            path = Path(directory) / name
            if path.is_symlink() or not path.is_file():
                raise StratboxValueError('recovery.regular_file_required')
            file_size = path.stat().st_size
            count += 1; size += file_size
            if (file_size > limits.max_file_bytes or count >= limits.max_files
                    or size >= limits.max_bytes):
                raise StratboxValueError('recovery.package_limit')
    return limits.max_files - count, limits.max_bytes - size


def _file_entries(root, limits):
    total = 0
    with (root / 'files.jsonl').open('rb') as stream:
        while raw := stream.readline(1024**2 + 1):
            total += len(raw)
            if len(raw) > 1024**2 or total > limits.max_index_bytes:
                raise StratboxValueError('recovery.index_limit')
            item = json.loads(raw)
            if (not isinstance(item, dict) or set(item) != {'path', 'sha256', 'size'}
                    or not isinstance(item['sha256'], str) or type(item['size']) is not int
                    or not 0 <= item['size'] <= limits.max_file_bytes):
                raise StratboxValueError('recovery.file_entry_invalid')
            try:
                ByteIdentity(item['sha256'], item['size'])
            except (TypeError, ValueError):
                raise StratboxValueError('recovery.file_entry_invalid') from None
            _relative(root, item['path'])
            yield item

