"""Expose an admitted file under its verified publisher name."""
from __future__ import annotations
from pathlib import Path
import shutil
from hashlib import sha256


def _native_file(space, ref, tmp):
    """Feed parsers the publisher name even when a user chose a dated public copy."""
    path = space.store.path(ref)
    name = ref.metadata.get('filename')
    if not name or name == path.name:
        return path
    if Path(name).name != name or '\\' in name or name.startswith('.'):
        raise ValueError('Invalid publisher filename.')
    folder = tmp / sha256(ref.key.encode()).hexdigest()
    folder.mkdir()
    return shutil.copyfile(path, folder / name)
