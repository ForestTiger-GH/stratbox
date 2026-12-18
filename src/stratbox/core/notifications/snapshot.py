"""Bounded read side for a captured notification database. No delivery ports."""
from contextlib import closing, contextmanager
from pathlib import Path
import sqlite3

from stratbox.core.storage.schema import validate_sqlite_schema
from stratbox.shared.errors import StratboxValueError


@contextmanager
def open_snapshot(path, expected=None):
    """Pin one read transaction, including metadata and all cross-owner checks."""
    path = Path(path).resolve()
    validate_sqlite_schema(path, 'notifications')
    with closing(sqlite3.connect(path.as_uri() + '?mode=ro', uri=True)) as db:
        db.execute('PRAGMA query_only=ON')
        db.execute('BEGIN')
        if (db.execute('PRAGMA integrity_check').fetchone()[0] != 'ok'
                or db.execute('PRAGMA foreign_key_check').fetchone() is not None):
            raise StratboxValueError('recovery.notification_checkpoint_integrity')
        yield NotificationSnapshot(db, expected)


class NotificationSnapshot:
    """Readers expose exact stored values, never a reconstructed live provider."""

    def __init__(self, connection, expected):
        self._db = connection
        self.expected = expected

    def _rows(self, query, *, page_size=256):
        with closing(self._db.execute(query)) as cursor:
            while page := cursor.fetchmany(page_size):
                yield from page

    def scope(self):
        row = self._db.execute("SELECT value FROM state_identity WHERE key='identity'").fetchone()
        return row[0] if row else None

    def subscriptions(self):
        return self._rows('SELECT id,policy,cursor,stream,initial_after FROM subscriptions ORDER BY id')

    def subscription(self, key):
        return self._db.execute(
            'SELECT policy,cursor,stream,initial_after FROM subscriptions WHERE id=?', (key,)).fetchone()

    def positions(self):
        return self._rows('SELECT subscription,sequence,identity,selected FROM consumed ORDER BY sequence,subscription')

    def position(self, subscription, sequence):
        return self._db.execute('SELECT identity,selected FROM consumed WHERE subscription=? AND sequence=?',
                                (subscription, sequence)).fetchone()

    def pending_count(self):
        return self._db.execute('SELECT count(*) FROM intents').fetchone()[0]

    def intents(self):
        # A payload can carry a full compact envelope. Retain one row at a time.
        return self._rows('SELECT id,subscription,sequence,payload FROM intents ORDER BY sequence,id',
                          page_size=1)

    def intent(self, key):
        return self._db.execute(
            'SELECT subscription,sequence,payload FROM intents WHERE id=?', (key,)).fetchone()
