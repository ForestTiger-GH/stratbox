"""Authored nonempty witnesses for each portable product contract."""
from datetime import datetime, timezone

from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.data.expectations import ExpectationSet, MemberKey, evaluate_coverage
from stratbox.shared.data.lifecycle import (
    CurrentnessAssessment, ImpactAssessment, ImpactMember, ImpactRequest, KnowledgeCut,
)
from stratbox.shared.data.materials.carriers import ImmutableMaterialRef
from stratbox.shared.data.processing.basis import BasisKey, BasisManifest, BasisUse
from stratbox.shared.data.product_lifecycle import (
    ArtifactBinding, AvailabilityObservation, DeliveryIntent, DeliveryMember, DeliveryMemberOutcome,
    EditionRelation, ProductAssessment, ProductAvailabilityRequest, ProductBuildRequest, ProductCandidate,
    ProductContract, ProductCorrectionRequest, ProductCrossMemberRule, ProductDefinitionRef,
    ProductDeliveryPage, ProductDeliveryQuery, ProductDeliveryReceipt, ProductDeliveryRecord,
    ProductEdition, ProductEditionPage, ProductEditionQuery, ProductEditionRecord,
    ProductHistoryPage, ProductHistoryQuery, ProductImpactPage, ProductImpactRequest,
    ProductLimits, ProductManifest, ProductMemberBinding, ProductMemberRule, ProductPublicationIntent,
    ProductProcessingGoal, ProductProcessingKey,
    ProductPublicationPolicy, ProductPublicationReceipt, ProductRequirements, ProductScope, ProductSlotKey,
    ProductUseAssessment, ProductUseRequest, PublicationToken, RepresentationProfile,
)
from stratbox.shared.data.qualifications import (
    QualificationClaim, QualificationFinding, QualificationRequirement, QualificationSubject, RuleRef, ScopeRef,
)
from stratbox.shared.data.state_evidence import AcceptedUseRef, ObjectRef
from stratbox.shared.identity import ByteIdentity

NOW = datetime(2026, 12, 2, 12, tzinfo=timezone.utc)


