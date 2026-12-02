"""Normalized source projection with atomic rows, exact replay and finite quotas."""
from __future__ import annotations

from dataclasses import replace
from pathlib import Path
import sqlite3
from threading import RLock

from stratbox.core.storage.schema import claim_sqlite_schema, validate_sqlite_schema
from stratbox.core.storage.source_state.errors import SourceStateCapacityExceeded
from stratbox.core.storage.source_state.ports import (ProjectionBatch, decode, encode, link_fold,
    next_checkpoint, observation_fold, observation_id, merge_observation, validate_page)
from stratbox.core.storage.source_state.sqlite_query import SQLiteQuery
from stratbox.core.storage.source_state.sqlite_retention import SQLiteRetention
from stratbox.core.storage.source_state.sqlite_validation import SQLiteValidation
from stratbox.core.storage.source_state.capacity import ProjectionCapacity
from stratbox.shared.errors import StratboxValueError
from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.data.processing import SourceStateKey


_TABLES = ('result_index', 'source_links', 'source_coordinates', 'observations',
           'representation_index', 'current_pointers', 'projection_meta')

_SCHEMA = '''
CREATE TABLE IF NOT EXISTS usage(tier INTEGER PRIMARY KEY, count INTEGER NOT NULL, bytes INTEGER NOT NULL);
INSERT OR IGNORE INTO usage VALUES(0,0,0);
INSERT OR IGNORE INTO usage VALUES(1,0,0);
CREATE TABLE IF NOT EXISTS projection_meta(
 stream TEXT PRIMARY KEY, id TEXT NOT NULL, payload TEXT NOT NULL, size INTEGER NOT NULL, tier INTEGER NOT NULL DEFAULT 0);
CREATE TABLE IF NOT EXISTS result_index(
 stream TEXT NOT NULL, id TEXT NOT NULL, sequence INTEGER NOT NULL, stage TEXT, basis_identity TEXT NOT NULL,
 producer TEXT NOT NULL, fold_identity TEXT NOT NULL, accepted_at TEXT NOT NULL, persistent INTEGER NOT NULL,
 value_identity TEXT NOT NULL, payload TEXT NOT NULL, size INTEGER NOT NULL, tier INTEGER NOT NULL DEFAULT 0,
 PRIMARY KEY(stream,id));
CREATE INDEX IF NOT EXISTS result_page ON result_index(stream,sequence,id);
CREATE INDEX IF NOT EXISTS result_basis ON result_index(stream,stage,basis_identity,sequence,id);
CREATE TABLE IF NOT EXISTS source_coordinates(
 stream TEXT NOT NULL, id TEXT NOT NULL, source_id TEXT, issue_id TEXT NOT NULL, asset_id TEXT,
 payload TEXT NOT NULL, size INTEGER NOT NULL, tier INTEGER NOT NULL DEFAULT 0, PRIMARY KEY(stream,id));
CREATE INDEX IF NOT EXISTS coordinate_source ON source_coordinates(stream,source_id,issue_id,asset_id,id);
CREATE TABLE IF NOT EXISTS source_links(
 stream TEXT NOT NULL, id TEXT NOT NULL, accepted_id TEXT NOT NULL, coordinate_id TEXT NOT NULL,
 sequence INTEGER NOT NULL, fold_key TEXT NOT NULL, source_use_id TEXT NOT NULL,
 payload TEXT NOT NULL, size INTEGER NOT NULL, tier INTEGER NOT NULL DEFAULT 0, PRIMARY KEY(stream,id),
 FOREIGN KEY(stream,accepted_id) REFERENCES result_index(stream,id),
 FOREIGN KEY(stream,coordinate_id) REFERENCES source_coordinates(stream,id));
CREATE INDEX IF NOT EXISTS link_source ON source_links(stream,coordinate_id,sequence,id);
CREATE INDEX IF NOT EXISTS link_result ON source_links(stream,accepted_id,sequence,id);
CREATE INDEX IF NOT EXISTS link_page ON source_links(stream,sequence,id);
CREATE INDEX IF NOT EXISTS link_fold_lookup ON source_links(stream,fold_key,sequence,id);
CREATE TABLE IF NOT EXISTS observations(
 stream TEXT NOT NULL, id TEXT NOT NULL, sequence INTEGER NOT NULL, source_id TEXT NOT NULL,
 issue_id TEXT NOT NULL, asset_id TEXT, fold_key TEXT NOT NULL, observed_at TEXT NOT NULL, evidence_ref_key TEXT,
 payload TEXT NOT NULL, size INTEGER NOT NULL, tier INTEGER NOT NULL DEFAULT 0, PRIMARY KEY(stream,id));
CREATE INDEX IF NOT EXISTS observation_source ON observations(stream,source_id,issue_id,asset_id,sequence,id);
CREATE INDEX IF NOT EXISTS observation_proof ON observations(stream,evidence_ref_key);
CREATE INDEX IF NOT EXISTS observation_fold_lookup ON observations(stream,fold_key,observed_at,sequence,id);
CREATE TABLE IF NOT EXISTS representation_index(
 stream TEXT NOT NULL, id TEXT NOT NULL, producer_id TEXT NOT NULL, target_id TEXT NOT NULL,
 sequence INTEGER NOT NULL, value_identity TEXT, payload TEXT NOT NULL, size INTEGER NOT NULL,
 tier INTEGER NOT NULL DEFAULT 0, PRIMARY KEY(stream,id),
 FOREIGN KEY(stream,producer_id) REFERENCES result_index(stream,id),
 FOREIGN KEY(stream,target_id) REFERENCES result_index(stream,id));
CREATE INDEX IF NOT EXISTS representation_target ON representation_index(stream,target_id,sequence,id);
CREATE TABLE IF NOT EXISTS current_pointers(
 stream TEXT NOT NULL, id TEXT NOT NULL, kind TEXT NOT NULL, target_id TEXT NOT NULL, accepted_id TEXT,
 observed_at TEXT NOT NULL, sequence INTEGER NOT NULL, payload TEXT NOT NULL, size INTEGER NOT NULL,
 tier INTEGER NOT NULL DEFAULT 0, PRIMARY KEY(stream,id));
CREATE INDEX IF NOT EXISTS current_target ON current_pointers(stream,kind,target_id);
CREATE INDEX IF NOT EXISTS current_accepted ON current_pointers(stream,accepted_id);
CREATE TABLE IF NOT EXISTS history_retention(stream TEXT PRIMARY KEY, retired_through INTEGER NOT NULL);
'''


