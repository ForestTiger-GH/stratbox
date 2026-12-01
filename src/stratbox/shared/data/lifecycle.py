"""Finite lifecycle requests and decisions over exact canonical occurrences."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone

from stratbox.shared.data.state_evidence import AcceptedUseRef, ObjectRef
from stratbox.shared.errors import StratboxValueError


def _text(value, maximum=512):
    return isinstance(value, str) and 0 < len(value) <= maximum


def _limit(value, maximum=100000):
    return type(value) is int and 0 < value <= maximum


def _time(value):
    return isinstance(value, datetime) and value.tzinfo is not None and value.utcoffset() is not None


def _scope(value):
    from stratbox.shared.data.qualifications import ScopeRef
    return isinstance(value, ScopeRef)


def _strings(values, limit=10000):
    return isinstance(values, tuple) and len(values)<=limit and all(_text(value,4096) for value in values)


def _page(cut,cursor,scanned,bytes_used):
    return (isinstance(cut,KnowledgeCut) and (cursor is None or _text(cursor,65536))
        and type(scanned) is int and 0<=scanned<=100000
        and type(bytes_used) is int and 0<=bytes_used<=1024**3)


@dataclass(frozen=True, slots=True)
class KnowledgeCut:
    __semantic_type_id__ = 'data.knowledge_cut'
    stream_id: str
    sequence: int
    generation: int
    retained_floor: int = 0

    def __post_init__(self):
        if (not _text(self.stream_id) or any(type(v) is not int or v < 0 for v in
                (self.sequence, self.generation, self.retained_floor)) or self.retained_floor > self.sequence):
            raise StratboxValueError('evidence.query_invalid')


@dataclass(frozen=True, slots=True)
class BasisQuery:
    __semantic_type_id__ = 'data.basis_query'
    subject_key: object | None = None
    accepted_use: AcceptedUseRef | None = None
    exact_identity: str | None = None
    scope: object | None = None
    cut: KnowledgeCut | None = None
    limit: int = 100
    scan_limit: int = 1000
    max_bytes: int = 1024**2
    cursor: str | None = None

    def __post_init__(self):
        from stratbox.shared.data.processing.basis import BasisKey
        from stratbox.shared.data.qualifications import ScopeRef
        if (self.subject_key is not None and not isinstance(self.subject_key, BasisKey)
                or self.accepted_use is not None and not isinstance(self.accepted_use, AcceptedUseRef)
                or self.subject_key is None and self.accepted_use is None
                or self.exact_identity is not None and not _text(self.exact_identity)
                or self.scope is not None and not isinstance(self.scope, ScopeRef)
                or self.cut is not None and not isinstance(self.cut, KnowledgeCut)
                or not _limit(self.limit, 10000) or not _limit(self.scan_limit)
                or not _limit(self.max_bytes, 1024**3)
                or self.cursor is not None and not _text(self.cursor, 16384)):
            raise StratboxValueError('evidence.query_invalid')


@dataclass(frozen=True, slots=True)
class BasisUseRecord:
    __semantic_type_id__ = 'data.basis_use_record'
    accepted_use: AcceptedUseRef
    use: object
    sequence: int
    ordinal: int

    def __post_init__(self):
        from stratbox.shared.data.processing.basis import BasisUse
        if (not isinstance(self.accepted_use,AcceptedUseRef) or not isinstance(self.use,BasisUse)
                or type(self.sequence) is not int or self.sequence<1
                or type(self.ordinal) is not int or not 0<=self.ordinal<10000):
            raise StratboxValueError('evidence.query_invalid')


@dataclass(frozen=True, slots=True)
class BasisPage:
    __semantic_type_id__ = 'data.basis_page'
    records: tuple[BasisUseRecord, ...]
    knowledge_cut: KnowledgeCut
    cursor: str | None
    scanned: int
    bytes_used: int

    def __post_init__(self):
        if (not isinstance(self.records,tuple) or len(self.records)>10000
                or any(not isinstance(record,BasisUseRecord) for record in self.records)
                or not _page(self.knowledge_cut,self.cursor,self.scanned,self.bytes_used)
                or self.scanned<len(self.records)
                or any(record.accepted_use.stream_id!=self.knowledge_cut.stream_id
                    or record.sequence>self.knowledge_cut.sequence for record in self.records)):
            raise StratboxValueError('evidence.query_invalid')

    @property
    def complete(self):
        return self.cursor is None


@dataclass(frozen=True, slots=True)
class ChangeObservation:
    __semantic_type_id__ = 'data.change_observation'
    change_id: str
    kind: str
    subject_key: object
    scope: object
    previous_identity: str | None
    candidate_identity: str | None
    evidence: AcceptedUseRef
    observed_at: datetime
    rule_identity: str
    effective_at: datetime | None = None
    replacement: AcceptedUseRef | None = None
    previous_evidence: AcceptedUseRef | None = None

    def __post_init__(self):
        from stratbox.shared.data.processing.basis import BasisKey
        from stratbox.shared.data.qualifications import ScopeRef
        if (not _text(self.change_id) or self.kind not in {
                'source_revision_observed', 'source_membership_changed', 'source_unavailable',
                'calendar_rule_changed', 'method_changed', 'semantic_rule_changed', 'reference_changed',
                'qualification_disputed', 'qualification_invalidated', 'representation_changed',
                'initial_observation', 'unchanged', 'result_superseded'}
                or not isinstance(self.subject_key, BasisKey) or not isinstance(self.scope, ScopeRef)
                or self.previous_identity is not None and not _text(self.previous_identity)
                or self.candidate_identity is not None and not _text(self.candidate_identity)
                or not isinstance(self.evidence, AcceptedUseRef) or not _time(self.observed_at)
                or not _text(self.rule_identity) or self.effective_at is not None and not _time(self.effective_at)
                or self.replacement is not None and not isinstance(self.replacement, AcceptedUseRef)
                or self.previous_evidence is not None and (not isinstance(self.previous_evidence, AcceptedUseRef)
                    or self.previous_evidence.stream_id != self.evidence.stream_id)):
            raise StratboxValueError('evidence.query_invalid')
        if self.kind in {'source_revision_observed', 'calendar_rule_changed', 'method_changed',
                'semantic_rule_changed', 'reference_changed', 'representation_changed'} and (
                self.previous_identity is None or self.candidate_identity is None
                or self.previous_identity == self.candidate_identity):
            raise StratboxValueError('evidence.query_invalid')
        if self.kind == 'unchanged' and (self.previous_identity is None
                or self.previous_identity != self.candidate_identity):
            raise StratboxValueError('evidence.query_invalid')
        if self.kind == 'result_superseded' and (self.previous_evidence is None
                or self.replacement != self.evidence or self.previous_evidence == self.evidence
                or self.previous_evidence.accepted_value_id == self.evidence.accepted_value_id
                or self.subject_key.kind != 'data' or self.subject_key.key != self.previous_evidence.accepted_value_id
                or self.previous_identity != self.previous_evidence.value_identity
                or self.candidate_identity != self.evidence.value_identity or self.effective_at is not None):
            raise StratboxValueError('evidence.query_invalid')
        object.__setattr__(self, 'observed_at', self.observed_at.astimezone(timezone.utc))
        if self.effective_at is not None:
            object.__setattr__(self, 'effective_at', self.effective_at.astimezone(timezone.utc))


@dataclass(frozen=True, slots=True)
class ChangeQuery:
    __semantic_type_id__ = 'data.change_query'
    subject_key: object
    cut: KnowledgeCut | None = None
    after: int = 0
    limit: int = 100
    scan_limit: int = 1000
    max_bytes: int = 1024**2
    cursor: str | None = None

    def __post_init__(self):
        from stratbox.shared.data.processing.basis import BasisKey
        if (not isinstance(self.subject_key, BasisKey) or self.cut is not None and not isinstance(self.cut, KnowledgeCut)
                or type(self.after) is not int or self.after < 0 or not _limit(self.limit, 10000)
                or not _limit(self.scan_limit) or not _limit(self.max_bytes, 1024**3)
                or self.cursor is not None and not _text(self.cursor, 16384)):
            raise StratboxValueError('evidence.query_invalid')


@dataclass(frozen=True, slots=True)
class ChangeRecord:
    __semantic_type_id__ = 'data.change_record'
    change: ChangeObservation
    sequence: int
    proof_ref: ObjectRef

    def __post_init__(self):
        if (not isinstance(self.change,ChangeObservation) or type(self.sequence) is not int or self.sequence<1
                or not isinstance(self.proof_ref,ObjectRef) or self.proof_ref.kind!='lifecycle.change'
                or self.proof_ref.realm!=self.change.evidence.stream_id):
            raise StratboxValueError('evidence.query_invalid')


@dataclass(frozen=True, slots=True)
class ChangePage:
    __semantic_type_id__ = 'data.change_page'
    records: tuple[ChangeRecord, ...]
    knowledge_cut: KnowledgeCut
    cursor: str | None
    scanned: int
    bytes_used: int

    def __post_init__(self):
        if (not isinstance(self.records,tuple) or len(self.records)>10000
                or any(not isinstance(record,ChangeRecord) for record in self.records)
                or not _page(self.knowledge_cut,self.cursor,self.scanned,self.bytes_used)
                or self.scanned<len(self.records) or any(record.sequence>self.knowledge_cut.sequence
                    or record.change.evidence.stream_id!=self.knowledge_cut.stream_id for record in self.records)):
            raise StratboxValueError('evidence.query_invalid')

    @property
    def complete(self):
        return self.cursor is None


@dataclass(frozen=True, slots=True)
class CurrentnessRequest:
    __semantic_type_id__ = 'data.currentness_request'
    accepted_use: AcceptedUseRef
    scope: object
    knowledge_cut: KnowledgeCut
    evaluated_at: datetime
    policy: str = 'latest'
    required_basis: tuple = ()
    max_scan: int = 10000
    max_bytes: int = 4*1024**2
    permitted_assumptions: tuple[str, ...] = ()
    qualification_only: bool = False
    required_qualifications: tuple = ()

    def __post_init__(self):
        from stratbox.shared.data.processing.basis import BasisUse
        from stratbox.shared.data.qualifications import ScopeRef, QualificationRequirement
        if (not isinstance(self.accepted_use, AcceptedUseRef) or not isinstance(self.scope, ScopeRef)
                or not isinstance(self.knowledge_cut, KnowledgeCut) or not _time(self.evaluated_at)
                or self.policy not in {'latest', 'pinned', 'as_of'} or not isinstance(self.required_basis, tuple)
                or len(self.required_basis) > 10000 or any(not isinstance(use, BasisUse) for use in self.required_basis)
                or not isinstance(self.required_qualifications,tuple) or len(self.required_qualifications)>100
                or any(not isinstance(item,QualificationRequirement) for item in self.required_qualifications)
                or type(self.qualification_only) is not bool or not _strings(self.permitted_assumptions,100)
                or not _limit(self.max_scan) or not _limit(self.max_bytes, 1024**3)):
            raise StratboxValueError('evidence.query_invalid')
        object.__setattr__(self, 'evaluated_at', self.evaluated_at.astimezone(timezone.utc))


@dataclass(frozen=True, slots=True)
class CurrentnessAssessment:
    __semantic_type_id__ = 'data.currentness_assessment'
    accepted_use: AcceptedUseRef
    status: str
    knowledge_cut: KnowledgeCut
    evaluated_at: datetime
    scope: object
    policy: str
    reasons: tuple[str, ...] = ()
    changes: tuple[str, ...] = ()
    complete: bool = False
    scanned: int = 0
    bytes_used: int = 0
    assumptions: tuple[str, ...] = ()
    qualification_only: bool = False
    successor: AcceptedUseRef | None = None

    def __post_init__(self):
        if (type(self.qualification_only) is not bool or type(self.bytes_used) is not int or not 0<=self.bytes_used<=1024**3
                or not isinstance(self.accepted_use,AcceptedUseRef) or not isinstance(self.knowledge_cut,KnowledgeCut)
                or self.accepted_use.stream_id!=self.knowledge_cut.stream_id or not _time(self.evaluated_at)
                or not _scope(self.scope) or self.policy not in {'latest','pinned','as_of'}
                or not _strings(self.assumptions,100) or not _strings(self.reasons,1000) or not _strings(self.changes)
                or type(self.complete) is not bool or type(self.scanned) is not int or not 0<=self.scanned<=100000
                or self.status not in {'current','historical','stale','superseded','disputed','invalidated','unknown'}
                or self.status=='current' and not self.complete
                or self.status=='superseded' and (self.successor is None or not self.complete)
                or self.successor is not None and (not isinstance(self.successor,AcceptedUseRef)
                    or self.successor.stream_id!=self.accepted_use.stream_id or self.successor==self.accepted_use
                    or self.successor.accepted_value_id==self.accepted_use.accepted_value_id
                    or self.status!='superseded' or not self.complete or self.policy!='latest'
                    or self.qualification_only)):
            raise StratboxValueError('evidence.query_invalid')
        object.__setattr__(self,'evaluated_at',self.evaluated_at.astimezone(timezone.utc))


@dataclass(frozen=True, slots=True)
class ImpactRequest:
    __semantic_type_id__ = 'data.impact_request'
    change_id: str
    knowledge_cut: KnowledgeCut
    max_nodes: int = 1000
    max_edges: int = 10000
    max_depth: int = 100
    max_bytes: int = 4*1024**2
    cursor: str | None = None

    def __post_init__(self):
        if (not _text(self.change_id) or not isinstance(self.knowledge_cut, KnowledgeCut)
                or not _limit(self.max_nodes, 10000) or not _limit(self.max_edges, 100000)
                or not _limit(self.max_depth, 1000) or not _limit(self.max_bytes, 1024**3)
                or self.cursor is not None and not _text(self.cursor, 65536)):
            raise StratboxValueError('evidence.query_invalid')


@dataclass(frozen=True, slots=True)
class ImpactMember:
    __semantic_type_id__ = 'data.impact_member'
    accepted_use: AcceptedUseRef
    category: str
    depth: int
    reason: str

    def __post_init__(self):
        if (not isinstance(self.accepted_use,AcceptedUseRef) or self.category not in {
                'unaffected_proven','potentially_affected','affected','invalidated_scope','unknown'}
                or type(self.depth) is not int or not 0<=self.depth<=1000 or not _text(self.reason,4096)):
            raise StratboxValueError('evidence.query_invalid')


@dataclass(frozen=True, slots=True)
class ImpactAssessment:
    __semantic_type_id__ = 'data.impact_assessment'
    change_id: str
    knowledge_cut: KnowledgeCut
    affected: tuple[ImpactMember, ...]
    complete: bool
    cursor: str | None
    scanned: int
    reason: str = ''
    bytes_used: int = 0

    def __post_init__(self):
        if (type(self.bytes_used) is not int or not 0<=self.bytes_used<=1024**3
                or not _text(self.change_id) or not isinstance(self.knowledge_cut,KnowledgeCut)
                or not isinstance(self.affected,tuple) or len(self.affected)>10000
                or any(not isinstance(member,ImpactMember) or member.accepted_use.stream_id!=self.knowledge_cut.stream_id
                    for member in self.affected) or len({member.accepted_use for member in self.affected})!=len(self.affected)
                or type(self.complete) is not bool or self.complete and self.cursor is not None
                or self.cursor is not None and not _text(self.cursor,65536)
                or type(self.scanned) is not int or not 0<=self.scanned<=100000
                or not isinstance(self.reason,str) or len(self.reason)>4096):
            raise StratboxValueError('evidence.query_invalid')


@dataclass(frozen=True, slots=True)
class QualificationPage:
    __semantic_type_id__ = 'data.qualification_page'
    accepted_use: AcceptedUseRef
    claims: tuple
    knowledge_cut: KnowledgeCut
    cursor: str | None
    scanned: int
    bytes_used: int

    def __post_init__(self):
        from stratbox.shared.data.qualifications import QualificationClaim
        if (not isinstance(self.accepted_use,AcceptedUseRef) or not isinstance(self.claims,tuple)
                or len(self.claims)>10000 or any(not isinstance(claim,QualificationClaim)
                    or claim.subject.accepted_use!=self.accepted_use for claim in self.claims)
                or not _page(self.knowledge_cut,self.cursor,self.scanned,self.bytes_used)
                or self.accepted_use.stream_id!=self.knowledge_cut.stream_id or self.scanned<len(self.claims)):
            raise StratboxValueError('evidence.query_invalid')

    @property
    def complete(self):
        return self.cursor is None
