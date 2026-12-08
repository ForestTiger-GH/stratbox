"""Normalized transactional projection operations and bound paging helpers."""
from __future__ import annotations

import base64
import json
from collections.abc import Mapping
from dataclasses import dataclass, replace
from hashlib import sha256
from typing import Protocol

from stratbox.shared.data.codecs.canonical import canonical_tree
from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.data.codecs.portable import restore_tree
from stratbox.shared.data.journal import JournalPage
from stratbox.shared.data.processing import SourceStateKey, StateProjectionCheckpoint
from stratbox.shared.errors import StratboxValueError


@dataclass(frozen=True, slots=True)
class ProjectionBatch:
    results: tuple = ()
    links: tuple = ()
    observations: tuple = ()
    coordinates: tuple = ()
    representations: tuple = ()
    retired_accepted_ids: tuple = ()


class SourceStateStore(Protocol):
    def checkpoint(self, stream_id: str) -> StateProjectionCheckpoint | None: ...
    def projection_capacity(self, stream_id: str): ...
    def projection_delta(self, fact, *, records=None, data=None): ...
    def apply_page(self, page: JournalPage, batch: ProjectionBatch): ...
    def query(self, query, *, horizon=None, budget=None): ...
    def read(self, keys, *, stream_id: str, minimum_applied_through=0, limit=1000,
             max_bytes=4 * 1024 * 1024, scan_limit=10000, cursor=None, view='current',
             stages=(), basis_identity=None, producer_action_id=None, accepted_ids=()): ...
    def result(self, accepted, *, max_bytes=1024 * 1024): ...
    def links(self, accepted, *, keys=(), horizon=None, budget=None, cursor=None, view='history'): ...
    def observation_proof_referenced(self, reference) -> bool: ...
    def validate_against(self, journal, *, evidence, max_records=None, max_bytes=None, max_object_bytes=64 * 1024**2): ...


def normalize_keys(keys):
    keys = tuple(keys)
    if len(keys) > 1000:
        raise StratboxValueError('source_state.key_limit')
    values = tuple(value if isinstance(value, SourceStateKey) else SourceStateKey(value) if isinstance(value, str)
                   else SourceStateKey(**value) if isinstance(value, Mapping) else None for value in keys)
    if any(value is None for value in values) or len(set(values)) != len(values):
        raise StratboxValueError('source_state.keys_invalid')
    return values


def matches(pattern, key):
    return (key is not None and pattern.source_id == key.source_id and (pattern.issue_id is None or pattern.issue_id == key.issue_id)
            and (pattern.asset_id is None or pattern.asset_id == key.asset_id))


def validate_page(page, checkpoint):
    if not isinstance(page, JournalPage) or page.filters:
        raise StratboxValueError('source_state.unfiltered_page_required')
    if checkpoint is None:
        if page.after != 0 or page.retained_after != 0:
            raise StratboxValueError('source_state.history_missing')
        applied = 0
    else:
        if page.stream_id != checkpoint.stream_id:
            raise StratboxValueError('source_state.stream_conflict')
        applied = checkpoint.applied_through
        if page.after > applied:
            raise StratboxValueError('source_state.coverage_gap')
    return applied


def next_checkpoint(page, previous):
    applied = max(page.scanned_through, previous.applied_through if previous else 0)
    retained = max(page.retained_after, previous.retained_after if previous else 0)
    tail = max(page.tail, previous.observed_tail if previous else 0)
    changed = previous is None or (applied, retained, tail) != (
        previous.applied_through, previous.retained_after, previous.observed_tail)
    return StateProjectionCheckpoint(page.stream_id, applied, retained, tail,
        previous.coverage_complete if previous else True,
        (previous.generation if previous else 0) + int(changed))


def observation_id(value):
    return fingerprint(('observation', value.key, value.observation_id, value.evidence_identity))


def merge_observation(original, incoming):
    """One observation may be carried by several ports of the same commitment."""
    compared = replace(incoming, sequence=original.sequence, evidence_ref=original.evidence_ref,
        retained_reference=original.retained_reference)
    if compared != original:
        raise StratboxValueError('source_state.immutable_conflict')
    return replace(original, evidence_ref=original.evidence_ref or incoming.evidence_ref,
        retained_reference=original.retained_reference or incoming.retained_reference)


def observation_fold(value):
    return fingerprint(('observation', value.key, value.comparison_scope))


def link_fold(descriptor, link):
    return fingerprint(('source_link', descriptor, link.key or link.coordinate_id, link.input_role, link.qualification, link.fold_slot))


def detached(value):
    return restore_tree(canonical_tree(value))


def encode(value):
    return json.dumps(canonical_tree(value), sort_keys=True, separators=(',', ':'), ensure_ascii=False)


def decode(value):
    return restore_tree(json.loads(value))


def cursor_encode(query, checkpoint, position, *, mode='source'):
    data = {'epoch': 2, 'mode': mode, 'stream': checkpoint.stream_id, 'query': query.identity,
        'generation': checkpoint.generation, 'cut': checkpoint.applied_through, 'position': position}
    raw = json.dumps(data, sort_keys=True, separators=(',', ':')).encode()
    token = base64.urlsafe_b64encode(raw).decode().rstrip('=')
    return token + '.' + sha256(raw).hexdigest()


def cursor_decode(cursor, query, checkpoint, *, mode='source'):
    if not isinstance(cursor, str) or len(cursor) > 8192:
        raise StratboxValueError('source_state.cursor_invalid')
    try:
        token, digest = cursor.split('.')
        raw = base64.b64decode(token + '=' * (-len(token) % 4), altchars=b'-_', validate=True)
        data = json.loads(raw)
        if sha256(raw).hexdigest() != digest or set(data) != {'epoch', 'mode', 'stream', 'query', 'generation', 'cut', 'position'}:
            raise ValueError('shape')
        position = data['position']
        if (data['epoch'] != 2 or data['mode'] != mode or data['stream'] != query.stream_id or data['query'] != query.identity
                or not isinstance(position, list) or len(position) != 3 or type(position[0]) is not int
                or position[0] < 0 or position[1] not in ('link', 'observation', 'result')
                or not isinstance(position[2], str)):
            raise ValueError('binding')
    except (ValueError, TypeError, UnicodeError, KeyError) as error:
        raise StratboxValueError('source_state.cursor_invalid') from error
    if (data['generation'], data['cut']) != (checkpoint.generation, checkpoint.applied_through):
        raise StratboxValueError('source_state.cursor_expired')
    return tuple(position)
