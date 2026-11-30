"""Compact source-state read contracts, independent of scientific object bodies."""
from __future__ import annotations

from dataclasses import dataclass, replace
from datetime import datetime, timezone

from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.data.processing.stages import STAGES
from stratbox.shared.errors import StratboxValueError


def _strings(values, *, limit=10000):
    result = tuple(values)
    if len(result) > limit or any(not isinstance(value, str) or not value for value in result):
        raise StratboxValueError('processing.invalid_members')
    return result


def utc_instant(value):
    if not isinstance(value, datetime) or value.tzinfo is None or value.utcoffset() is None:
        raise StratboxValueError('processing.aware_time_required')
    return value.astimezone(timezone.utc)


@dataclass(frozen=True, slots=True)
class SourceStateKey:
    """None selects any issue/asset in a query; stored keys are exact coordinates."""
    __semantic_type_id__ = 'data.source_state_key'
    source_id: str
    issue_id: str | None = None
    asset_id: str | None = None

    def __post_init__(self):
        if (not isinstance(self.source_id, str) or not self.source_id or len(self.source_id) > 4096
                or self.issue_id is not None and (not isinstance(self.issue_id, str) or len(self.issue_id) > 4096)
                or self.asset_id is not None and (not isinstance(self.asset_id, str) or len(self.asset_id) > 4096)):
            raise StratboxValueError('source_state.key_invalid')

    @property
    def identity(self):
        return fingerprint(self)


@dataclass(frozen=True, slots=True)
class SourceObservation:
    """Observation summary; evidence_ref resolves the proof under a separate budget."""
    __semantic_type_id__ = 'data.source_observation'
    key: SourceStateKey
    observation_id: str
    observed_at: datetime
    comparison_scope: str
    evidence_identity: str
    material_identity: object | None = None
    representation_identity: str | None = None
    retained_reference: object | None = None
    sequence: int = 0
    evidence_ref: object | None = None

    def __post_init__(self):
        if not isinstance(self.key, SourceStateKey) or not self.observation_id or not self.comparison_scope or not self.evidence_identity:
            raise StratboxValueError('source_state.observation_invalid')
        object.__setattr__(self, 'observed_at', utc_instant(self.observed_at))
        if type(self.sequence) is not int or self.sequence < 0:
            raise StratboxValueError('source_state.sequence_invalid')


@dataclass(frozen=True, slots=True)
class AcceptedUseSummary:
    """One immutable result per accepted use, regardless of source-link cardinality."""
    __semantic_type_id__ = 'data.accepted_use_summary'
    accepted_value_id: str
    value_identity: str
    stage: str | None
    action_id: str
    basis_identity: str
    accepted_at: datetime
    sequence: int
    source_link_count: int = 0
    manifest_ref: object | None = None
    accepted_use_ref: object | None = None
    assessment_ref: object | None = None
    assessment_complete: bool | None = None
    retained_reference: object | None = None
    persistent: bool = False
    selection_identity: str | None = None
    observation_ref: str | None = None
    material_basis_identity: str | None = None
    material_count: int = 0
    effect_ids: tuple[str, ...] = ()
    effect_count: int = 0
    effects_complete: bool = True
    destination_identity: str | None = None
    certificate_count: int = 0
    certificate_ref: object | None = None
    represents_value_identity: str | None = None
    represents_accepted_id: str | None = None
    restore_via: str | None = None
    output_name: str | None = None
    output_role: str = 'data'
    value_payload_ref: object | None = None
    payload_status: str = 'session_only'
    payload_durability: str = 'session_only'

    def __post_init__(self):
        if (self.stage is not None and self.stage not in STAGES or not self.accepted_value_id or not self.value_identity
                or self.payload_status not in {'retained', 'session_only', 'retired', 'missing', 'metadata_only', 'not_retained'}
                or self.payload_durability not in {'session_only', 'durable', 'volatile'}):
            raise StratboxValueError('source_state.output_invalid')
        if (type(self.sequence) is not int or self.sequence < 1 or type(self.persistent) is not bool
                or type(self.source_link_count) is not int or self.source_link_count < 0
                or self.assessment_complete is not None and type(self.assessment_complete) is not bool):
            raise StratboxValueError('source_state.output_position_invalid')
        object.__setattr__(self, 'accepted_at', utc_instant(self.accepted_at))
        if (not isinstance(self.basis_identity, str) or not self.basis_identity
                or any(type(count) is not int or count < 0 for count in
                       (self.material_count, self.effect_count, self.certificate_count))
                or type(self.effects_complete) is not bool
                or self.effect_count < len(self.effect_ids)
                or self.effects_complete and self.effect_count != len(self.effect_ids)):
            raise StratboxValueError('source_state.output_invalid')
        object.__setattr__(self, 'effect_ids', _strings(self.effect_ids, limit=16))

    @property
    def fold_identity(self):
        return fingerprint(('result', self.stage, self.output_name, self.material_basis_identity,
            self.basis_identity, self.selection_identity, self.destination_identity,
            self.represents_value_identity, self.represents_accepted_id))


@dataclass(frozen=True, slots=True)
class SourceLink:
    """A distinct source use; equal coordinates never erase different provenance."""
    __semantic_type_id__ = 'data.source_link'
    accepted_value_id: str
    link_id: str
    key: SourceStateKey | None
    source_use_id: str
    sequence: int
    coordinate_id: str
    input_role: str = 'source'
    qualification: str = 'declared'
    evidence_ref: str | None = None
    material_identity: object | None = None
    ordinal: int = 0
    fold_slot: int = 0

    def __post_init__(self):
        if (self.key is not None and not isinstance(self.key, SourceStateKey)
                or any(not isinstance(value, str) or not value for value in
                    (self.accepted_value_id, self.link_id, self.source_use_id, self.coordinate_id,
                     self.input_role, self.qualification))
                or type(self.sequence) is not int or self.sequence < 1
                or type(self.ordinal) is not int or self.ordinal < 0
                or type(self.fold_slot) is not int or self.fold_slot < 0):
            raise StratboxValueError('source_state.link_invalid')


