"""Processing state semantic contracts."""
from __future__ import annotations
from stratbox.shared.errors import StratboxValueError

from dataclasses import dataclass, field, fields, is_dataclass, replace
from datetime import date, datetime, time, timedelta, timezone
from stratbox.shared.data.assessment import Assessment
from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.data.materials.acquisition import FetchEvidence
from stratbox.shared.data.materials.acquisition import ReadEvidence
from stratbox.shared.data.processing.stages import STAGES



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
    __semantic_type_id__ = 'data.source_state_key'
    source_id: str
    issue_id: str | None = None
    asset_id: str | None = None

    def __post_init__(self):
        if (not isinstance(self.source_id, str) or not self.source_id
                or self.issue_id is not None and not isinstance(self.issue_id, str)
                or self.asset_id is not None and not isinstance(self.asset_id, str)):
            raise StratboxValueError('source_state.key_invalid')

    @property
    def identity(self):
        return fingerprint(self)


@dataclass(frozen=True, slots=True)
class SourceObservation:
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
    acquisition_evidence: object | None = None

    def __post_init__(self):
        if not isinstance(self.key, SourceStateKey) or not self.observation_id or not self.comparison_scope or not self.evidence_identity:
            raise StratboxValueError('source_state.observation_invalid')
        object.__setattr__(self, 'observed_at', utc_instant(self.observed_at))
        if type(self.sequence) is not int or self.sequence < 0:
            raise StratboxValueError('source_state.sequence_invalid')
        if self.acquisition_evidence is not None:
            from stratbox.shared.data.materials.acquisition import FetchEvidence, ReadEvidence
            if (not isinstance(self.acquisition_evidence, (FetchEvidence, ReadEvidence))
                    or self.acquisition_evidence.material_identity != self.material_identity
                    or fingerprint(self.acquisition_evidence) != self.evidence_identity):
                raise StratboxValueError('source_state.acquisition_binding_invalid')


@dataclass(frozen=True, slots=True)
class RetainedOutput:
    __semantic_type_id__ = 'data.retained_output'
    key: SourceStateKey
    accepted_value_id: str
    value_identity: str
    stage: str
    action_id: str
    processing_basis: tuple[str, ...]
    accepted_at: datetime
    sequence: int
    retained_reference: object | None = None
    persistent: bool = False
    assessment: Assessment | None = None
    selection_identity: str | None = None
    observation_ref: str | None = None
    source_uses: tuple[object, ...] = ()
    effect_ids: tuple[str, ...] = ()
    destination_identity: str | None = None
    certificate_ids: tuple[str, ...] = ()
    represents_value_identity: str | None = None
    restore_via: str | None = None
    output_name: str | None = None

    def __post_init__(self):
        if not isinstance(self.key, SourceStateKey) or self.stage not in STAGES or not self.accepted_value_id or not self.value_identity:
            raise StratboxValueError('source_state.output_invalid')
        if type(self.sequence) is not int or self.sequence < 1 or type(self.persistent) is not bool:
            raise StratboxValueError('source_state.output_position_invalid')
        object.__setattr__(self, 'accepted_at', utc_instant(self.accepted_at))
        for name in ('processing_basis', 'effect_ids', 'certificate_ids'):
            object.__setattr__(self, name, _strings(getattr(self, name)))
        object.__setattr__(self, 'source_uses', tuple(self.source_uses))

    @property
    def basis_identity(self):
        return fingerprint(self.processing_basis)


@dataclass(frozen=True, slots=True)
class StateProjectionCheckpoint:
    __semantic_type_id__ = 'data.state_projection_checkpoint'
    stream_id: str
    applied_through: int
    retained_after: int = 0
    observed_tail: int = 0
    coverage_complete: bool = True

    def __post_init__(self):
        if (not self.stream_id or any(type(value) is not int or value < 0 for value in
                (self.applied_through, self.retained_after, self.observed_tail))
                or self.retained_after > self.applied_through or self.applied_through > self.observed_tail):
            raise StratboxValueError('source_state.checkpoint_invalid')


@dataclass(frozen=True, slots=True)
class SourceStateSnapshot:
    __semantic_type_id__ = 'data.source_state_snapshot'
    keys: tuple[SourceStateKey, ...]
    checkpoint: StateProjectionCheckpoint
    outputs: tuple[RetainedOutput, ...] = ()
    observations: tuple[SourceObservation, ...] = ()
    minimum_applied_through: int = 0
    truncated: bool = False
    next_after: tuple[int, str] | None = None
    starts_after: tuple[int, str] | None = None
    view: str = 'current'
    history_retained_after: int = 0

    def __post_init__(self):
        object.__setattr__(self, 'keys', tuple(self.keys))
        object.__setattr__(self, 'outputs', tuple(self.outputs))
        object.__setattr__(self, 'observations', tuple(self.observations))
        if len(self.keys) > 10000 or len(self.outputs) + len(self.observations) > 10000:
            raise StratboxValueError('source_state.snapshot_limit')
        if type(self.minimum_applied_through) is not int or self.minimum_applied_through < 0:
            raise StratboxValueError('source_state.horizon_invalid')
        if (self.view not in {'current', 'history'} or type(self.history_retained_after) is not int
                or not 0 <= self.history_retained_after <= self.checkpoint.applied_through):
            raise StratboxValueError('source_state.history_horizon_invalid')

    @property
    def complete(self):
        return (self.checkpoint.coverage_complete and not self.truncated and self.starts_after is None
                and self.checkpoint.applied_through >= self.minimum_applied_through
                and (self.view == 'current' or self.history_retained_after == 0))

    def for_source(self, source_id):
        from dataclasses import replace
        return replace(self, keys=tuple(k for k in self.keys if k.source_id == source_id),
            outputs=tuple(value for value in self.outputs if value.key.source_id == source_id),
            observations=tuple(value for value in self.observations if value.key.source_id == source_id))
