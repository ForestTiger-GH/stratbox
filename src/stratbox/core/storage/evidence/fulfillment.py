"""Bounded historical selection of confirmed scope fulfillment groups."""
import base64
from hashlib import sha256
import hmac
import json

from stratbox.core.storage.evidence.objects import encode
from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.data.expectations.fulfillment import (
    FulfillmentPage, FulfillmentRecord, validate_fulfillment_page,
)
from stratbox.shared.errors import StratboxValueError


def validate_fulfillment_group(store, data, *, run_id, scope_id, kind, sequence, historical=False):
    """Verify exact witness occurrences before publication and after recovery."""
    role, group = data.get('fulfillment_role'), data.get('fulfillment')
    if role is None and group is None:
        return
    code = 'evidence.ledger_corrupt' if historical else 'evidence.commit_conflict'
    if (not isinstance(role, str) or role not in {'final', 'ports'} or not isinstance(group, tuple) or len(group) > 32
            or role == 'final' and (not group or kind != 'acceptance.committed')
            or any(not isinstance(item, FulfillmentRecord) or item.run_id != run_id
                   or item.scope_id != scope_id or item.action_id != data.get('action_id') for item in group)
            or len({item.rule_id for item in group}) != len(group)):
        raise StratboxValueError(code)
    if role == 'final' and any(item.applicability == 'pending'
            or item.execution_outcome != data.get('outcome') for item in group):
        raise StratboxValueError(code)
    for witness in dict.fromkeys(ref for item in group for ref in item.witnesses):
        try:
            row = store._accepted_row(witness, allow_retired=historical)
        except StratboxValueError as error:
            raise StratboxValueError(code) from error
        if row[3] >= sequence:
            raise StratboxValueError(code)


def _cursor(store, query, cursor):
    if cursor is None:
        return store._floor + 1, 0, store._tail
    try:
        if not isinstance(cursor, str) or not 0 < len(cursor) <= 4096:
            raise ValueError()
        payload, digest = cursor.split('.')
        raw = base64.urlsafe_b64decode(payload)
        if not hmac.compare_digest(digest, hmac.new(store._cursor_key, raw, sha256).hexdigest()):
            raise ValueError()
        bound, generation, sequence, offset, tail = json.loads(raw)
        if (bound != query or generation != store._generation
                or any(type(value) is not int for value in (sequence, offset, tail))
                or not store._floor < sequence <= tail <= store._tail or not 0 <= offset < 32):
            raise ValueError()
    except (ValueError, TypeError) as error:
        raise StratboxValueError('evidence.cursor_invalid') from error
    return sequence, offset, tail


def _token(store, query, sequence, offset, tail):
    if sequence > tail:
        return None
    raw = json.dumps((query, store._generation, sequence, offset, tail),
                     separators=(',', ':')).encode()
    return base64.urlsafe_b64encode(raw).decode() + '.' + hmac.new(store._cursor_key, raw, sha256).hexdigest()


def read_fulfillment(store, run_id, *, scope_id, cursor, limit, scan_limit, max_bytes, decode_fact):
    validate_fulfillment_page(scope_id, 0, limit, max_bytes)
    if (not isinstance(run_id, str) or not 0 < len(run_id) <= 256
            or type(scan_limit) is not int or not 1 <= scan_limit <= 10000):
        raise StratboxValueError('evidence.query_invalid')
    with store._lock:
        store._require_confirmed_cut()
        store._load_state()
        query = fingerprint(('fulfillment.page', store.stream_id, run_id, scope_id))
        sequence, offset, tail = _cursor(store, query, cursor)
        rows = store._db.execute('SELECT sequence,payload FROM facts WHERE run_id=? '
            'AND sequence BETWEEN ? AND ? ORDER BY sequence LIMIT ?',
            (run_id, sequence, tail, scan_limit + 1))
        records, refs, used = [], {}, 0
        next_cursor = None
        for index, (position, raw) in enumerate(rows):
            if index == scan_limit:
                next_cursor = _token(store, query, position, 0, tail)
                break
            fact = decode_fact(raw)
            if (fact.kind != 'acceptance.committed' or fact.data.get('fulfillment_role') != 'final'
                    or scope_id is not None and fact.scope_id != scope_id):
                continue
            details = fact.data.get('details_ref')
            if details is not None and used + details.size > max_bytes:
                if not records:
                    raise StratboxValueError('evidence.page_limit')
                next_cursor = _token(store, query, position, offset if position == sequence else 0, tail)
                break
            resolved = store.resolve_fact(fact, max_bytes=max_bytes - used)
            group = resolved.data.get('fulfillment')
            if (not isinstance(group, tuple) or not 1 <= len(group) <= 32
                    or any(not isinstance(item, FulfillmentRecord) or item.run_id != run_id
                           or item.scope_id != fact.scope_id for item in group)):
                raise StratboxValueError('evidence.ledger_corrupt')
            start = offset if position == sequence else 0
            next_index = start
            used += details.size if details is not None else len(encode(group))
            for record in group[start:]:
                if len(records) == limit:
                    next_cursor = _token(store, query, position, next_index, tail)
                    break
                records.append(record)
                refs[position] = (fact.stream_id, position, fact.data['commit_id'])
                next_index += 1
            if next_cursor:
                break
        availability = ('recorded' if records else 'archived' if store._floor else
                        'scan_incomplete' if next_cursor else 'not_recorded')
        return FulfillmentPage(tuple(records), tail, next_cursor=next_cursor,
            availability=availability, publication_refs=tuple(refs.values()))
