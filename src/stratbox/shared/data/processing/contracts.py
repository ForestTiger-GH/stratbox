"""Processing contracts semantic contracts."""
from __future__ import annotations
from stratbox.shared.errors import StratboxValueError

from collections.abc import Mapping
from dataclasses import dataclass, field, fields, is_dataclass, replace
from datetime import date, datetime, time, timedelta, timezone
from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.data.codecs.immutable import immutable
from stratbox.shared.data.processing.state import SourceStateKey
from stratbox.shared.data.processing.state import StateProjectionCheckpoint
from stratbox.shared.data.processing.state import _strings
from stratbox.shared.data.processing.state import utc_instant
from stratbox.shared.data.processing.stages import STAGES



@dataclass(frozen=True, slots=True)
class ProcessingRequirement:
    __semantic_type_id__ = 'data.processing_requirement'
    stage: str
    basis_identity: str | None = None
    destination_identity: str | None = None
    persistent: bool = True
    allow_partial: bool = False
    output_name: str | None = None

    def __post_init__(self):
        if self.stage not in STAGES or type(self.persistent) is not bool or type(self.allow_partial) is not bool:
            raise StratboxValueError('processing.requirement_invalid')
        if self.output_name is not None and (not isinstance(self.output_name, str) or not self.output_name):
            raise StratboxValueError('processing.output_name_invalid')


@dataclass(frozen=True, slots=True)
class ProcessingGoal:
    __semantic_type_id__ = 'data.processing_goal'
    key: SourceStateKey
    requirements: tuple[ProcessingRequirement, ...]
    selection_identity: str | None = None

    def __post_init__(self):
        values = tuple(self.requirements)
        if not isinstance(self.key, SourceStateKey) or not values or len(values) > 100 or any(not isinstance(v, ProcessingRequirement) for v in values):
            raise StratboxValueError('processing.goal_invalid')
        if len({(v.stage, v.destination_identity, v.output_name) for v in values}) != len(values):
            raise StratboxValueError('processing.duplicate_requirement')
        object.__setattr__(self, 'requirements', values)

    @property
    def identity(self):
        return fingerprint(self)


@dataclass(frozen=True, slots=True)
class ProcessingBasis:
    __semantic_type_id__ = 'data.processing_basis'
    stages: Mapping[str, str] = field(default_factory=dict)
    input_identity: str | None = None

    def __post_init__(self):
        if not isinstance(self.stages, Mapping) or set(self.stages) - STAGES or any(not isinstance(v, str) or not v for v in self.stages.values()):
            raise StratboxValueError('processing.basis_invalid')
        object.__setattr__(self, 'stages', immutable(self.stages))


@dataclass(frozen=True, slots=True)
class ReferenceAvailability:
    __semantic_type_id__ = 'data.reference_availability'
    reference_identity: str
    checked_at: datetime
    status: str

    def __post_init__(self):
        if not self.reference_identity or self.status not in {'available', 'missing', 'unknown'}:
            raise StratboxValueError('processing.availability_invalid')
        object.__setattr__(self, 'checked_at', utc_instant(self.checked_at))


@dataclass(frozen=True, slots=True)
class ProcessingPolicy:
    __semantic_type_id__ = 'data.processing_policy'
    max_observation_age_seconds: float | None = None
    max_availability_age_seconds: float | None = None
    availability: tuple[ReferenceAvailability, ...] = ()
    unknown_effect_ids: tuple[str, ...] = ()
    confirmed_effect_ids: tuple[str, ...] = ()
    force_stages: tuple[str, ...] = ()

    def __post_init__(self):
        from math import isfinite
        for name in ('max_observation_age_seconds', 'max_availability_age_seconds'):
            value = getattr(self, name)
            if value is not None and (type(value) not in {int, float} or value < 0 or not isfinite(value)):
                raise StratboxValueError('processing.freshness_invalid')
        object.__setattr__(self, 'availability', tuple(self.availability))
        if any(not isinstance(v, ReferenceAvailability) for v in self.availability) or len(self.availability) > 10000:
            raise StratboxValueError('processing.availability_required')
        for name in ('unknown_effect_ids', 'confirmed_effect_ids', 'force_stages'):
            object.__setattr__(self, name, _strings(getattr(self, name)))
        if set(self.force_stages) - STAGES or set(self.unknown_effect_ids) & set(self.confirmed_effect_ids):
            raise StratboxValueError('processing.policy_conflict')


@dataclass(frozen=True, slots=True)
class ProcessingDecision:
    __semantic_type_id__ = 'data.processing_decision'
    key: SourceStateKey
    stage: str
    action: str
    reasons: tuple[str, ...]
    basis_identity: str | None = None
    entrance: object | None = None
    effect_ids: tuple[str, ...] = ()
    restore_via: str | None = None
    output_name: str | None = None

    def __post_init__(self):
        if self.action not in {'reuse', 'observe', 'index_catch_up', 'verify', 'acquire', 'inspect', 'identify', 'extract', 'interpret',
                'calculate', 'prepare', 'render', 'pack', 'retain', 'materialize', 'reconcile'}:
            raise StratboxValueError('processing.action_invalid')
        object.__setattr__(self, 'reasons', _strings(self.reasons))
        object.__setattr__(self, 'effect_ids', _strings(self.effect_ids))


@dataclass(frozen=True, slots=True)
class ProcessingAssessment:
    __semantic_type_id__ = 'data.processing_assessment'
    goal_identity: str
    evaluation_time: datetime
    decisions: tuple[ProcessingDecision, ...]
    checkpoint: StateProjectionCheckpoint

    def __post_init__(self):
        object.__setattr__(self, 'evaluation_time', utc_instant(self.evaluation_time))
        object.__setattr__(self, 'decisions', tuple(self.decisions))

    @property
    def no_work(self):
        return bool(self.decisions) and all(v.action == 'reuse' for v in self.decisions)

    @property
    def identity(self):
        return fingerprint(self)
