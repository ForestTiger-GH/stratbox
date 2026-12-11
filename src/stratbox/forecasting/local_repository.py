"""Transactional SQLite drafts and immutable forecast revisions."""
from __future__ import annotations

from contextlib import closing, contextmanager
from pathlib import Path
import sqlite3

from stratbox.forecasting.models import ForecastDocument, ForecastRevision
from stratbox.forecasting.schemas import decode_document, encode_document, make_revision
from stratbox.shared.errors import StratboxRuntimeError, StratboxValueError


class SqliteForecastRepository:
    def __init__(self, path: str | Path):
        self.path = Path(path).absolute()
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self._transaction(write=True) as db:
            version = db.execute('PRAGMA user_version').fetchone()[0]
            if version == 0:
                db.execute('CREATE TABLE forecast_draft (id TEXT PRIMARY KEY, version INTEGER NOT NULL, payload TEXT NOT NULL)')
                db.execute('CREATE TABLE forecast_history (document_id TEXT REFERENCES forecast_draft(id), version INTEGER NOT NULL, '
                           'payload TEXT NOT NULL, PRIMARY KEY (document_id, version))')
                db.execute('CREATE TABLE forecast_revision (id TEXT PRIMARY KEY, document_id TEXT REFERENCES forecast_draft(id), '
                           'version INTEGER NOT NULL, payload TEXT NOT NULL)')
                db.execute('CREATE INDEX forecast_revision_document ON forecast_revision(document_id, version)')
                db.execute('PRAGMA user_version = 1')
            elif version != 1:
                raise StratboxValueError('forecast.schema_invalid')

    @contextmanager
    def _transaction(self, *, write: bool = False):
        try:
            with closing(sqlite3.connect(self.path, isolation_level=None)) as db, db:
                db.execute('PRAGMA foreign_keys = ON')
                db.execute('BEGIN IMMEDIATE' if write else 'BEGIN')
                yield db
        except sqlite3.Error as error:
            raise StratboxRuntimeError('forecast.storage_unavailable') from error

    @staticmethod
    def _document(row) -> ForecastDocument:
        if row is None:
            raise StratboxValueError('forecast.document_missing')
        return decode_document(row[0])

    @staticmethod
    def _revision(row) -> ForecastRevision:
        if row is None:
            raise StratboxValueError('forecast.revision_missing')
        revision = make_revision(decode_document(row[1]))
        if revision.id != row[0]:
            raise StratboxValueError('forecast.schema_invalid')
        return revision

    def create(self, document: ForecastDocument) -> ForecastDocument:
        if document.version != 0:
            raise StratboxValueError('forecast.version_conflict')
        payload = encode_document(document)
        with self._transaction(write=True) as db:
            inserted = db.execute('INSERT INTO forecast_draft VALUES (?, 0, ?) ON CONFLICT(id) DO NOTHING',
                                  (document.id, payload))
            if inserted.rowcount != 1:
                raise StratboxValueError('forecast.document_exists')
            db.execute('INSERT INTO forecast_history VALUES (?, 0, ?)', (document.id, payload))
        return document

    def load(self, document_id: str) -> ForecastDocument:
        with self._transaction() as db:
            return self._document(db.execute('SELECT payload FROM forecast_draft WHERE id = ?', (document_id,)).fetchone())

    def load_version(self, document_id: str, version: int) -> ForecastDocument:
        with self._transaction() as db:
            return self._document(db.execute('SELECT payload FROM forecast_history WHERE document_id = ? AND version = ?',
                                             (document_id, version)).fetchone())

    def save_draft(self, document: ForecastDocument, *, expected_version: int) -> ForecastDocument:
        if type(expected_version) is not int or document.version not in {expected_version, expected_version + 1}:
            raise StratboxValueError('forecast.version_conflict')
        payload = encode_document(document)
        with self._transaction(write=True) as db:
            if document.version == expected_version:
                current = db.execute('SELECT payload FROM forecast_draft WHERE id = ? AND version = ?',
                                     (document.id, expected_version)).fetchone()
                if current != (payload,):
                    raise StratboxValueError('forecast.version_conflict')
                return document
            updated = db.execute('UPDATE forecast_draft SET version = ?, payload = ? WHERE id = ? AND version = ?',
                                 (document.version, payload, document.id, expected_version))
            if updated.rowcount != 1:
                raise StratboxValueError('forecast.version_conflict')
            db.execute('INSERT INTO forecast_history VALUES (?, ?, ?)', (document.id, document.version, payload))
        return document

    def seal_revision(self, document: ForecastDocument, *, expected_version: int) -> ForecastRevision:
        if type(expected_version) is not int or expected_version != document.version:
            raise StratboxValueError('forecast.version_conflict')
        revision = make_revision(document)
        payload = encode_document(document)
        with self._transaction(write=True) as db:
            current = db.execute('SELECT payload FROM forecast_draft WHERE id = ? AND version = ?',
                                 (document.id, expected_version)).fetchone()
            if current != (payload,):
                raise StratboxValueError('forecast.version_conflict')
            db.execute('INSERT INTO forecast_revision VALUES (?, ?, ?, ?) ON CONFLICT(id) DO NOTHING',
                       (revision.id, document.id, document.version, payload))
            return self._revision(db.execute('SELECT id, payload FROM forecast_revision WHERE id = ?',
                                             (revision.id,)).fetchone())

    def load_revision(self, revision_id: str) -> ForecastRevision:
        with self._transaction() as db:
            return self._revision(db.execute('SELECT id, payload FROM forecast_revision WHERE id = ?',
                                             (revision_id,)).fetchone())

    def list_revisions(self, document_id: str) -> tuple[ForecastRevision, ...]:
        with self._transaction() as db:
            return tuple(self._revision(row) for row in db.execute(
                'SELECT id, payload FROM forecast_revision WHERE document_id = ? ORDER BY version, id', (document_id,)))
