"""Verify the complete bytes of a reported local artifact."""
from __future__ import annotations
from stratbox.core.storage.streams import scan_identity
from stratbox.shared.identity import ByteIdentity


def _path_matches(path, item):
    try:
        if path.stat().st_size != item['size']:
            return False
        with path.open('rb') as stream:
            return scan_identity(stream, limit=item['size']) == ByteIdentity(item['sha256'], item['size'])
    except (OSError, ValueError):
        return False
