"""Owned temporary payloads. Parent markers and incidents never contain a payload."""
from __future__ import annotations

from contextlib import ExitStack
from dataclasses import dataclass
import json
import os
from pathlib import Path
import re
from shutil import rmtree
from tempfile import gettempdir
from time import time
from uuid import uuid4

from stratbox.core.storage.ownership_lock import held_anchor
from stratbox.core.formats.archives.members import ArchiveError


def journal_path(root, journal, *, scratch=None):
    """Exclude disposable areas even during restart without a live lease."""
    path = Path(journal).expanduser().resolve()
    root = Path(root).resolve()
    if (path.is_relative_to(root) or root.is_relative_to(path)
            or any(re.fullmatch('stratbox-transfers-[a-f0-9]{32}', part.casefold()) for part in path.parts)
            or scratch is not None and scratch.path.is_relative_to(path)):
        raise ValueError('An independent operational journal is required.')
    return path


def _pool(root, space_id, scratch):
    if not re.fullmatch('[a-f0-9]{32}', space_id):
        raise ValueError('Invalid data space identity.')
    base = Path(gettempdir() if scratch is None else scratch).expanduser().resolve(strict=True)
    if not base.is_dir():
        raise ValueError('An existing scratch directory is required.')
    path = base / ('stratbox-transfers-' + space_id)
    if (path.resolve().is_relative_to(Path(root).resolve()) or path.is_symlink()
            or Path(root).resolve().is_relative_to(path)
            or any((parent / 'effects.sqlite').is_file() for parent in (base, *base.parents))):
        raise ValueError('Transfer scratch must be outside the data space.')
    path.mkdir(mode=0o700, exist_ok=True)
    info = path.stat()
    if (path.resolve() != path or not path.is_dir()
            or os.name != 'nt' and (info.st_uid != os.getuid() or info.st_mode & 0o077)):
        raise ValueError('An owner-private scratch root is required.')
    return path


def _incident(path, error):
    with (path.parent / ('cleanup-' + uuid4().hex + '.json')).open('x', encoding='utf8') as stream:
        json.dump({'lease': path.name, 'error': type(error).__name__, 'at': time()}, stream)


def _remove(path, lock):
    try:
        try:
            if (path / 'payload').exists():
                rmtree(path / 'payload')
            (path / 'owner.json').unlink(missing_ok=True)
        finally:
            lock.close()
        (path / 'anchor').unlink(missing_ok=True)
        path.rmdir()
    except OSError as exc:
        _incident(path, exc)
        raise


def _expired(path, space_id, now):
    marker = path / 'owner.json'
    if (path.is_symlink() or marker.is_symlink() or not marker.is_file()
            or marker.stat().st_size > 512 or (path / 'anchor').is_symlink()):
        return False
    data = json.loads(marker.read_bytes())
    return (data['space_id'] == space_id and data['lease'] == path.name and data['expires'] <= now)


def sweep(root, space_id, *, scratch=None):
    """Clean crashed owners only after expiry and acquisition of their OS lock."""
    pool = _pool(root, space_id, scratch)
    reclaimed = 0
    for path in pool.iterdir():
        if not re.fullmatch('[a-f0-9]{32}', path.name):
            continue
        with ExitStack() as lock:
            try:
                if not _expired(path, space_id, time()):
                    continue
                lock.enter_context(held_anchor(path / 'anchor'))
                if not _expired(path, space_id, time()):
                    continue
            except (OSError, ValueError, KeyError, TypeError):
                continue
            _remove(path, lock.pop_all())
            reclaimed += 1
    return reclaimed


@dataclass
class Scratch:
    path: Path
    lock: ExitStack | None

    @classmethod
    def allocate(cls, root, space_id, scratch, lifetime):
        sweep(root, space_id, scratch=scratch)
        path = _pool(root, space_id, scratch) / uuid4().hex
        path.mkdir(mode=0o700)
        with ExitStack() as stack:
            try:
                stack.enter_context(held_anchor(path / 'anchor'))
                with (path / 'owner.json').open('x', encoding='utf8') as stream:
                    json.dump({'space_id': space_id, 'lease': path.name, 'expires': time() + lifetime}, stream)
                payload = path / 'payload'
                payload.mkdir(mode=0o700)
                return cls(payload, stack.pop_all())
            except BaseException:
                _remove(path, stack.pop_all())
                raise

    def verify(self, payloads, limit):
        """Account for actual staged file lengths, including ZIP framing."""
        expected = dict(payloads)
        total = 0
        for path in self.path.rglob('*'):
            if path.is_symlink():
                raise ArchiveError('archive.source_changed')
            if path.is_dir():
                continue
            identity = expected.pop(path.relative_to(self.path).as_posix(), None)
            info = path.stat()
            total += info.st_size
            if total > limit:
                raise ArchiveError('archive.output_limit')
            if (identity is None or not path.is_file() or info.st_nlink != 1
                    or info.st_size != identity.size):
                raise ArchiveError('archive.source_changed')
        if expected:
            raise ArchiveError('archive.source_changed')
        return total

    def close(self):
        lock, self.lock = self.lock, None
        if lock is not None:
            _remove(self.path.parent, lock)
