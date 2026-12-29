"""SQLite transaction owner for facts, accepted occurrences, roots and indexes."""
from __future__ import annotations
from stratbox.core.storage.evidence.publications import SCHEMA as PUBLICATION_SCHEMA

from contextlib import contextmanager
from pathlib import Path
import sqlite3

from stratbox.core.storage.schema import validate_sqlite_schema, claim_sqlite_schema
from stratbox.core.storage.evidence.lifecycle import SCHEMA as LIFECYCLE_SCHEMA
from stratbox.core.storage.evidence.products import SCHEMA as PRODUCT_SCHEMA, PRODUCT_TABLES
from stratbox.shared.errors import StratboxValueError, StratboxRuntimeError

SCHEMA = '''
CREATE TABLE IF NOT EXISTS ledger_meta(key TEXT PRIMARY KEY,value TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS facts(sequence INTEGER PRIMARY KEY,kind TEXT NOT NULL,run_id TEXT NOT NULL,
 payload BLOB NOT NULL,size INTEGER NOT NULL);
CREATE INDEX IF NOT EXISTS facts_run_sequence ON facts(run_id,sequence);
CREATE TABLE IF NOT EXISTS consumers(name TEXT PRIMARY KEY,sequence INTEGER NOT NULL);
CREATE TABLE IF NOT EXISTS acceptance_groups(commit_id TEXT PRIMARY KEY,digest TEXT NOT NULL,
 sequence INTEGER NOT NULL UNIQUE,manifest BLOB NOT NULL,fact BLOB NOT NULL,retired INTEGER NOT NULL DEFAULT 0);
CREATE TABLE IF NOT EXISTS accepted_uses(accepted_id TEXT PRIMARY KEY,value_identity TEXT NOT NULL,
 producer TEXT NOT NULL,authority TEXT NOT NULL,sequence INTEGER NOT NULL,record_ref BLOB NOT NULL,
 retired INTEGER NOT NULL DEFAULT 0);
CREATE INDEX IF NOT EXISTS accepted_content ON accepted_uses(value_identity,accepted_id);
CREATE INDEX IF NOT EXISTS accepted_sequence ON accepted_uses(sequence,accepted_id);
CREATE TABLE IF NOT EXISTS authority(accepted_id TEXT NOT NULL REFERENCES accepted_uses(accepted_id),
 kind TEXT NOT NULL,subject TEXT NOT NULL,coordinate TEXT NOT NULL,value_binding TEXT NOT NULL,
 witness INTEGER NOT NULL CHECK(witness>=0),
 PRIMARY KEY(accepted_id,kind,subject,coordinate,value_binding));
CREATE INDEX IF NOT EXISTS authority_subject ON authority(kind,subject,accepted_id);
CREATE UNIQUE INDEX IF NOT EXISTS authority_position ON authority(accepted_id,witness);
CREATE TABLE IF NOT EXISTS edges(dependent TEXT NOT NULL REFERENCES accepted_uses(accepted_id),
 dependency TEXT NOT NULL REFERENCES accepted_uses(accepted_id),relation TEXT NOT NULL,
 PRIMARY KEY(dependent,dependency,relation));
CREATE INDEX IF NOT EXISTS edges_reverse ON edges(dependency,dependent);
CREATE INDEX IF NOT EXISTS edges_forward_page ON edges(dependent);
CREATE INDEX IF NOT EXISTS edges_reverse_page ON edges(dependency);
CREATE TABLE IF NOT EXISTS roots(owner_type TEXT NOT NULL,owner_id TEXT NOT NULL,digest TEXT NOT NULL,
 ref BLOB NOT NULL,PRIMARY KEY(owner_type,owner_id,digest));
CREATE INDEX IF NOT EXISTS roots_digest ON roots(digest);
CREATE TABLE IF NOT EXISTS projection_charges(sequence INTEGER PRIMARY KEY,records INTEGER NOT NULL,
 bytes INTEGER NOT NULL,CHECK(records>=0),CHECK(bytes>=0));
CREATE TABLE IF NOT EXISTS ledger_usage(name TEXT PRIMARY KEY,records INTEGER NOT NULL,bytes INTEGER NOT NULL,
 CHECK(records>=0),CHECK(bytes>=0));
'''


