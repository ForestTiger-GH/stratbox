"""Finite delivery intents, physical outcomes and availability observations."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime

from stratbox.shared.data.expectations import ExpectationSet, MemberKey
from stratbox.shared.data.lifecycle import KnowledgeCut
from stratbox.shared.data.materials.carriers import ImmutableMaterialRef
from stratbox.shared.data.state_evidence import AcceptedUseRef, ObjectRef
from stratbox.shared.errors import StratboxValueError
from stratbox.shared.identity import ByteIdentity
from ._validation import Identity, boolean, limit, text, utc, values
from .composition import ArtifactBinding
from .publication import PublicationToken


@dataclass(frozen=True, slots=True)
class DeliveryMember(Identity):
    __semantic_type_id__ = 'data.product_delivery_member'
    key: MemberKey
    artifact: ArtifactBinding
    destination: str
    destination_provider_scope: str
    expected_identity: ByteIdentity | None = None

    def __post_init__(self):
        if (not isinstance(self.key, MemberKey) or not isinstance(self.artifact, ArtifactBinding)
                or self.expected_identity is not None and not isinstance(self.expected_identity, ByteIdentity)):
            raise StratboxValueError('product.delivery_invalid')
        text(self.destination, 'product.delivery_invalid')
        text(self.destination_provider_scope, 'product.delivery_invalid')


@dataclass(frozen=True, slots=True)
class DeliveryIntent(Identity):
    __semantic_type_id__ = 'data.product_delivery_intent'
    delivery_id: str
    edition: AcceptedUseRef
    expectation: ExpectationSet
    members: tuple[DeliveryMember, ...]
    provider_scope: str
    destination_key: str
    policy: str = 'create_only'
    marker_destination: str | None = None
    marker_provider_scope: str | None = None
    purpose: str = 'current'
    expected: PublicationToken | None = None
    prior_delivery_id: str | None = None
    evaluated_at: datetime | None = None
    knowledge_cut: KnowledgeCut | None = None
    max_bytes: int = 64 * 1024**2
    allow_partial: bool = False

    def __post_init__(self):
        for value in (self.delivery_id, self.provider_scope, self.destination_key):
            text(value, 'product.delivery_invalid')
        if (not isinstance(self.edition, AcceptedUseRef) or not isinstance(self.expectation, ExpectationSet)
                or not self.expectation.closed or self.policy not in {'create_only', 'replace_if_matches'}
                or self.purpose not in {'current', 'historical', 'correction'}
                or self.expected is not None and (not isinstance(self.expected, PublicationToken)
                    or self.expected.stream_id != self.edition.stream_id)
                or self.purpose == 'current' and (self.expected is None or self.expected.current != self.edition)
                or self.knowledge_cut is not None and (not isinstance(self.knowledge_cut, KnowledgeCut)
                    or self.knowledge_cut.stream_id != self.edition.stream_id)):
            raise StratboxValueError('product.delivery_invalid')
        values(self.members, DeliveryMember, 'product.delivery_invalid', 10000)
        keys = tuple(member.key for member in self.members)
        expected = (*self.expectation.required, *self.expectation.optional,
                    *(key for group in self.expectation.alternatives for key in group.members))
        if (not self.members or len(set(keys)) != len(keys) or set(keys) != set(expected)
                or len({member.destination for member in self.members}) != len(self.members)
                or any(member.artifact.representation.stream_id != self.edition.stream_id for member in self.members)
                or any(member.key.scope != self.expectation.scope for member in self.members)
                or self.policy == 'create_only' and any(member.expected_identity is not None for member in self.members)
                or self.policy == 'replace_if_matches' and any(member.expected_identity is None for member in self.members)):
            raise StratboxValueError('product.delivery_invalid')
        for value in (self.marker_destination, self.marker_provider_scope, self.prior_delivery_id):
            if value is not None:
                text(value, 'product.delivery_invalid')
        if ((self.marker_destination is None) != (self.marker_provider_scope is None)
                or self.marker_destination in {member.destination for member in self.members}
                or self.purpose == 'correction' and self.prior_delivery_id is None
                or self.prior_delivery_id == self.delivery_id):
            raise StratboxValueError('product.delivery_invalid')
        if self.evaluated_at is not None:
            object.__setattr__(self, 'evaluated_at', utc(self.evaluated_at, 'product.delivery_invalid'))
        limit(self.max_bytes, 'product.delivery_invalid', 1024**3)
        boolean(self.allow_partial, 'product.delivery_invalid')
        object.__setattr__(self, 'members', tuple(sorted(self.members, key=lambda member: member.key.identity)))

    def member_effect_id(self, member: DeliveryMember) -> str:
        from stratbox.shared.data.codecs.identity import fingerprint

        return fingerprint(('product.delivery.member', self.identity, member.key.identity))


@dataclass(frozen=True, slots=True)
class DeliveryMemberOutcome(Identity):
    __semantic_type_id__ = 'data.product_delivery_member_outcome'
    key: MemberKey
    status: str
    effect_id: str | None = None
    receipt_ref: ObjectRef | None = None
    reason: str | None = None

    def __post_init__(self):
        if (not isinstance(self.key, MemberKey)
                or self.status not in {'confirmed', 'unknown', 'rejected', 'not_attempted'}
                or self.status == 'confirmed' and self.effect_id is None
                or self.receipt_ref is not None and not isinstance(self.receipt_ref, ObjectRef)):
            raise StratboxValueError('product.delivery_invalid')
        for value in (self.effect_id, self.reason):
            if value is not None:
                text(value, 'product.delivery_invalid')


@dataclass(frozen=True, slots=True)
class ProductDeliveryReceipt(Identity):
    __semantic_type_id__ = 'data.product_delivery_receipt'
    delivery_identity: str
    delivery_id: str
    edition: AcceptedUseRef
    members: tuple[DeliveryMemberOutcome, ...]
    outcome: str
    provider_scope: str
    verification: str = 'verified_postcondition'
    marker_effect_id: str | None = None

    def __post_init__(self):
        for value in (self.delivery_identity, self.delivery_id, self.provider_scope):
            text(value, 'product.delivery_invalid')
        if (not isinstance(self.edition, AcceptedUseRef)
                or self.outcome not in {'confirmed', 'partial', 'unknown', 'rejected'}
                or self.verification not in {'verified_postcondition', 'unverified'}):
            raise StratboxValueError('product.delivery_invalid')
        values(self.members, DeliveryMemberOutcome, 'product.delivery_invalid', 10000)
        if (len({member.key for member in self.members}) != len(self.members)
                or self.outcome == 'confirmed' and (not self.members
                    or self.verification != 'verified_postcondition')):
            raise StratboxValueError('product.delivery_invalid')
        if self.marker_effect_id is not None:
            text(self.marker_effect_id, 'product.delivery_invalid')
        object.__setattr__(self, 'members', tuple(sorted(self.members, key=lambda member: member.key.identity)))


@dataclass(frozen=True, slots=True)
class ProductDeliveryRecord(Identity):
    __semantic_type_id__ = 'data.product_delivery_record'
    delivery_intent: DeliveryIntent
    receipt: ProductDeliveryReceipt | None
    created_sequence: int
    outcome_sequence: int | None = None

    def __post_init__(self):
        if (not isinstance(self.delivery_intent, DeliveryIntent) or type(self.created_sequence) is not int
                or self.created_sequence < 1
                or self.receipt is not None and (not isinstance(self.receipt, ProductDeliveryReceipt)
                    or self.receipt.delivery_identity != self.delivery_intent.identity
                    or self.receipt.delivery_id != self.delivery_intent.delivery_id
                    or self.receipt.edition != self.delivery_intent.edition
                    or self.receipt.provider_scope != self.delivery_intent.provider_scope)
                or (self.receipt is None) != (self.outcome_sequence is None)
                or self.outcome_sequence is not None and (type(self.outcome_sequence) is not int
                    or self.outcome_sequence < self.created_sequence)):
            raise StratboxValueError('product.delivery_invalid')


@dataclass(frozen=True, slots=True)
class AvailabilityObservation(Identity):
    __semantic_type_id__ = 'data.product_availability_observation'
    target: AcceptedUseRef
    reference: ImmutableMaterialRef
    expected_identity: ByteIdentity
    checked_at: datetime
    status: str
    observed_identity: ByteIdentity | None = None
    evidence_ref: ObjectRef | None = None

    def __post_init__(self):
        if (not isinstance(self.target, AcceptedUseRef) or not isinstance(self.reference, ImmutableMaterialRef)
                or not isinstance(self.expected_identity, ByteIdentity)
                or self.expected_identity != self.reference.identity
                or self.status not in {'available', 'missing', 'changed', 'denied', 'unavailable', 'unknown'}
                or self.observed_identity is not None and not isinstance(self.observed_identity, ByteIdentity)
                or self.status == 'available' and self.observed_identity != self.expected_identity
                or self.status == 'changed' and (self.observed_identity is None
                    or self.observed_identity == self.expected_identity)
                or self.evidence_ref is not None and not isinstance(self.evidence_ref, ObjectRef)):
            raise StratboxValueError('product.availability_invalid')
        object.__setattr__(self, 'checked_at', utc(self.checked_at, 'product.availability_invalid'))
