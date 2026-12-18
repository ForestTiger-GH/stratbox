"""Bound and validate an import tree before admitting any member."""
from __future__ import annotations
import os
from pathlib import Path
import stat
from stratbox.shared.data.space.layout import relative_path
from stratbox.sdk.space.intake.recognition import Incoming, _stamp


def _tree(folder):
    """Bound even the entries skipped as temporary or unrelated files."""
    pending = [folder]
    visited = 0
    size = 0
    while pending:
        path = pending.pop()
        if path.resolve(strict=True) != path:
            raise ValueError('import.unsafe_directory')
        with os.scandir(path) as entries:
            for entry in entries:
                visited += 1
                if visited > 10000:
                    raise ValueError('import.inventory_limit')
                info = entry.stat(follow_symlinks=False)
                member = Path(entry.path)
                name = relative_path(member.relative_to(folder).as_posix())
                if stat.S_ISDIR(info.st_mode):
                    pending.append(member)
                elif stat.S_ISREG(info.st_mode):
                    size += info.st_size
                    if size > 16 * 1024**3:
                        raise ValueError('import.size_limit')
                    yield name, Incoming(member, None, info.st_size, _stamp(info))
                else:
                    raise ValueError('import.unsafe_member')
