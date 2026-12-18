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
    __semantic_schema__ = 2
    __semantic_type_id__ = 'data.processing_requirement'
    stage: str
    basis_identity: str | None = None
    destination_identity: str | None = None
    persistent: bool = True
    allow_partial: bool = False
    output_name: str | None = None
    scope: object | None = None
    qualifications: tuple[object, ...] = ()
    expectation_identity: str | None = None
    currentness: str = 'pinned'
    allow_conditional: bool = False
    required_effect_ids: tuple[str, ...] = ()
    allowed_actions: tuple[str, ...] = ()
    source_key: SourceStateKey | None = None

    def __post_init__(self):
        if self.source_key is not None and not isinstance(self.source_key, SourceStateKey):
            raise StratboxValueError('processing.requirement_invalid')
        if self.stage not in STAGES or type(self.persistent) is not bool or type(self.allow_partial) is not bool:
            raise StratboxValueError('processing.requirement_invalid')
        if self.output_name is not None and (not isinstance(self.output_name, str) or not self.output_name):
            raise StratboxValueError('processing.output_name_invalid')
        if (self.expectation_identity is not None and (not isinstance(self.expectation_identity, str) or not 1 <= len(self.expectation_identity) <= 512)):
            raise StratboxValueError('processing.requirement_invalid')
        if self.currentness not in {'latest', 'pinned', 'as_known', 'not_required'} or type(self.allow_conditional) is not bool:
            raise StratboxValueError('processing.requirement_invalid')
        if self.scope is not None:
            from stratbox.shared.data.qualifications import ScopeRef
            if not isinstance(self.scope, ScopeRef):
                raise StratboxValueError('processing.requirement_invalid')
        from stratbox.shared.data.qualifications import QualificationRequirement
        qualifications = tuple(self.qualifications)
        if len(qualifications) > 100 or any(not isinstance(value, QualificationRequirement) for value in qualifications):
            raise StratboxValueError('processing.requirement_invalid')
        object.__setattr__(self, 'qualifications', qualifications)
        for name in ('required_effect_ids', 'allowed_actions'):
            object.__setattr__(self, name, _strings(getattr(self, name), limit=100))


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
        if len({(v.stage, v.destination_identity, v.output_name, fingerprint(v.scope), v.expectation_identity, v.source_key) for v in values}) != len(values):
            raise StratboxValueError('processing.duplicate_requirement')
        for value in values:
            if value.source_key is not None and (value.source_key.source_id != self.key.source_id
                    or self.key.issue_id is not None and value.source_key.issue_id != self.key.issue_id
                    or self.key.asset_id is not None and value.source_key.asset_id != self.key.asset_id):
                raise StratboxValueError('processing.goal_invalid')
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
    __semantic_schema__ = 2
    __semantic_type_id__ = 'data.processing_policy'
    max_observation_age_seconds: float | None = None
    max_availability_age_seconds: float | None = None
    availability: tuple[ReferenceAvailability, ...] = ()
    unknown_effect_ids: tuple[str, ...] = ()
    confirmed_effect_ids: tuple[str, ...] = ()
    force_stages: tuple[str, ...] = ()
    qualifications: tuple[object, ...] = ()
    coverage: tuple[object, ...] = ()
    currentness: tuple[object, ...] = ()
    knowledge_cut: object | None = None
    max_candidates: int = 10000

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
        for name in ('qualifications', 'coverage', 'currentness'):
            values = tuple(getattr(self, name))
            if len(values) > 10000:
                raise StratboxValueError('processing.policy_conflict')
            object.__setattr__(self, name, values)
        from stratbox.shared.data.qualifications import QualificationClaim
        from stratbox.shared.data.expectations import CoverageEvaluation
        from stratbox.shared.data.cuts import KnowledgeCut
        from stratbox.shared.data.lifecycle import CurrentnessAssessment
        for name, cls in (('qualifications', QualificationClaim), ('coverage', CoverageEvaluation), ('currentness', CurrentnessAssessment)):
            if any(not isinstance(value, cls) for value in getattr(self, name)):
                raise StratboxValueError('processing.policy_conflict')
        if self.knowledge_cut is not None and not isinstance(self.knowledge_cut, KnowledgeCut):
            raise StratboxValueError('processing.policy_conflict')
        if type(self.max_candidates) is not int or not 1 <= self.max_candidates <= 100000:
            raise StratboxValueError('processing.policy_conflict')