@dataclass(frozen=True, slots=True)
class StateProjectionCheckpoint:
    __semantic_type_id__ = 'data.state_projection_checkpoint'
    stream_id: str
    applied_through: int
    retained_after: int = 0
    observed_tail: int = 0
    coverage_complete: bool = True
    generation: int = 0
    schema_epoch: int = 2

    def __post_init__(self):
        if (not self.stream_id or any(type(value) is not int or value < 0 for value in
                (self.applied_through, self.retained_after, self.observed_tail, self.generation))
                or self.retained_after > self.applied_through or self.applied_through > self.observed_tail
                or self.schema_epoch != 2):
            raise StratboxValueError('source_state.checkpoint_invalid')


@dataclass(frozen=True, slots=True)
class SourceStateQuery:
    __semantic_type_id__ = 'data.source_state_query'
    keys: tuple[SourceStateKey, ...]
    stream_id: str
    minimum_applied_through: int = 0
    view: str = 'current'
    stages: tuple[str, ...] = ()
    basis_identity: str | None = None
    producer_action_id: str | None = None
    accepted_ids: tuple[str, ...] = ()
    cursor: str | None = None

    def __post_init__(self):
        object.__setattr__(self, 'keys', tuple(self.keys))
        object.__setattr__(self, 'stages', _strings(self.stages))
        object.__setattr__(self, 'accepted_ids', _strings(self.accepted_ids, limit=1000))
        if (not self.stream_id or len(self.keys) > 1000
                or any(not isinstance(value, SourceStateKey) for value in self.keys)
                or len(set(self.keys)) != len(self.keys)
                or type(self.minimum_applied_through) is not int or self.minimum_applied_through < 0
                or self.view not in {'current', 'history'} or any(stage not in STAGES for stage in self.stages)
                or self.cursor is not None and (not isinstance(self.cursor, str) or not 1 <= len(self.cursor) <= 8192)):
            raise StratboxValueError('source_state.query_invalid')

    @property
    def identity(self):
        return fingerprint(replace(self, cursor=None))


@dataclass(frozen=True, slots=True)
class SourceStateReadBudget:
    __semantic_type_id__ = 'data.source_state_read_budget'
    max_records: int = 1000
    max_bytes: int = 4 * 1024 * 1024
    max_scan: int = 10000

    def __post_init__(self):
        if (type(self.max_records) is not int or not 1 <= self.max_records <= 10000
                or type(self.max_bytes) is not int or self.max_bytes < 1
                or type(self.max_scan) is not int or not 1 <= self.max_scan <= 1000000):
            raise StratboxValueError('source_state.page_invalid')


@dataclass(frozen=True, slots=True)
class SourceStatePage:
    __semantic_type_id__ = 'data.source_state_page'
    keys: tuple[SourceStateKey, ...]
    checkpoint: StateProjectionCheckpoint
    results: tuple[AcceptedUseSummary, ...] = ()
    matching_links: tuple[SourceLink, ...] = ()
    observations: tuple[SourceObservation, ...] = ()
    minimum_applied_through: int = 0
    truncated: bool = False
    next_cursor: str | None = None
    starts_cursor: str | None = None
    view: str = 'current'
    history_retained_after: int = 0
    scanned: int = 0

    def __post_init__(self):
        for name in ('keys', 'results', 'matching_links', 'observations'):
            object.__setattr__(self, name, tuple(getattr(self, name)))
        ids = {item.accepted_value_id for item in self.results}
        if (len(self.keys) > 1000 or len(self.results) + len(self.matching_links) + len(self.observations) > 30000
                or len(ids) != len(self.results)
                or any(item.accepted_value_id not in ids for item in self.matching_links)):
            raise StratboxValueError('source_state.snapshot_limit')
        if type(self.minimum_applied_through) is not int or self.minimum_applied_through < 0:
            raise StratboxValueError('source_state.horizon_invalid')
        if (self.view not in {'current', 'history'} or type(self.history_retained_after) is not int
                or not 0 <= self.history_retained_after <= self.checkpoint.applied_through):
            raise StratboxValueError('source_state.history_horizon_invalid')

    @property
    def complete(self):
        return (self.checkpoint.coverage_complete and not self.truncated and self.starts_cursor is None
                and self.checkpoint.applied_through >= self.minimum_applied_through
                and (self.view == 'current' or self.history_retained_after == 0))

    @property
    def coverage_reason(self):
        if not self.checkpoint.coverage_complete:
            return 'history_missing'
        if self.checkpoint.applied_through < self.minimum_applied_through:
            return 'projection_behind'
        if self.truncated or self.starts_cursor is not None:
            return 'page_incomplete'
        if self.view == 'history' and self.history_retained_after:
            return 'history_retired'
        return 'complete'

    def for_source(self, source_id):
        links = tuple(link for link in self.matching_links if link.key is not None and link.key.source_id == source_id)
        ids = {link.accepted_value_id for link in links}
        return replace(self, keys=tuple(key for key in self.keys if key.source_id == source_id),
            results=tuple(value for value in self.results if value.accepted_value_id in ids),
            matching_links=links,
            observations=tuple(value for value in self.observations if value.key.source_id == source_id))
