"""Bounded atomic retention of complete accepted-use groups and precise horizons."""
from __future__ import annotations

from dataclasses import replace
from pathlib import Path

from stratbox.core.storage.source_state.errors import SourceStateCapacityExceeded
from stratbox.core.storage.source_state.maintenance import SourceStateMaintenance, SourceStateRetention
from stratbox.core.storage.source_state.ports import decode
from stratbox.shared.errors import StratboxValueError


class SQLiteRetention:
    def _archive(self, table, stream, identity):
        row = self._db.execute(f'SELECT size,tier FROM {table} WHERE stream=? AND id=?', (stream, identity)).fetchone()
        if row is None or row[1] == 1:
            return
        self._reserve(0, row[0], added=True, tier=1)
        self._db.execute(f'UPDATE {table} SET tier=1 WHERE stream=? AND id=?', (stream, identity))
        self._db.execute('UPDATE usage SET count=count-1,bytes=bytes-? WHERE tier=0', (row[0],))

    def _retention_queries(self, policy):
        current = '''stream=? AND sequence<=? AND accepted_id IS NOT NULL
            AND EXISTS(SELECT 1 FROM state_retired_ids x WHERE x.id=accepted_id)
            AND NOT EXISTS(SELECT 1 FROM state_protected_ids x WHERE x.id=accepted_id)'''
        results = '''r.stream=? AND r.sequence<=?
            AND NOT EXISTS(SELECT 1 FROM current_pointers p WHERE p.stream=r.stream AND p.accepted_id=r.id)
            AND NOT EXISTS(SELECT 1 FROM state_protected_ids x WHERE x.id=r.id)'''
        observations = '''o.stream=? AND o.sequence<=?
            AND NOT EXISTS(SELECT 1 FROM current_pointers p WHERE p.stream=o.stream AND p.kind='observation' AND p.target_id=o.id)'''
        if policy.disposition == 'archive':
            results += ' AND r.tier=0'
            observations += ' AND o.tier=0'
        else:
            results += ''' AND NOT EXISTS(SELECT 1 FROM representation_index p
                WHERE p.stream=r.stream AND p.target_id=r.id AND p.producer_id<>r.id)'''
            if not policy.retire_persistent:
                results += ''' AND r.persistent=0 AND NOT EXISTS(SELECT 1 FROM representation_index p
                    WHERE p.stream=r.stream AND p.producer_id=r.id)'''
        return current, results, observations

    def maintain(self, *, stream_id, policy):
        if not isinstance(policy, SourceStateRetention) or self._readonly:
            raise StratboxValueError('source_state.retention_invalid')
        with self._lock:
            self._db.execute('BEGIN IMMEDIATE')
            try:
                checkpoint = self.checkpoint(stream_id)
                if checkpoint is None or policy.through > checkpoint.applied_through:
                    raise StratboxValueError('source_state.compaction_cursor_invalid')
                for name, ids in (('state_protected_ids', policy.protected_accepted_ids),
                                  ('state_retired_ids', policy.retire_current_accepted_ids)):
                    self._db.execute(f'CREATE TEMP TABLE IF NOT EXISTS {name}(id TEXT PRIMARY KEY)')
                    self._db.execute(f'DELETE FROM {name}')
                    self._db.executemany(f'INSERT OR IGNORE INTO {name} VALUES(?)', ((identity,) for identity in ids))
                current_where, result_where, observation_where = self._retention_queries(policy)
                args = (stream_id, policy.through)
                retired, records, links, representations, coordinates = 0, 0, 0, 0, 0
                floor = self._history_floor(stream_id)
                candidates = self._db.execute('SELECT id FROM current_pointers WHERE ' + current_where +
                    ' ORDER BY sequence,id LIMIT ?', (*args, policy.limit)).fetchall()
                for (identity,) in candidates:
                    self._delete('current_pointers', stream_id, identity)
                    retired += 1
                remaining = policy.limit - retired
                candidates = self._db.execute('SELECT r.id,r.sequence FROM result_index r WHERE ' + result_where +
                    ' ORDER BY r.sequence,r.id LIMIT ?', (*args, remaining + 1)).fetchall()
                blocked_group = None
                for identity, sequence in candidates:
                    if remaining < 1:
                        break
                    tier_filter = ' AND tier=0' if policy.disposition == 'archive' else ''
                    link_count = self._db.execute('SELECT count(*) FROM source_links WHERE stream=? AND accepted_id=?' + tier_filter,
                        (stream_id, identity)).fetchone()[0]
                    representation_count = self._db.execute('SELECT count(*) FROM representation_index WHERE stream=? AND producer_id=?' + tier_filter,
                        (stream_id, identity)).fetchone()[0]
                    required = 1 + link_count + representation_count
                    if required > remaining:
                        blocked_group = required
                        break
                    operation = self._archive if policy.disposition == 'archive' else self._delete
                    # Complete groups move or retire in one transaction; no read
                    # ever observes a result whose declared links are half gone.
                    for (link_id,) in self._db.execute('SELECT id FROM source_links WHERE stream=? AND accepted_id=?' + tier_filter,
                            (stream_id, identity)).fetchall():
                        operation('source_links', stream_id, link_id)
                    for (representation_id,) in self._db.execute('SELECT id FROM representation_index WHERE stream=? AND producer_id=?' + tier_filter,
                            (stream_id, identity)).fetchall():
                        operation('representation_index', stream_id, representation_id)
                    operation('result_index', stream_id, identity)
                    remaining -= required
                    records, links, representations = records + 1, links + link_count, representations + representation_count
                    if policy.disposition == 'discard':
                        floor = max(floor, sequence)
                if blocked_group is not None and retired + records + links + representations == 0:
                    raise SourceStateCapacityExceeded('retention_records', current=0, required=blocked_group, limit=policy.limit)
                candidates = self._db.execute('SELECT o.id,o.sequence FROM observations o WHERE ' + observation_where +
                    ' ORDER BY o.sequence,o.id LIMIT ?', (*args, remaining)).fetchall()
                operation = self._archive if policy.disposition == 'archive' else self._delete
                for identity, sequence in candidates:
                    operation('observations', stream_id, identity)
                    records, remaining = records + 1, remaining - 1
                    if policy.disposition == 'discard':
                        floor = max(floor, sequence)
                coordinate_where = '''c.stream=? AND NOT EXISTS(SELECT 1 FROM source_links l
                    WHERE l.stream=c.stream AND l.coordinate_id=c.id'''
                coordinate_where += ' AND l.tier=0)' if policy.disposition == 'archive' else ')'
                if policy.disposition == 'archive':
                    coordinate_where += ' AND c.tier=0'
                candidates = self._db.execute('SELECT c.id FROM source_coordinates c WHERE ' + coordinate_where +
                    ' ORDER BY c.id LIMIT ?', (stream_id, remaining)).fetchall()
                for (identity,) in candidates:
                    operation('source_coordinates', stream_id, identity)
                    coordinates, remaining = coordinates + 1, remaining - 1
                if policy.disposition == 'discard' and floor != self._history_floor(stream_id):
                    self._db.execute('''INSERT INTO history_retention VALUES(?,?) ON CONFLICT(stream)
                        DO UPDATE SET retired_through=max(retired_through,excluded.retired_through)''', (stream_id, floor))
                changed = retired + records + links + representations + coordinates
                if changed:
                    self._set_checkpoint(replace(checkpoint, generation=checkpoint.generation + 1))
                has_more = any((
                    self._db.execute('SELECT 1 FROM current_pointers WHERE ' + current_where + ' LIMIT 1', args).fetchone(),
                    self._db.execute('SELECT 1 FROM result_index r WHERE ' + result_where + ' LIMIT 1', args).fetchone(),
                    self._db.execute('SELECT 1 FROM observations o WHERE ' + observation_where + ' LIMIT 1', args).fetchone(),
                    self._db.execute('SELECT 1 FROM source_coordinates c WHERE ' + coordinate_where + ' LIMIT 1', (stream_id,)).fetchone()))
                self._db.execute('COMMIT')
                return SourceStateMaintenance(stream_id, policy.through, policy.disposition, records,
                    links, representations, coordinates, has_more, floor, retired)
            except BaseException:
                self._db.execute('ROLLBACK')
                raise

    def compact(self, *, stream_id, through, limit=1000):
        report = self.maintain(stream_id=stream_id, policy=SourceStateRetention(through, 'discard', limit))
        return report.records

    def storage_usage(self):
        with self._lock:
            counters = {tier: (count, size) for tier, count, size in self._db.execute('SELECT tier,count,bytes FROM usage')}
            rows = {table: self._db.execute(f'SELECT count(*) FROM {table}').fetchone()[0]
                for table in ('result_index', 'source_links', 'source_coordinates', 'observations', 'representation_index', 'current_pointers')}
            physical = {name: (Path(str(self.path) + suffix).stat().st_size if self.path is not None
                and Path(str(self.path) + suffix).exists() else 0)
                for name, suffix in (('database', ''), ('wal', '-wal'), ('shm', '-shm'))}
            return {'hot_records': counters[0][0], 'hot_bytes': counters[0][1],
                'max_hot_records': self.max_records, 'max_hot_bytes': self.max_bytes,
                'max_archive_records': self.max_archive_records, 'max_archive_bytes': self.max_archive_bytes,
                'archive_records': counters[1][0], 'archive_bytes': counters[1][1],
                'logical_rows': rows, 'physical_bytes': physical,
                'free_pages': self._db.execute('PRAGMA freelist_count').fetchone()[0]}

    def recovery_metadata(self):
        with self._lock:
            rows = self._db.execute('SELECT payload FROM projection_meta ORDER BY stream LIMIT 10001').fetchall()
            if len(rows) > 10000:
                raise StratboxValueError('source_state.checkpoint_limit_invalid')
            checkpoints = tuple(decode(row[0]) for row in rows)
            return {'schema_epoch': 2, 'provider_id': self.provider_id,
                'limits': {'max_records': self.max_records, 'max_bytes': self.max_bytes,
                    'max_record_bytes': self.max_record_bytes, 'max_archive_records': self.max_archive_records,
                    'max_archive_bytes': self.max_archive_bytes},
                'checkpoints': checkpoints, 'history_retained_after': {item.stream_id: self._history_floor(item.stream_id) for item in checkpoints},
                'usage': {key: value for key, value in self.storage_usage().items()
                    if key not in {'physical_bytes', 'free_pages'}}}

    def retained_references(self, *, page_size=1000):
        if type(page_size) is not int or not 1 <= page_size <= 10000:
            raise StratboxValueError('source_state.page_invalid')
        for table in ('result_index', 'observations', 'representation_index'):
            after = ('', '')
            while True:
                with self._lock:
                    row = self._db.execute(f'SELECT stream,id,payload FROM {table} WHERE (stream,id)>(?,?) ORDER BY stream,id LIMIT 1', after).fetchone()
                    if row is None:
                        break
                    after = row[:2]
                    value = decode(row[2])
                    reference = value if table == 'representation_index' else getattr(value, 'retained_reference', None)
                if reference is not None:
                    yield reference