@dataclass(frozen=True, slots=True)
class ProcessingRoute:
    """A finite projection of an authored action, never an executable handler."""
    __semantic_type_id__ = 'data.processing_route'
    action_id: str
    output_stage: str
    output_port: str
    input_ports: tuple[str, ...] = ()
    input_stages: tuple[str, ...] = ()
    effects: tuple[str, ...] = ()
    entrance: str | None = None
    cost: int = 0
    work_kind: str | None = None
    qualification_kinds: tuple[str, ...] = ()

    def __post_init__(self):
        if (not self.action_id or not self.output_port or self.output_stage not in STAGES
                or type(self.cost) is not int or self.cost < 0):
            raise StratboxValueError('processing.requirement_invalid')
        for name in ('input_ports', 'input_stages', 'effects', 'qualification_kinds'):
            object.__setattr__(self, name, _strings(getattr(self, name), limit=100))
        from stratbox.shared.data.qualifications import QUALIFICATION_KINDS
        if set(self.qualification_kinds) - QUALIFICATION_KINDS:
            raise StratboxValueError('processing.requirement_invalid')
        if set(self.input_stages) - STAGES:
            raise StratboxValueError('processing.requirement_invalid')


@dataclass(frozen=True, slots=True)
class ProcessingDecision:
    __semantic_schema__ = 3
    __semantic_type_id__ = 'data.processing_decision'
    key: object
    stage: str
    action: str
    reasons: tuple[str, ...]
    basis_identity: str | None = None
    entrance: object | None = None
    effect_ids: tuple[str, ...] = ()
    restore_via: str | None = None
    output_name: str | None = None
    status: str = 'needs_work'
    accepted_use: object | None = None
    proof_refs: tuple[object, ...] = ()
    prerequisites: tuple[str, ...] = ()
    action_id: str | None = None

    def __post_init__(self):
        if self.action not in {'reuse', 'observe', 'index_catch_up', 'verify', 'acquire', 'inspect', 'identify', 'extract', 'interpret',
                'calculate', 'prepare', 'render', 'pack', 'retain', 'materialize', 'reconcile',
                'qualify', 'revalidate', 'resolve_conflict', 'assess_expectation', 'align', 'blocked',
                'locate', 'decode', 'readable', 'validate', 'release', 'maintain', 'notify', 'receive', 'read'}:
            raise StratboxValueError('processing.action_invalid')
        object.__setattr__(self, 'reasons', _strings(self.reasons))
        object.__setattr__(self, 'effect_ids', _strings(self.effect_ids))
        if self.status not in {'fulfilled', 'needs_work', 'blocked', 'incomplete', 'conflict'}:
            raise StratboxValueError('processing.action_invalid')
        from stratbox.shared.data.state_evidence import AcceptedUseRef, ObjectRef
        from stratbox.shared.data.product_lifecycle.processing import ProductProcessingKey
        if (not isinstance(self.key, (SourceStateKey, ProductProcessingKey)) or self.stage not in STAGES
                or self.accepted_use is not None and not isinstance(self.accepted_use, AcceptedUseRef)
                or len(self.proof_refs) > 100 or any(not isinstance(value, ObjectRef) for value in self.proof_refs)
                or self.action_id is not None and (not isinstance(self.action_id, str) or not self.action_id.startswith('command.'))
                or self.status == 'fulfilled' and (self.action != 'reuse' or self.accepted_use is None)):
            raise StratboxValueError('processing.action_invalid')
        object.__setattr__(self, 'proof_refs', tuple(self.proof_refs))
        object.__setattr__(self, 'prerequisites', _strings(self.prerequisites, limit=100))


@dataclass(frozen=True, slots=True)
class ProcessingAssessment:
    __semantic_schema__ = 2
    __semantic_type_id__ = 'data.processing_assessment'
    goal_identity: str
    evaluation_time: datetime
    decisions: tuple[ProcessingDecision, ...]
    checkpoint: object

    def __post_init__(self):
        object.__setattr__(self, 'evaluation_time', utc_instant(self.evaluation_time))
        object.__setattr__(self, 'decisions', tuple(self.decisions))
        from stratbox.shared.data.cuts import KnowledgeCut
        if (not isinstance(self.goal_identity, str) or not self.goal_identity or len(self.decisions) > 100
                or any(not isinstance(value, ProcessingDecision) for value in self.decisions)
                or not isinstance(self.checkpoint, (StateProjectionCheckpoint, KnowledgeCut))):
            raise StratboxValueError('processing.goal_invalid')

    @property
    def no_work(self):
        return bool(self.decisions) and all(v.action == 'reuse' and v.status == 'fulfilled' for v in self.decisions)

    @property
    def identity(self):
        return fingerprint(self)