class SQLiteSourceState(SQLiteQuery, SQLiteRetention, SQLiteValidation, ProjectionCapacity):
    provider_id = 'source_state.sqlite'

    def __init__(self, path, *, max_records=1000000, max_bytes=512 * 1024 * 1024,
                 max_record_bytes=4096, max_archive_records=10000000,
                 max_archive_bytes=4 * 1024 * 1024 * 1024, _memory=False, _readonly=False):
        if any(type(value) is not int or value < 1 for value in (max_records, max_bytes, max_record_bytes,
                max_archive_records, max_archive_bytes)):
            raise StratboxValueError('source_state.limits_invalid')
        self.path = None if _memory else Path(path).resolve()
        self.max_records, self.max_bytes, self.max_record_bytes = max_records, max_bytes, max_record_bytes
        self.max_archive_records, self.max_archive_bytes = max_archive_records, max_archive_bytes
        self._lock, self._readonly = RLock(), _readonly
        self._page_usage = None
        if self.path is not None:
            validate_sqlite_schema(self.path, 'source_state')
            if not _readonly:
                self.path.parent.mkdir(parents=True, exist_ok=True)
        location = ':memory:' if _memory else self.path.as_uri() + '?mode=ro&immutable=1' if _readonly else str(self.path)
        self._db = sqlite3.connect(location, uri=_readonly, check_same_thread=False, isolation_level=None)
        self._db.execute('PRAGMA foreign_keys=ON')
        if not _readonly:
            claim_sqlite_schema(self._db, 'source_state')
            self._db.execute('PRAGMA journal_mode=MEMORY' if _memory else 'PRAGMA journal_mode=WAL')
            self._db.execute('PRAGMA synchronous=FULL')
            self._db.executescript(_SCHEMA)
        required = set(_TABLES) | {'usage', 'history_retention'}
        actual = {row[0] for row in self._db.execute("SELECT name FROM sqlite_master WHERE type='table'")}
        if not required <= actual or 'records' in actual:
            self._db.close()
            raise StratboxValueError('storage.schema_incompatible')

    @classmethod
    def checkpoint_view(cls, path, **limits):
        return cls(path, _readonly=True, **limits)

    def checkpoint(self, stream_id):
        with self._lock:
            row = self._db.execute('SELECT payload FROM projection_meta WHERE stream=?', (stream_id,)).fetchone()
            return decode(row[0]) if row else None

    def _reserve(self, old_size, new_size, *, added=False, tier=0):
        if new_size > self.max_record_bytes:
            raise SourceStateCapacityExceeded('record_bytes', current=0, required=new_size, limit=self.max_record_bytes)
        count, size = (self._page_usage[tier] if self._page_usage is not None else
            self._db.execute('SELECT count,bytes FROM usage WHERE tier=?', (tier,)).fetchone())
        max_count, max_size = (self.max_records, self.max_bytes) if tier == 0 else (self.max_archive_records, self.max_archive_bytes)
        prefix = '' if tier == 0 else 'archive_'
        if count + int(added) > max_count:
            raise SourceStateCapacityExceeded(prefix + 'records', current=count, required=int(added), limit=max_count)
        if size + new_size - old_size > max_size:
            raise SourceStateCapacityExceeded(prefix + 'bytes', current=size, required=new_size - old_size, limit=max_size)
        updated = (count + int(added), size + new_size - old_size)
        if self._page_usage is not None:
            self._page_usage[tier] = updated
        else:
            self._db.execute('UPDATE usage SET count=?,bytes=? WHERE tier=?', (*updated, tier))

    def _insert(self, table, stream, identity, payload, fields):
        """Immutable identity conflicts refuse the entire projection transaction."""
        encoded = encode(payload)
        row = self._db.execute(f'SELECT payload FROM {table} WHERE stream=? AND id=?', (stream, identity)).fetchone()
        if row:
            if row[0] != encoded:
                raise StratboxValueError('source_state.immutable_conflict')
            return False
        size = len(encoded.encode('utf-8')) + len(stream.encode('utf-8')) + len(identity.encode('utf-8'))
        self._reserve(0, size, added=True)
        values = {'stream': stream, 'id': identity, **fields, 'payload': encoded, 'size': size, 'tier': 0}
        self._db.execute(f'INSERT INTO {table}({",".join(values)}) VALUES({",".join("?" for _ in values)})', tuple(values.values()))
        return True

    def _pointer(self, stream, identity, kind, target, accepted, moment, sequence):
        fields = (kind, target, accepted, moment, sequence)
        payload = encode(fields)
        row = self._db.execute('SELECT observed_at,sequence,payload,size FROM current_pointers WHERE stream=? AND id=?',
            (stream, identity)).fetchone()
        if row and (row[0], row[1]) >= (moment, sequence):
            if (row[0], row[1]) == (moment, sequence) and row[2] != payload:
                raise StratboxValueError('source_state.current_order_conflict')
            return
        size = len(payload.encode()) + len(stream.encode()) + len(identity.encode())
        self._reserve(row[3] if row else 0, size, added=row is None)
        self._db.execute('INSERT OR REPLACE INTO current_pointers VALUES(?,?,?,?,?,?,?,?,?,0)',
            (stream, identity, kind, target, accepted, moment, sequence, payload, size))

    def _set_checkpoint(self, checkpoint):
        payload = encode(checkpoint)
        row = self._db.execute('SELECT size FROM projection_meta WHERE stream=?', (checkpoint.stream_id,)).fetchone()
        size = len(payload.encode()) + 2 * len(checkpoint.stream_id.encode())
        self._reserve(row[0] if row else 0, size, added=row is None)
        self._db.execute('INSERT OR REPLACE INTO projection_meta VALUES(?,?,?,?,0)',
            (checkpoint.stream_id, checkpoint.stream_id, payload, size))

    def apply_page(self, page, batch=ProjectionBatch()):
        if self._readonly or not isinstance(batch, ProjectionBatch):
            raise StratboxValueError('source_state.projection_batch_invalid')
        with self._lock:
            self._db.execute('BEGIN IMMEDIATE')
            try:
                # The writer lock and SQLite transaction protect this exact
                # budget snapshot. Every row still checks quota before insert;
                # only redundant usage-table traffic is amortized per page.
                self._page_usage = {tier: (count, size) for tier, count, size in
                    self._db.execute('SELECT tier,count,bytes FROM usage')}
                previous = self.checkpoint(page.stream_id)
                applied = validate_page(page, previous)
                stream = page.stream_id
                for value in (*batch.results, *batch.links, *batch.observations):
                    if not page.after < value.sequence <= page.scanned_through:
                        raise StratboxValueError('source_state.record_outside_page')
                # Replayed pages are checked for immutable conflicts while a
                # retired prefix remains retired. No older page recreates rows.
                for value in batch.results:
                    if value.sequence <= applied:
                        row = self._db.execute('SELECT payload FROM result_index WHERE stream=? AND id=?',
                            (stream, value.accepted_value_id)).fetchone()
                        if row and row[0] != encode(value):
                            raise StratboxValueError('source_state.immutable_conflict')
                        continue
                    self._insert('result_index', stream, value.accepted_value_id, value,
                        {'sequence': value.sequence, 'stage': value.stage, 'basis_identity': value.basis_identity,
                         'producer': value.action_id, 'fold_identity': value.fold_identity,
                         'accepted_at': value.accepted_at.isoformat(), 'persistent': int(value.persistent),
                         'value_identity': value.value_identity})
                used_coordinates = {value.coordinate_id for value in batch.links if value.sequence > applied}
                for identity, value in batch.coordinates:
                    if identity in used_coordinates:
                        if fingerprint(value) != identity:
                            raise StratboxValueError('source_state.immutable_conflict')
                        self._insert('source_coordinates', stream, identity, value,
                            {'source_id': value.source_id, 'issue_id': value.issue_id or '', 'asset_id': value.asset_id})
                descriptors = {}
                for value in batch.links:
                    if value.sequence <= applied:
                        row = self._db.execute('SELECT payload FROM source_links WHERE stream=? AND id=?', (stream, value.link_id)).fetchone()
                        if row and row[0] != encode(value):
                            raise StratboxValueError('source_state.immutable_conflict')
                        continue
                    if value.accepted_value_id not in descriptors:
                        descriptors[value.accepted_value_id] = self._db.execute(
                            'SELECT fold_identity,accepted_at,sequence FROM result_index WHERE stream=? AND id=?',
                            (stream, value.accepted_value_id)).fetchone()
                    descriptor = descriptors[value.accepted_value_id]
                    if descriptor is None or descriptor[2] != value.sequence:
                        raise StratboxValueError('source_state.link_result_missing')
                    coordinate_row = self._db.execute('SELECT source_id,issue_id,asset_id FROM source_coordinates WHERE stream=? AND id=?',
                        (stream, value.coordinate_id)).fetchone()
                    if (coordinate_row is None or value.key != (SourceStateKey(*coordinate_row) if coordinate_row[0] else None)
                            or value.link_id != fingerprint((value.accepted_value_id, value.ordinal, value.source_use_id))):
                        raise StratboxValueError('source_state.link_invalid')
                    fold = link_fold(descriptor[0], value)
                    self._insert('source_links', stream, value.link_id, value,
                        {'accepted_id': value.accepted_value_id, 'coordinate_id': value.coordinate_id,
                         'sequence': value.sequence, 'fold_key': fold, 'source_use_id': value.source_use_id})
                    self._pointer(stream, fold, 'link', value.link_id, value.accepted_value_id, descriptor[1], value.sequence)
                for value in batch.observations:
                    identity = observation_id(value)
                    if value.sequence <= applied:
                        row = self._db.execute('SELECT payload FROM observations WHERE stream=? AND id=?', (stream, identity)).fetchone()
                        if row:
                            merge_observation(decode(row[0]), value)
                        continue
                    existing = self._db.execute('SELECT payload FROM observations WHERE stream=? AND id=?',
                        (stream, identity)).fetchone()
                    if existing is not None:
                        original = decode(existing[0])
                        merged = merge_observation(original, value)
                        if merged != original:
                            payload = encode(merged)
                            old_size, tier = self._db.execute('SELECT size,tier FROM observations WHERE stream=? AND id=?',
                                (stream, identity)).fetchone()
                            size = len(payload.encode()) + len(stream.encode()) + len(identity.encode())
                            self._reserve(old_size, size, tier=tier)
                            self._db.execute('UPDATE observations SET payload=?,size=?,evidence_ref_key=? WHERE stream=? AND id=?',
                                (payload, size, fingerprint(merged.evidence_ref) if merged.evidence_ref is not None else None, stream, identity))
                        continue
                    fold = observation_fold(value)
                    self._insert('observations', stream, identity, value,
                        {'sequence': value.sequence, 'source_id': value.key.source_id, 'issue_id': value.key.issue_id or '',
                         'asset_id': value.key.asset_id, 'fold_key': fold, 'observed_at': value.observed_at.isoformat(),
                         'evidence_ref_key': fingerprint(value.evidence_ref) if value.evidence_ref is not None else None})
                    self._pointer(stream, fold, 'observation', identity, None, value.observed_at.isoformat(), value.sequence)
                for identity, producer, target, reference, sequence, represented_identity in batch.representations:
                    if sequence <= applied:
                        continue
                    if not page.after < sequence <= page.scanned_through:
                        raise StratboxValueError('source_state.retention_outside_page')
                    self._insert('representation_index', stream, identity, reference,
                        {'producer_id': producer, 'target_id': target, 'sequence': sequence,
                         'value_identity': represented_identity})
                for value in batch.results:
                    if value.sequence <= applied:
                        continue
                    count = self._db.execute('SELECT count(*) FROM source_links WHERE stream=? AND accepted_id=?',
                        (stream, value.accepted_value_id)).fetchone()[0]
                    if count != value.source_link_count:
                        raise StratboxValueError('source_state.link_count_conflict')
                self._apply_retirements(page, batch.retired_accepted_ids, applied)
                checkpoint = next_checkpoint(page, previous)
                if checkpoint != previous:
                    self._set_checkpoint(checkpoint)
                self._db.executemany('UPDATE usage SET count=?,bytes=? WHERE tier=?',
                    ((*totals, tier) for tier, totals in self._page_usage.items()))
                self._db.execute('COMMIT')
                return checkpoint
            except BaseException:
                self._db.execute('ROLLBACK')
                raise
            finally:
                self._page_usage = None


    def _apply_retirements(self, page, retired, applied, *, max_records=100000):
        deleted = 0
        floor = self._history_floor(page.stream_id)
        for reference, sequence in retired:
            if reference.stream_id != page.stream_id or not page.after < sequence <= page.scanned_through:
                raise StratboxValueError('source_state.record_outside_page')
            if sequence <= applied:
                continue
            target = self._db.execute('SELECT value_identity,sequence FROM result_index WHERE stream=? AND id=?',
                (page.stream_id, reference.accepted_value_id)).fetchone()
            if target is None:
                continue
            if target[0] != reference.value_identity:
                raise StratboxValueError('source_state.immutable_conflict')
            orphaned = self._db.execute('''SELECT c.id FROM source_coordinates c WHERE c.stream=?
                AND EXISTS(SELECT 1 FROM source_links l WHERE l.stream=c.stream AND l.coordinate_id=c.id AND l.accepted_id=?)
                AND NOT EXISTS(SELECT 1 FROM source_links l WHERE l.stream=c.stream AND l.coordinate_id=c.id AND l.accepted_id<>?)
                LIMIT ?''', (page.stream_id, reference.accepted_value_id, reference.accepted_value_id, max_records + 1)).fetchall()
            queries = (
                ('current_pointers', 'accepted_id=?', (reference.accepted_value_id,)),
                ('source_links', 'accepted_id=?', (reference.accepted_value_id,)),
                ('representation_index', '(producer_id=? OR target_id=?)',
                    (reference.accepted_value_id, reference.accepted_value_id)),
                ('result_index', 'id=?', (reference.accepted_value_id,)),
            )
            required = sum(self._db.execute(f'SELECT count(*) FROM {table} WHERE stream=? AND {condition}',
                (page.stream_id, *arguments)).fetchone()[0] for table, condition, arguments in queries) + len(orphaned)
            if deleted + required > max_records:
                raise SourceStateCapacityExceeded('retention_records', current=deleted, required=required, limit=max_records)
            for table, condition, arguments in queries:
                rows = self._db.execute(f'SELECT id FROM {table} WHERE stream=? AND {condition}',
                    (page.stream_id, *arguments)).fetchall()
                for (identity,) in rows:
                    self._delete(table, page.stream_id, identity)
            for (identity,) in orphaned:
                self._delete('source_coordinates', page.stream_id, identity)
            deleted += required
            floor = max(floor, target[1])
        if floor != self._history_floor(page.stream_id):
            self._db.execute('''INSERT INTO history_retention VALUES(?,?) ON CONFLICT(stream)
                DO UPDATE SET retired_through=max(retired_through,excluded.retired_through)''', (page.stream_id, floor))

    def _delete(self, table, stream, identity):
        row = self._db.execute(f'SELECT size,tier FROM {table} WHERE stream=? AND id=?', (stream, identity)).fetchone()
        if row is None:
            return
        self._db.execute(f'DELETE FROM {table} WHERE stream=? AND id=?', (stream, identity))
        if self._page_usage is not None:
            count, size = self._page_usage[row[1]]
            self._page_usage[row[1]] = (count - 1, size - row[0])
        else:
            self._db.execute('UPDATE usage SET count=count-1,bytes=bytes-? WHERE tier=?', row)

    def observation_proof_referenced(self, reference):
        """Exact compact proof references remain protected across hot/cold tiers."""
        from stratbox.shared.data.state_evidence import ObjectRef
        if not isinstance(reference, ObjectRef):
            raise StratboxValueError('source_state.query_invalid')
        with self._lock:
            return self._db.execute('SELECT 1 FROM observations WHERE stream=? AND evidence_ref_key=? LIMIT 1',
                (reference.realm, fingerprint(reference))).fetchone() is not None

    def validate_integrity(self):
        """Verify derived rows, cut and exact usage without trusting a mutable counter."""
        with self._lock:
            if self._db.execute('PRAGMA quick_check').fetchone()[0] != 'ok' or self._db.execute('PRAGMA foreign_key_check').fetchone():
                raise StratboxValueError('source_state.checkpoint_integrity')
            for table in _TABLES:
                if self._db.execute(f'SELECT 1 FROM {table} WHERE tier NOT IN (0,1) LIMIT 1').fetchone():
                    raise StratboxValueError('source_state.checkpoint_integrity')
            for tier in (0, 1):
                count, size = 0, 0
                count_limit, size_limit = ((self.max_records, self.max_bytes) if tier == 0
                    else (self.max_archive_records, self.max_archive_bytes))
                for table in _TABLES:
                    for stream, identity, payload, recorded in self._db.execute(
                            f'SELECT stream,id,payload,size FROM {table} WHERE tier=?', (tier,)):
                        measured = len(stream.encode()) + len(identity.encode()) + len(payload.encode())
                        if measured != recorded or measured > self.max_record_bytes:
                            raise StratboxValueError('source_state.checkpoint_integrity')
                        count, size = count + 1, size + measured
                        if count > count_limit or size > size_limit:
                            raise StratboxValueError('source_state.checkpoint_integrity')
                if (count, size) != self._db.execute('SELECT count,bytes FROM usage WHERE tier=?', (tier,)).fetchone():
                    raise StratboxValueError('source_state.checkpoint_integrity')
            for payload, proof_key in self._db.execute('SELECT payload,evidence_ref_key FROM observations'):
                observation = decode(payload)
                if proof_key != (fingerprint(observation.evidence_ref) if observation.evidence_ref is not None else None):
                    raise StratboxValueError('source_state.checkpoint_integrity')
            missing = self._db.execute('''SELECT 1 FROM current_pointers p WHERE kind NOT IN ('link','observation') OR
                (kind='link' AND NOT EXISTS(SELECT 1 FROM source_links l WHERE l.stream=p.stream AND l.id=p.target_id
                    AND l.accepted_id=p.accepted_id AND l.sequence=p.sequence)) OR
                (kind='observation' AND NOT EXISTS(SELECT 1 FROM observations o WHERE o.stream=p.stream AND o.id=p.target_id)) LIMIT 1''').fetchone()
            if missing:
                raise StratboxValueError('source_state.checkpoint_integrity')
            for table in _TABLES:
                if self._db.execute(f'''SELECT 1 FROM {table} r WHERE NOT EXISTS(
                        SELECT 1 FROM projection_meta m WHERE m.stream=r.stream) LIMIT 1''').fetchone():
                    raise StratboxValueError('source_state.checkpoint_integrity')
            for stream, identity, payload in self._db.execute('SELECT stream,id,payload FROM result_index'):
                value = decode(payload)
                count = self._db.execute('SELECT count(*) FROM source_links WHERE stream=? AND accepted_id=?',
                    (stream, identity)).fetchone()[0]
                if value.accepted_value_id != identity or value.source_link_count != count:
                    raise StratboxValueError('source_state.checkpoint_integrity')
            for (payload,) in self._db.execute('SELECT payload FROM projection_meta'):
                checkpoint = decode(payload)
                for table in ('result_index', 'source_links', 'observations', 'representation_index', 'current_pointers'):
                    if self._db.execute(f'SELECT 1 FROM {table} WHERE stream=? AND sequence>? LIMIT 1',
                            (checkpoint.stream_id, checkpoint.applied_through)).fetchone():
                        raise StratboxValueError('source_state.checkpoint_integrity')
            return True

    def export_checkpoint(self, destination, *, max_bytes=None):
        if max_bytes is not None and (type(max_bytes) is not int or max_bytes < 1):
            raise StratboxValueError('source_state.checkpoint_limit_invalid')
        destination = Path(destination).resolve()
        if destination == self.path or destination.exists():
            raise StratboxValueError('source_state.checkpoint_destination_exists')
        destination.parent.mkdir(parents=True, exist_ok=True)
        with self._lock:
            self.validate_integrity()
            page_size = self._db.execute('PRAGMA page_size').fetchone()[0]
            def check_size(_status, _remaining, total):
                if max_bytes is not None and total * page_size > max_bytes:
                    raise StratboxValueError('source_state.checkpoint_size_limit')
            check_size(None, None, self._db.execute('PRAGMA page_count').fetchone()[0])
            target = sqlite3.connect(destination)
            try:
                self._db.backup(target, pages=64, progress=check_size)
                target.execute('PRAGMA journal_mode=DELETE')
                if target.execute('PRAGMA integrity_check').fetchone()[0] != 'ok':
                    raise StratboxValueError('source_state.checkpoint_integrity')
            except BaseException:
                target.close()
                destination.unlink(missing_ok=True)
                raise
            finally:
                target.close()
        return str(destination)

    def close(self):
        with self._lock:
            self._db.close()

    def __enter__(self):
        return self

    def __exit__(self, *_):
        self.close()