def product_lifecycle_fixtures():
    stream, product_id = 'product-fixture-stream', 'fixture.report'
    cut = KnowledgeCut(stream, 30, 0)
    source_scope = ScopeRef('source', 'fixture.source', ('2026-11',))
    scope = ProductScope(product_id, 'fixed_scope', (('selection', 'reviewed'),), '2026-11',
        ScopeRef('product', product_id, ('main',)), knowledge_cut=cut, evaluated_at=NOW)
    profile = RepresentationProfile('fixture.csv', 'csv', 'text/csv',
        'stratbox.core.commands.products:product_render', required_metrics=('balance',),
        limitations=('Selected reviewed source observations.',))
    policy = ProductPublicationPolicy(required_profiles=(profile.profile_id,))
    limits = ProductLimits(max_members=10, max_scan=100)
    rule = ProductMemberRule(MemberKey('product_content', product_id, (('role', 'content'),)),
        'content', ('data.source_dataset',), target_ids=('fixture.source',),
        qualifications=(QualificationRequirement('valid_observations', source_scope),),
        representation_profile_id=profile.profile_id, required_metrics=('balance',))
    contract = ProductContract(product_id, '1', 'fixed_scope', (rule,), (profile,), policy,
        required_roles=('content',), allowed_axes=('selection',), required_axes=('selection',),
        limits=limits, limitations=('The selected scope does not establish a publisher-wide universe.',))
    requirements = contract.requirements(scope, 'fixture-snapshot')
    content = AcceptedUseRef(stream, 'accepted-content', 'content-identity')
    representation = AcceptedUseRef(stream, 'accepted-representation', 'representation-identity')
    identity = ByteIdentity.of(b'metric,value\nbalance,12\n')
    physical = ImmutableMaterialRef('objects/representation.csv', identity, provider_scope='fixture-store',
        accepted_value_id='original-retention', effect_id='retention-effect')
    proof = ObjectRef('product.binding', 1, 'a' * 64, 128, stream)
    artifact = ArtifactBinding(representation, physical, physical.effect_id, profile.identity, identity, proof)
    member = ProductMemberBinding(requirements.member_rules[0].key, content, representation, artifact, (proof,))
    coverage = evaluate_coverage(requirements.expectation, (member.key,), phase='composed', observation_closed=True)
    basis = BasisManifest((BasisUse('data', BasisKey('data', content.accepted_value_id), content.value_identity,
        'content', source_scope, accepted_use=content),))
    manifest = ProductManifest(requirements.definition, scope, requirements, (member,), basis, coverage)
    candidate = ProductCandidate(manifest)
    accepted_candidate = AcceptedUseRef(stream, 'accepted-candidate', fingerprint(candidate))
    claim = QualificationClaim('product_publication_eligibility',
        QualificationSubject(accepted_candidate.value_identity, accepted_use=accepted_candidate),
        ScopeRef('product_slot', scope.slot.identity), RuleRef('fixture.eligibility', 'rule-identity'),
        basis.identity, 'pass', proof)
    assessment = ProductAssessment(accepted_candidate, policy.identity, coverage, 'pass', cut,
        findings=(QualificationFinding('composition', 'pass', 'fixture.complete'),), claims=(claim,))
    accepted_assessment = AcceptedUseRef(stream, 'accepted-assessment', fingerprint(assessment))
    edition = ProductEdition(manifest, accepted_candidate, accepted_assessment, assessment, NOW)
    accepted_edition = AcceptedUseRef(stream, 'accepted-edition', fingerprint(edition))
    empty = PublicationToken(stream, scope.slot)
    intent = ProductPublicationIntent('publish-fixture', 'publish', scope.slot, empty, accepted_edition,
        'Qualified reviewed publication.', NOW)
    current = PublicationToken(stream, scope.slot, 1, accepted_edition, intent.transition_id)
    receipt = ProductPublicationReceipt(intent.identity, intent.transition_id, 'publish', empty,
        current, accepted_edition, 20, 'confirmed')
    previous_edition = AcceptedUseRef(stream, 'previous-edition', 'previous-identity')
    relation = EditionRelation('supersedes', previous_edition, accepted_edition, scope.slot,
        'Correction of the previous edition.', 'replace-fixture')
    delivery_key = MemberKey('product_delivery', accepted_edition.accepted_value_id, (('role', 'content'),))
    expected_delivery = ExpectationSet(delivery_key.scope, 'declared-delivery-set', (delivery_key,), closed=True)
    delivery_member = DeliveryMember(delivery_key, artifact, 'exports/fixture.csv', 'fixture:exports/file')
    delivery = DeliveryIntent('delivery-fixture', accepted_edition, expected_delivery, (delivery_member,),
        'fixture-store', 'fixture-recipient', expected=current, evaluated_at=NOW, knowledge_cut=cut)
    outcome = DeliveryMemberOutcome(delivery_key, 'confirmed', effect_id='materialize-effect', receipt_ref=proof)
    delivery_receipt = ProductDeliveryReceipt(delivery.identity, delivery.delivery_id, accepted_edition,
        (outcome,), 'confirmed', 'fixture-store')
    delivery_record = ProductDeliveryRecord(delivery, delivery_receipt, 21, 22)
    availability = AvailabilityObservation(accepted_edition, physical, identity, NOW, 'available', identity, proof)
    edition_record = ProductEditionRecord(accepted_edition, scope.slot, contract.identity, manifest.identity, 18)
    currentness = CurrentnessAssessment(accepted_edition, 'current', cut, NOW, scope.coverage_scope,
        'latest', complete=True)
    impact = ImpactAssessment('fixture-source-change', cut,
        (ImpactMember(accepted_edition, 'affected', 1, 'Exact source occurrence changed.'),), True, None, 1)
    samples = (
        limits, profile, policy, requirements.definition, scope.slot, scope, rule,
        ProductCrossMemberRule('same_period', ('content', 'comparison')),
        requirements, contract, ProductBuildRequest(requirements), artifact, member, manifest, candidate,
        assessment, edition, current, intent, receipt, relation, delivery_member, delivery, outcome,
        delivery_receipt, delivery_record, availability, ProductEditionQuery(slot=scope.slot, cut=cut),
        ProductHistoryQuery(scope.slot, cut=cut), ProductDeliveryQuery(accepted_edition, cut=cut),
        edition_record, ProductEditionPage((edition_record,), cut, None, 1, 512),
        ProductHistoryPage((receipt,), cut, None, 1, 512), ProductDeliveryPage((delivery_record,), cut, None, 1, 512),
        ProductUseRequest(accepted_edition, scope.coverage_scope, cut, NOW),
        ProductUseAssessment(accepted_edition, 'current', 'latest', cut, 'current', 'pass', currentness,
            (availability,), complete=True, usable=True, publication=current),
        ProductImpactRequest(ImpactRequest('fixture-source-change', cut), product_id),
        ProductImpactPage(impact, (edition_record,), True),
        ProductAvailabilityRequest(accepted_edition, NOW),
        ProductCorrectionRequest((accepted_edition,), 'Source correction.', content, cut, withdraw=True),
        ProductProcessingKey(scope.slot, member.key, profile.profile_id),
        ProductProcessingGoal(requirements, (member,), ('edition',), edition=accepted_edition),
    )
    return {type(value).__semantic_type_id__: value for value in samples}
