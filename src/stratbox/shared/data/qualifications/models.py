"""Scoped candidate claims; canonical commitment supplies accepted authority.

A claim describes a competent check and its exact subject. Constructing a claim
never establishes authority. A consumer must resolve its accepted occurrence,
producer contract, immutable proof and selected rule through the admitted ledger.
"""
from __future__ import annotations

from dataclasses import dataclass

from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.data.state_evidence import AcceptedUseRef, ObjectRef
from stratbox.shared.errors import StratboxValueError

QUALIFICATION_KINDS = frozenset({
    'physical_identity', 'format', 'source_attribution', 'compatible_layout',
    'valid_observations', 'expected_coverage', 'coverage_evaluated', 'integrated_mapping',
    'semantic_comparability', 'calculation_applicability', 'historical_selection',
    'reference_competence', 'scientific_derivation', 'artifact_representation',
    'product_member_binding', 'product_composition', 'product_content_suitability',
    'product_representation_binding', 'product_publication_eligibility',
})
QUALIFICATION_OUTCOMES = frozenset({'pass', 'fail', 'conditional', 'unknown', 'conflicted'})


def _text(value, *, maximum=4096):
    return isinstance(value, str) and 0 < len(value) <= maximum


def _tokens(values, *, limit=10000):
    if not isinstance(values, (tuple, list, set, frozenset)) or len(values) > limit:
        raise StratboxValueError('qualification.tokens_invalid')
    unordered = isinstance(values, (set, frozenset))
    values = tuple(values)
    if len(values) > limit or any(not _text(value) for value in values) or len(set(values)) != len(values):
        raise StratboxValueError('qualification.tokens_invalid')
    return tuple(sorted(values)) if unordered else values


@dataclass(frozen=True, slots=True)
class ScopeRef:
    __semantic_type_id__ = 'data.qualification_scope'
    kind: str
    key: str
    members: tuple[str, ...] = ()

    def __post_init__(self):
        if not _text(self.kind, maximum=80) or not _text(self.key):
            raise StratboxValueError('qualification.scope_invalid')
        object.__setattr__(self, 'members', tuple(sorted(_tokens(self.members, limit=100000))))

    @property
    def identity(self):
        return fingerprint(self)

    def contains(self, other):
        """Containment is explicit; an empty member list means its exact key."""
        return (isinstance(other, ScopeRef) and self.kind == other.kind and self.key == other.key
                and (self.members == other.members or bool(self.members) and bool(other.members)
                     and set(other.members) <= set(self.members)))

    def overlap_status(self, other):
        if not isinstance(other, ScopeRef) or self.kind != other.kind or self.key != other.key:
            return 'disjoint'
        if self.members == other.members:
            return 'same'
        if not self.members or not other.members:
            return 'unknown'
        return 'overlap' if set(self.members) & set(other.members) else 'disjoint'

    def overlaps(self, other):
        """Possible overlap; an unenumerated keyed scope is never disjoint."""
        return self.overlap_status(other) != 'disjoint'


@dataclass(frozen=True, slots=True)
class RuleRef:
    __semantic_type_id__ = 'data.qualification_rule_ref'
    rule_id: str
    identity: str

    def __post_init__(self):
        if not _text(self.rule_id) or not _text(self.identity):
            raise StratboxValueError('qualification.rule_ref_invalid')


@dataclass(frozen=True, slots=True)
class RuleDefinition:
    __semantic_type_id__ = 'data.qualification_rule_definition'
    ref: RuleRef
    kind: str
    scope: ScopeRef
    producer_ids: tuple[str, ...]
    proof_kinds: tuple[str, ...]

    def __post_init__(self):
        if not isinstance(self.ref, RuleRef) or self.kind not in QUALIFICATION_KINDS or not isinstance(self.scope, ScopeRef):
            raise StratboxValueError('qualification.rule_invalid')
        for name in ('producer_ids', 'proof_kinds'):
            values = _tokens(getattr(self, name), limit=1000)
            if not values:
                raise StratboxValueError('qualification.rule_competence_required')
            object.__setattr__(self, name, values)

    def permits(self, claim, producer_id):
        return (isinstance(claim, QualificationClaim) and claim.rule == self.ref
                and claim.kind == self.kind and self.scope.contains(claim.scope)
                and producer_id in self.producer_ids and claim.proof_ref is not None
                and claim.proof_ref.kind in self.proof_kinds)


