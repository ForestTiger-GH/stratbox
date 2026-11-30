"""Bounded keyset queries over normalized results, uses and observations."""
from __future__ import annotations

from dataclasses import replace
import sqlite3

from stratbox.core.storage.source_state.errors import SourceStateCapacityExceeded
from stratbox.core.storage.source_state.ports import cursor_decode, cursor_encode, decode, encode, normalize_keys
from stratbox.shared.data.datasets.models import SnapshotRef
from stratbox.shared.data.processing import SourceStatePage, SourceStateQuery, StateProjectionCheckpoint
from stratbox.shared.data.state_evidence import AcceptedUseRef
from stratbox.shared.errors import StratboxValueError


class SQLiteQuery:
    def _history_floor(self, stream_id):
        row = self._db.execute('SELECT retired_through FROM history_retention WHERE stream=?', (stream_id,)).fetchone()
        return row[0] if row else 0

    def _resolve_result(self, stream, value, cut):
        if value.retained_reference is not None:
            return value
        # The target accepted use is the authority boundary. Content hashes only
        # qualify an already exact relation; they never select its target.
        frontier, visited, traversed = [(value.accepted_value_id, value.value_identity)], set(), 0
        while frontier:
            target, expected_identity = frontier.pop(0)
            if target in visited:
                continue
            visited.add(target)
            rows = self._db.execute('''SELECT p.producer_id,p.payload,r.value_identity FROM representation_index p
                JOIN result_index r ON r.stream=p.stream AND r.id=p.producer_id
                WHERE p.stream=? AND p.target_id=? AND p.sequence<=?
                AND (p.value_identity IS NULL OR p.value_identity=?)
                ORDER BY p.sequence DESC,p.id DESC LIMIT 129''',
                (stream, target, cut, expected_identity)).fetchall()
            for producer, payload, represented_identity in rows:
                traversed += 1
                if traversed > 128:
                    raise SourceStateCapacityExceeded('scan_operations', current=0, required=traversed, limit=128)
                reference = decode(payload)
                if reference is None:
                    if producer not in visited:
                        frontier.append((producer, represented_identity))
                    continue
                effect = getattr(reference, 'effect_id', None)
                effects = tuple(dict.fromkeys((*value.effect_ids, *((effect,) if effect else ()))))
                return replace(value, retained_reference=reference, persistent=True,
                    effect_count=value.effect_count + int(effect is not None and effect not in value.effect_ids),
                    effects_complete=value.effects_complete and len(effects) <= 16,
                    restore_via='command.dataset.query' if isinstance(reference, SnapshotRef) else 'command.value.decode',
                    effect_ids=effects[:16])
        return value

    def read(self, keys, *, stream_id, minimum_applied_through=0, limit=1000,
             max_bytes=4 * 1024 * 1024, scan_limit=10000, cursor=None, view='current',
             stages=(), basis_identity=None, producer_action_id=None, accepted_ids=()):
        query = SourceStateQuery(normalize_keys(keys), stream_id, minimum_applied_through, view,
            tuple(stages), basis_identity, producer_action_id, tuple(accepted_ids), cursor)
        return self._query(query, limit=limit, max_bytes=max_bytes, scan_limit=scan_limit)

    def query(self, query, *, horizon=None, budget=None):
        if not isinstance(query, SourceStateQuery):
            raise StratboxValueError('source_state.query_invalid')
        return self._query(query, limit=getattr(budget, 'max_records', 1000),
            max_bytes=getattr(budget, 'max_bytes', 4 * 1024 * 1024),
            scan_limit=getattr(budget, 'max_scan', 10000), expected_horizon=horizon)

    def links(self, accepted, *, keys=(), horizon=None, budget=None, cursor=None, view='history'):
        stream = getattr(accepted, 'stream_id', None)
        identity = getattr(accepted, 'accepted_value_id', None)
        if not isinstance(accepted, AcceptedUseRef):
            raise StratboxValueError('source_state.query_invalid')
        # An explicit all-source lookup is distinct from an empty source query.
        return self._query(SourceStateQuery(normalize_keys(keys), stream, view=view,
            accepted_ids=(identity,), cursor=cursor), limit=getattr(budget, 'max_records', 1000),
            max_bytes=getattr(budget, 'max_bytes', 4 * 1024 * 1024),
            scan_limit=getattr(budget, 'max_scan', 10000), all_links=True, expected_horizon=horizon, expected_accepted=accepted)

    def result(self, accepted, *, max_bytes=1024 * 1024):
        if not isinstance(accepted, AcceptedUseRef):
            raise StratboxValueError('source_state.query_invalid')
        stream = getattr(accepted, 'stream_id', None)
        identity = getattr(accepted, 'accepted_value_id', None)
        with self._lock:
            row = self._db.execute('SELECT payload FROM result_index WHERE stream=? AND id=?', (stream, identity)).fetchone()
            if row is None:
                return None
            value = decode(row[0])
            expected = getattr(accepted, 'value_identity', value.value_identity)
            if value.value_identity != expected:
                raise StratboxValueError('source_state.immutable_conflict')
            size = len(row[0].encode())
            if type(max_bytes) is not int or max_bytes < size:
                raise SourceStateCapacityExceeded('read_bytes', current=0, required=size, limit=max_bytes)
            return value

    def _query(self, query, *, limit, max_bytes, scan_limit, all_links=False, expected_horizon=None, expected_accepted=None):
        if (type(limit) is not int or not 1 <= limit <= 10000 or type(max_bytes) is not int or max_bytes < 1
                or type(scan_limit) is not int or not 1 <= scan_limit <= 1000000):
            raise StratboxValueError('source_state.page_invalid')
        with self._lock:
            self._db.execute('BEGIN')
            try:
                checkpoint = self.checkpoint(query.stream_id) or StateProjectionCheckpoint(query.stream_id, 0, coverage_complete=False)
                if expected_horizon is not None and expected_horizon != checkpoint:
                    raise StratboxValueError('source_state.cursor_expired')
                if expected_accepted is not None:
                    accepted_row = self._db.execute('SELECT value_identity FROM result_index WHERE stream=? AND id=?',
                        (query.stream_id, expected_accepted.accepted_value_id)).fetchone()
                    if accepted_row is not None and accepted_row[0] != expected_accepted.value_identity:
                        raise StratboxValueError('source_state.immutable_conflict')
                after = cursor_decode(query.cursor, query, checkpoint, mode='links' if all_links else 'source') if query.cursor else (0, '', '')
                history_floor = self._history_floor(query.stream_id)
                blank = SourceStatePage(query.keys, checkpoint, minimum_applied_through=query.minimum_applied_through,
                    starts_cursor=query.cursor, view=query.view, history_retained_after=history_floor)
                # Reserve the eventual keyset cursor and count fields as well as
                # the serialized page envelope before reading a scientific row.
                total_bytes = len(encode(blank).encode()) + 1024
                if total_bytes > max_bytes:
                    raise SourceStateCapacityExceeded('read_bytes', current=0, required=total_bytes, limit=max_bytes)
                self._db.execute('CREATE TEMP TABLE IF NOT EXISTS state_query_keys(source_id TEXT,issue_id TEXT,asset_id TEXT)')
                self._db.execute('CREATE INDEX IF NOT EXISTS state_query_key_lookup ON state_query_keys(source_id,issue_id,asset_id)')
                self._db.execute('DELETE FROM state_query_keys')
                self._db.executemany('INSERT INTO state_query_keys VALUES(?,?,?)',
                    ((key.source_id, key.issue_id, key.asset_id) for key in query.keys))
                self._db.execute('CREATE TEMP TABLE IF NOT EXISTS state_query_ids(id TEXT PRIMARY KEY)')
                self._db.execute('DELETE FROM state_query_ids')
                self._db.executemany('INSERT OR IGNORE INTO state_query_ids VALUES(?)', ((identity,) for identity in query.accepted_ids))
                result_filter, result_arguments = '', []
                if query.stages:
                    result_filter += ' AND r.stage IN (' + ','.join('?' for _ in query.stages) + ')'
                    result_arguments.extend(query.stages)
                if query.basis_identity is not None:
                    result_filter += ' AND r.basis_identity=?'
                    result_arguments.append(query.basis_identity)
                if query.producer_action_id is not None:
                    result_filter += ' AND r.producer=?'
                    result_arguments.append(query.producer_action_id)
                if query.accepted_ids:
                    result_filter += ' AND EXISTS(SELECT 1 FROM state_query_ids q WHERE q.id=r.id)'
                parts, arguments = [], []
                if query.keys or all_links:
                    source_filter = '' if all_links and not query.keys else ''' AND EXISTS(SELECT 1 FROM state_query_keys q
                        WHERE q.source_id=c.source_id AND (q.issue_id IS NULL OR q.issue_id=c.issue_id)
                        AND (q.asset_id IS NULL OR q.asset_id=c.asset_id))'''
                    current_filter = '' if query.view == 'history' else ''' AND EXISTS(SELECT 1 FROM current_pointers p
                        WHERE p.stream=l.stream AND p.kind='link' AND p.target_id=l.id)'''
                    parts.append('''SELECT l.sequence AS sequence,'link' AS kind,l.id AS id,l.payload AS payload,l.accepted_id AS accepted
                        FROM source_links l JOIN source_coordinates c ON c.stream=l.stream AND c.id=l.coordinate_id
                        JOIN result_index r ON r.stream=l.stream AND r.id=l.accepted_id WHERE l.stream=? AND l.sequence<=?'''
                        + source_filter + current_filter + result_filter)
                    arguments.extend((query.stream_id, checkpoint.applied_through, *result_arguments))
                elif query.accepted_ids:
                    parts.append("SELECT r.sequence AS sequence,'result' AS kind,r.id AS id,r.payload AS payload,r.id AS accepted FROM result_index r WHERE r.stream=? AND r.sequence<=?" + result_filter)
                    arguments.extend((query.stream_id, checkpoint.applied_through, *result_arguments))
                if query.keys and not (query.stages or query.basis_identity or query.producer_action_id or query.accepted_ids):
                    current_filter = '' if query.view == 'history' else ''' AND EXISTS(SELECT 1 FROM current_pointers p
                        WHERE p.stream=o.stream AND p.kind='observation' AND p.target_id=o.id)'''
                    parts.append('''SELECT o.sequence,'observation',o.id,o.payload,NULL FROM observations o
                        WHERE o.stream=? AND o.sequence<=? AND EXISTS(SELECT 1 FROM state_query_keys q
                        WHERE q.source_id=o.source_id AND (q.issue_id IS NULL OR q.issue_id=o.issue_id)
                        AND (q.asset_id IS NULL OR q.asset_id=o.asset_id))''' + current_filter)
                    arguments.extend((query.stream_id, checkpoint.applied_through))
                results, links, observations, scanned, last, truncated = {}, [], [], 0, None, False
                if parts:
                    sql = 'SELECT * FROM (' + ' UNION ALL '.join(parts) + ') WHERE (sequence,kind,id)>(?,?,?) ORDER BY sequence,kind,id LIMIT ?'
                    steps = [0]
                    def exhausted():
                        steps[0] += 1000
                        return steps[0] > max(10000, scan_limit * 200)
                    self._db.set_progress_handler(exhausted, 1000)
                    rows = self._db.execute(sql, (*arguments, *after, min(limit, scan_limit) + 1))
                    for sequence, kind, identity, payload, accepted_id in rows:
                        if scanned >= min(limit, scan_limit):
                            truncated = True
                            break
                        value = decode(payload)
                        result, additional = None, len(payload.encode()) + 1
                        if accepted_id is not None and accepted_id not in results:
                            if kind == 'result':
                                result = value
                                additional = 0
                            else:
                                found = self._db.execute('SELECT payload FROM result_index WHERE stream=? AND id=?',
                                    (query.stream_id, accepted_id)).fetchone()
                                if found is None:
                                    raise StratboxValueError('source_state.link_result_missing')
                                result = decode(found[0])
                            result = self._resolve_result(query.stream_id, result, checkpoint.applied_through)
                            additional += len(encode(result).encode()) + 1
                        if total_bytes + additional > max_bytes:
                            if last is None:
                                raise SourceStateCapacityExceeded('read_bytes', current=total_bytes, required=additional, limit=max_bytes)
                            truncated = True
                            break
                        total_bytes += additional
                        if result is not None:
                            results[accepted_id] = result
                        if kind == 'link':
                            links.append(value)
                        elif kind == 'observation':
                            observations.append(value)
                        scanned += 1
                        last = (sequence, kind, identity)
                page = replace(blank, results=tuple(results.values()), matching_links=tuple(links),
                    observations=tuple(observations), scanned=scanned, truncated=truncated,
                    next_cursor=cursor_encode(query, checkpoint, last, mode='links' if all_links else 'source') if truncated else None)
                if len(encode(page).encode()) > max_bytes:
                    raise SourceStateCapacityExceeded('read_bytes', current=0, required=len(encode(page).encode()), limit=max_bytes)
                self._db.set_progress_handler(None, 0)
                self._db.execute('COMMIT')
                return page
            except sqlite3.OperationalError as error:
                self._db.set_progress_handler(None, 0)
                self._db.execute('ROLLBACK')
                if 'interrupted' in str(error).lower():
                    raise SourceStateCapacityExceeded('scan_operations', current=0,
                        required=max(10000, scan_limit * 200) + 1000, limit=max(10000, scan_limit * 200)) from error
                raise
            except BaseException:
                self._db.set_progress_handler(None, 0)
                self._db.execute('ROLLBACK')
                raise