class Ledger:
    def __init__(self, path=None, *, readonly=False, immutable=False, max_bytes=512 * 1024**2):
        if type(max_bytes) is not int or max_bytes < 1:
            raise StratboxValueError('evidence.query_invalid')
        self.path, self.readonly = Path(path) if path is not None else None, readonly
        self.max_bytes = max_bytes
        self.reserved_bytes = lambda: 0
        self.capacity_guard = None
        if self.path is not None:
            validate_sqlite_schema(self.path, 'state_evidence')
        if readonly:
            if self.path is None or not self.path.is_file():
                raise StratboxValueError('evidence.ledger_corrupt')
            self.db = sqlite3.connect(self.path.resolve().as_uri() + '?mode=ro' + ('&immutable=1' if immutable else ''),
                uri=True, check_same_thread=False, isolation_level=None)
        else:
            self.db = sqlite3.connect(str(self.path) if self.path is not None else ':memory:',
                check_same_thread=False, isolation_level=None)
        try:
            self.validate_capacity()
            self.db.execute('PRAGMA foreign_keys=ON')
            self.db.execute('PRAGMA busy_timeout=1000')
            if not readonly:
                self.db.execute('PRAGMA synchronous=FULL')
                # Keep schema allocation under the same physical-page gate as
                # all later canonical mutations, including a new empty owner.
                self.db.execute('BEGIN IMMEDIATE')
                claim_sqlite_schema(self.db, 'state_evidence')
                for statement in (SCHEMA + LIFECYCLE_SCHEMA + PRODUCT_SCHEMA + PUBLICATION_SCHEMA).split(';'):
                    if statement.strip():
                        self.db.execute(statement)
                for table in ('facts', 'accepted_uses', 'acceptance_groups', 'authority', 'edges', 'basis_uses', 'change_observations', *PRODUCT_TABLES):
                    size = 'coalesce(sum(size),0)' if table == 'facts' else '0'
                    self.db.execute("INSERT OR IGNORE INTO ledger_usage SELECT ?,count(*)," + size + ' FROM ' + table, (table,))
                    added_size = 'new.size' if table == 'facts' else '0'
                    removed_size = 'old.size' if table == 'facts' else '0'
                    for event, count, amount in (('INSERT', '+1', '+' + added_size), ('DELETE', '-1', '-' + removed_size)):
                        self.db.execute('CREATE TRIGGER IF NOT EXISTS usage_' + table + '_' + event.lower() +
                            ' AFTER ' + event + ' ON ' + table + ' BEGIN UPDATE ledger_usage SET records=records' + count +
                            ',bytes=bytes' + amount + " WHERE name='" + table + "'; END")
                self.db.execute('CREATE TRIGGER IF NOT EXISTS usage_facts_update AFTER UPDATE OF size ON facts '
                    "BEGIN UPDATE ledger_usage SET bytes=bytes+new.size-old.size WHERE name='facts'; END")
                self.validate_capacity()
                self.db.execute('COMMIT')
                # Commit the epoch marker before enabling WAL, so the existing
                # immutable schema admission can always verify the base file.
                self.db.execute('PRAGMA journal_mode=WAL')
        except BaseException:
            if self.db.in_transaction:
                self.db.execute('ROLLBACK')
            self.db.close()
            raise

    @contextmanager
    def transaction(self):
        if self.readonly:
            raise StratboxValueError('evidence.readonly')
        self.db.execute('BEGIN IMMEDIATE')
        try:
            yield self.db
            self.validate_capacity()
            if self.capacity_guard is not None:
                self.capacity_guard()
            self.db.execute('COMMIT')
        except BaseException:
            if self.db.in_transaction:
                self.db.execute('ROLLBACK')
            raise

    def physical_bytes(self):
        return self.db.execute('PRAGMA page_count').fetchone()[0] * self.db.execute('PRAGMA page_size').fetchone()[0]

    def usage(self, table):
        row = self.db.execute('SELECT records,bytes FROM ledger_usage WHERE name=?', (table,)).fetchone()
        if row is None or any(type(value) is not int or value < 0 for value in row):
            raise StratboxValueError('evidence.ledger_corrupt')
        return row

    def validate_usage(self):
        for table in ('facts', 'accepted_uses', 'acceptance_groups', 'authority', 'edges', 'basis_uses', 'change_observations', *PRODUCT_TABLES):
            size = 'coalesce(sum(size),0)' if table == 'facts' else '0'
            if self.usage(table) != self.db.execute('SELECT count(*),' + size + ' FROM ' + table).fetchone():
                raise StratboxValueError('evidence.ledger_corrupt')

    def validate_capacity(self):
        if self.physical_bytes() + self.reserved_bytes() > self.max_bytes:
            raise StratboxRuntimeError('evidence.capacity_exhausted')

    def validate(self):
        self.validate_capacity()
        self.validate_usage()
        if self.db.execute('PRAGMA integrity_check').fetchone() != ('ok',):
            raise StratboxValueError('evidence.ledger_corrupt')
        if self.db.execute('PRAGMA foreign_key_check').fetchone() is not None:
            raise StratboxValueError('evidence.ledger_corrupt')

    def close(self):
        self.db.close()