@dataclass(frozen=True, slots=True)
class QualificationSubject:
    __semantic_type_id__ = 'data.qualification_subject'
    value_identity: str | None = None
    accepted_use: AcceptedUseRef | None = None
    pending_member: str | None = None
    session_id: str | None = None

    def __post_init__(self):
        if (self.value_identity is not None and not _text(self.value_identity)
                or self.pending_member is None and self.value_identity is None
                or sum(value is not None for value in (self.accepted_use, self.pending_member, self.session_id)) != 1
                or self.accepted_use is not None and (not isinstance(self.accepted_use, AcceptedUseRef)
                    or self.accepted_use.value_identity != self.value_identity)
                or self.pending_member is not None and not _text(self.pending_member)
                or self.session_id is not None and not _text(self.session_id)):
            raise StratboxValueError('qualification.subject_binding_invalid')

    def bind(self, accepted_use):
        if self.pending_member is None or not isinstance(accepted_use, AcceptedUseRef) or self.value_identity is not None and accepted_use.value_identity != self.value_identity:
            raise StratboxValueError('qualification.subject_commit_invalid')
        return QualificationSubject(accepted_use.value_identity, accepted_use=accepted_use)


@dataclass(frozen=True, slots=True)
class QualificationClaim:
    __semantic_type_id__ = 'data.qualification_claim'
    kind: str
    subject: QualificationSubject
    scope: ScopeRef
    rule: RuleRef
    basis_identity: str
    outcome: str
    proof_ref: ObjectRef | None
    assumptions: tuple[str, ...] = ()

    def __post_init__(self):
        assumptions = _tokens(self.assumptions, limit=100)
        if (self.kind not in QUALIFICATION_KINDS or not isinstance(self.subject, QualificationSubject)
                or not isinstance(self.scope, ScopeRef) or not isinstance(self.rule, RuleRef)
                or not _text(self.basis_identity) or self.outcome not in QUALIFICATION_OUTCOMES
                or self.proof_ref is not None and not isinstance(self.proof_ref, ObjectRef)
                or self.outcome in {'pass', 'conditional'} and self.proof_ref is None
                or (self.outcome == 'conditional') != bool(assumptions)):
            raise StratboxValueError('qualification.claim_invalid')
        object.__setattr__(self, 'assumptions', assumptions)

    @property
    def identity(self):
        return fingerprint(self)


@dataclass(frozen=True, slots=True)
class QualificationRequirement:
    __semantic_type_id__ = 'data.qualification_requirement'
    kind: str
    scope: ScopeRef
    rule: RuleRef | None = None
    allowed_outcomes: tuple[str, ...] = ('pass',)
    permitted_assumptions: tuple[str, ...] = ()

    def __post_init__(self):
        outcomes = _tokens(self.allowed_outcomes, limit=5)
        assumptions = _tokens(self.permitted_assumptions, limit=100)
        if (self.kind not in QUALIFICATION_KINDS or not isinstance(self.scope, ScopeRef)
                or self.rule is not None and not isinstance(self.rule, RuleRef)
                or not outcomes or set(outcomes) - QUALIFICATION_OUTCOMES
                or bool(assumptions) and 'conditional' not in outcomes):
            raise StratboxValueError('qualification.requirement_invalid')
        object.__setattr__(self, 'allowed_outcomes', outcomes)
        object.__setattr__(self, 'permitted_assumptions', assumptions)

    def matches(self, claim):
        """Semantic match only; callers still verify exact accepted authority."""
        return (isinstance(claim, QualificationClaim) and claim.kind == self.kind
                and claim.scope.contains(self.scope) and (self.rule is None or claim.rule == self.rule)
                and claim.outcome in self.allowed_outcomes
                and set(claim.assumptions) <= set(self.permitted_assumptions))


@dataclass(frozen=True, slots=True)
class QualificationFinding:
    __semantic_type_id__ = 'data.qualification_finding'
    dimension: str
    outcome: str
    code: str

    def __post_init__(self):
        if not _text(self.dimension, maximum=80) or self.outcome not in QUALIFICATION_OUTCOMES or not _text(self.code):
            raise StratboxValueError('qualification.finding_invalid')


@dataclass(frozen=True, slots=True)
class QualificationAssessment:
    __semantic_type_id__ = 'data.qualification_assessment'
    method: str
    scope: ScopeRef
    operand_identities: tuple[str, ...]
    outcome: str
    findings: tuple[QualificationFinding, ...] = ()
    assumptions: tuple[str, ...] = ()

    def __post_init__(self):
        if (not _text(self.method) or not isinstance(self.scope, ScopeRef) or self.outcome not in QUALIFICATION_OUTCOMES
                or not isinstance(self.operand_identities, tuple) or not self.operand_identities
                or len(self.operand_identities) > 10000 or any(not _text(value) for value in self.operand_identities)
                or not isinstance(self.findings, tuple) or len(self.findings) > 1000
                or any(not isinstance(value, QualificationFinding) for value in self.findings)):
            raise StratboxValueError('qualification.assessment_invalid')
        object.__setattr__(self, 'assumptions', _tokens(self.assumptions, limit=100))
        if self.outcome == 'conditional' and not self.assumptions or self.outcome == 'pass' and self.assumptions:
            raise StratboxValueError('qualification.assessment_assumptions_invalid')

    @property
    def identity(self):
        return fingerprint(self)

    @property
    def applicable(self):
        return self.outcome == 'pass'
