"""Non-repairing inventory opened against one clean, idle local catalog."""
from __future__ import annotations

from contextlib import ExitStack
import json
import sqlite3
from threading import RLock

from stratbox.core.storage.ownership_lock import lock_stream, unlock_stream
from stratbox.shared.data.space.layout import LAYOUT_VERSION
from .files import LocalTree
from .store import SpaceStore, open_idle_catalog


class CatalogReader:
    """Expose the store's inspection methods only. Never initialize or recover a writer."""

    def __init__(self, root):
        tree = LocalTree(root)
        self.root, self._files = tree.root, tree._files
        self._mutex, self._stack, self._closed = RLock(), ExitStack(), False
        try:
            # Open an existing anchor without creating it or updating timestamps.
            anchor = self._stack.enter_context(tree.checked('.stratbox/space.lock').open('rb'))
            lock_stream(anchor)
            self._stack.callback(unlock_stream, anchor)
            path = tree.checked('.stratbox/catalog.sqlite3')
            if not path.is_file() or any(tree.checked('.stratbox/catalog.sqlite3' + suffix).exists()
                                         for suffix in ('-wal', '-journal', '-shm')):
                raise ValueError('space.recovery_required')
            self._db = open_idle_catalog(path)
            self._stack.callback(self._db.close)
            self._db.row_factory = sqlite3.Row
            self._db.execute('PRAGMA query_only=ON')
            self._db.execute('BEGIN')
            marker = json.loads(tree._read_document('.stratbox/space.json', 4096))
            owner = self._db.execute('SELECT space_id, version FROM owner').fetchone()
            if (not owner or owner['version'] != LAYOUT_VERSION or marker.get('version') != LAYOUT_VERSION
                    or owner['space_id'] != marker.get('space_id')):
                raise ValueError('Space catalog identity mismatch')
            self.space_id = owner['space_id']
            pending = ("SELECT 1 FROM editions WHERE state!='projected'",
                       "SELECT 1 FROM publication_views WHERE pending IS NOT NULL",
                       "SELECT 1 FROM retiring_views", "SELECT 1 FROM migrated_paths")
            if any(self._db.execute(query).fetchone() for query in pending):
                raise ValueError('space.recovery_required')
        except BaseException:
            self.close()
            raise

    def path(self, ref):
        """Return a verified public path only when its projection already exists."""
        with self._mutex:
            current = self._require(ref)
            if not self.is_current(current):
                raise ValueError('Historical selection requires read() or offer().')
            return self._verify_member(current)

    close = SpaceStore.close
    ensure_open = SpaceStore.ensure_open
    checked = LocalTree.checked
    _read_document = LocalTree._read_document
    _object = LocalTree._object
    _verify_member = LocalTree._verify_member
    _ref = SpaceStore._ref
    _previous_alias = SpaceStore._previous_alias
    _same_member = SpaceStore._same_member
    _require = SpaceStore._require
    _snapshot_path = staticmethod(SpaceStore._snapshot_path)
    is_current = SpaceStore.is_current
    list = SpaceStore.list
    member = SpaceStore.member
    inspect_member = SpaceStore.inspect_member
    edition_members = SpaceStore.edition_members
    check_members = SpaceStore.check_members
    check_receipts = SpaceStore.check_receipts
    snapshot_info = SpaceStore.snapshot_info
    inspect_snapshot = SpaceStore.inspect_snapshot
    probe = SpaceStore.probe
    open_stream = SpaceStore.open_stream
    read = SpaceStore.read
