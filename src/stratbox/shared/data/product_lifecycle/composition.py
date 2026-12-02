"""Immutable candidate, exact content binding and edition value contracts."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime

from stratbox.shared.data.expectations import CoverageEvaluation, MemberKey, evaluate_coverage
from stratbox.shared.data.lifecycle import KnowledgeCut
from stratbox.shared.data.materials.carriers import ImmutableMaterialRef
from stratbox.shared.data.processing.basis import BasisManifest
from stratbox.shared.data.qualifications import (
    QUALIFICATION_OUTCOMES, QualificationClaim, QualificationFinding,
)
from stratbox.shared.data.state_evidence import AcceptedUseRef, ObjectRef
from stratbox.shared.errors import StratboxValueError
from stratbox.shared.identity import ByteIdentity
from ._validation import Identity, boolean, text, texts, utc, values
from .definitions import ProductDefinitionRef, ProductRequirements, ProductScope


@dataclass(frozen=True, slots=True)
class ArtifactBinding(Identity):
    """Current logical representation bound to possibly reused physical bytes.

    The historical retention effect retains its original provenance. A newly
    accepted logical binding must independently prove its representation.
    """
    __semantic_type_id__ = 'data.product_artifact_binding'
    representation: AcceptedUseRef
    reference: ImmutableMaterialRef
    retention_effect_id: str
    profile_identity: str
    byte_identity: ByteIdentity
    proof_ref: ObjectRef | None = None

    def __post_init__(self):
        if (not isinstance(self.representation, AcceptedUseRef)
                or not isinstance(self.reference, ImmutableMaterialRef)
                or not isinstance(self.byte_identity, ByteIdentity)
                or self.reference.identity != self.byte_identity
                or self.reference.guarantee != 'immutable_content'
                or self.reference.effect_id != self.retention_effect_id
                or self.proof_ref is not None and not isinstance(self.proof_ref, ObjectRef)):
            raise StratboxValueError('product.artifact_binding_invalid')
        text(self.retention_effect_id, 'product.artifact_binding_invalid')
        text(self.profile_identity, 'product.artifact_binding_invalid')


@dataclass(frozen=True, slots=True)
class ProductMemberBinding(Identity):
    __semantic_type_id__ = 'data.product_member_binding'
    key: MemberKey
    content: AcceptedUseRef
    representation: AcceptedUseRef | None = None
    artifact: ArtifactBinding | None = None
    proof_refs: tuple[ObjectRef, ...] = ()

    def __post_init__(self):
        if (not isinstance(self.key, MemberKey) or not isinstance(self.content, AcceptedUseRef)
                or self.representation is not None and (not isinstance(self.representation, AcceptedUseRef)
                    or self.representation.stream_id != self.content.stream_id)
                or self.artifact is not None and (not isinstance(self.artifact, ArtifactBinding)
                    or self.artifact.representation != self.representation)):
            raise StratboxValueError('product.member_invalid')
        values(self.proof_refs, ObjectRef, 'product.member_invalid', 100, distinct=True)
        if any(ref.realm not in {None, self.content.stream_id} for ref in self.proof_refs):
            raise StratboxValueError('product.member_invalid')


@dataclass(frozen=True, slots=True)
class ProductManifest(Identity):
    __semantic_type_id__ = 'data.product_manifest'
    definition: ProductDefinitionRef
    scope: ProductScope
    requirements: ProductRequirements
    members: tuple[ProductMemberBinding, ...]
    basis: BasisManifest
    coverage: CoverageEvaluation

    def __post_init__(self):
        if (not isinstance(self.definition, ProductDefinitionRef) or not isinstance(self.scope, ProductScope)
                or not isinstance(self.requirements, ProductRequirements)
                or self.requirements.definition != self.definition or self.requirements.scope != self.scope
                or not isinstance(self.basis, BasisManifest) or not isinstance(self.coverage, CoverageEvaluation)):
            raise StratboxValueError('product.manifest_invalid')
        values(self.members, ProductMemberBinding, 'product.manifest_invalid', self.requirements.limits.max_members)
        if (any(member.key.scope != self.scope.slot.identity for member in self.members)
                or self.scope.knowledge_cut is not None and any(
                    member.content.stream_id != self.scope.knowledge_cut.stream_id for member in self.members)):
            raise StratboxValueError('product.manifest_invalid')
        comparison = evaluate_coverage(self.requirements.expectation,
            tuple(member.key for member in self.members), phase=self.coverage.phase,
            observation_closed=self.coverage.observation_closed, examples_limit=0,
            max_members=self.requirements.limits.max_members)
        if any(getattr(comparison, name) != getattr(self.coverage, name) for name in (
                'scope', 'basis_identity', 'expectation_identity', 'observation_identity', 'counts', 'status')):
            raise StratboxValueError('product.manifest_invalid')
        object.__setattr__(self, 'members', tuple(sorted(self.members,
            key=lambda member: (member.key.identity, member.identity))))

    @property
    def slot(self):
        return self.scope.slot


@dataclass(frozen=True, slots=True)
class ProductCandidate(Identity):
    __semantic_type_id__ = 'data.product_candidate'
    manifest: ProductManifest
    observation_closed: bool = True

    def __post_init__(self):
        if not isinstance(self.manifest, ProductManifest):
            raise StratboxValueError('product.candidate_invalid')
        boolean(self.observation_closed, 'product.candidate_invalid')
        if self.manifest.coverage.observation_closed != self.observation_closed:
            raise StratboxValueError('product.candidate_invalid')

    @property
    def coverage(self):
        return self.manifest.coverage

    @property
    def slot(self):
        return self.manifest.slot


@dataclass(frozen=True, slots=True)
class ProductAssessment(Identity):
    """Specialized assessment; canonical occurrence confers its authority."""
    __semantic_type_id__ = 'data.product_assessment'
    candidate: AcceptedUseRef
    policy_identity: str
    coverage: CoverageEvaluation
    outcome: str
    knowledge_cut: KnowledgeCut
    findings: tuple[QualificationFinding, ...] = ()
    claims: tuple[QualificationClaim, ...] = ()
    permitted_assumptions: tuple[str, ...] = ()
    complete: bool = True

    def __post_init__(self):
        if (not isinstance(self.candidate, AcceptedUseRef) or not isinstance(self.coverage, CoverageEvaluation)
                or self.outcome not in QUALIFICATION_OUTCOMES or not isinstance(self.knowledge_cut, KnowledgeCut)
                or self.candidate.stream_id != self.knowledge_cut.stream_id):
            raise StratboxValueError('product.assessment_invalid')
        text(self.policy_identity, 'product.assessment_invalid')
        values(self.findings, QualificationFinding, 'product.assessment_invalid', 1000)
        values(self.claims, QualificationClaim, 'product.assessment_invalid', 1000, distinct=True)
        texts(self.permitted_assumptions, 'product.assessment_invalid', 100)
        boolean(self.complete, 'product.assessment_invalid')
        if (self.outcome in {'pass', 'conditional'} and not self.complete
                or self.outcome == 'pass' and self.permitted_assumptions
                or self.outcome == 'conditional' and not self.permitted_assumptions
                or any(claim.subject.accepted_use != self.candidate for claim in self.claims)):
            raise StratboxValueError('product.assessment_invalid')

    @property
    def eligible(self):
        return self.complete and self.outcome in {'pass', 'conditional'}


@dataclass(frozen=True, slots=True)
class ProductEdition(Identity):
    """Immutable value sealed by an Action and accepted in the existing ledger.

    Publication state is deliberately absent. The accepted occurrence supplied
    by the ledger, rather than this value's digest, identifies an edition use.
    """
    __semantic_type_id__ = 'data.product_edition'
    manifest: ProductManifest
    candidate: AcceptedUseRef
    assessment: AcceptedUseRef
    qualification: ProductAssessment
    created_at: datetime

    def __post_init__(self):
        if (not isinstance(self.manifest, ProductManifest)
                or not isinstance(self.candidate, AcceptedUseRef)
                or not isinstance(self.assessment, AcceptedUseRef)
                or self.candidate.stream_id != self.assessment.stream_id
                or not isinstance(self.qualification, ProductAssessment)
                or self.qualification.candidate != self.candidate
                or self.qualification.coverage != self.manifest.coverage
                or self.qualification.policy_identity != self.manifest.requirements.policy.identity
                or not self.qualification.eligible):
            raise StratboxValueError('product.edition_invalid')
        object.__setattr__(self, 'created_at', utc(self.created_at, 'product.edition_invalid'))

    @property
    def slot(self):
        return self.manifest.slot

    @property
    def manifest_identity(self):
        return self.manifest.identity
