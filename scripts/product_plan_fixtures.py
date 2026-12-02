"""Finite typed preparation fixtures; these values confer no accepted authority."""
from datetime import datetime, timezone


def add_managed_products(add, catalogs, dataset, build_identity):
    from stratbox.shared.data.codecs.identity import fingerprint
    from stratbox.shared.data.expectations import MemberKey, evaluate_coverage
    from stratbox.shared.data.lifecycle import KnowledgeCut
    from stratbox.shared.data.materials.carriers import ImmutableMaterialRef
    from stratbox.shared.data.processing.basis import BasisManifest
    from stratbox.shared.data.product_lifecycle import (
        ArtifactBinding, DeliveryIntent, DeliveryMember, ProductAssessment, ProductCandidate,
        ProductContract, ProductEdition, ProductManifest, ProductMemberBinding, ProductMemberRule,
        ProductPublicationPolicy, ProductScope, PublicationToken, RepresentationProfile,
    )
    from stratbox.shared.data.qualifications import ScopeRef
    from stratbox.shared.data.state_evidence import AcceptedUseRef
    from stratbox.shared.identity import ByteIdentity

    snapshot = catalogs.catalog_snapshot()
    now = datetime(2026, 12, 2, tzinfo=timezone.utc)
    product_id = 'adhoc:plan.fixture'
    profile = RepresentationProfile('fixture.csv', 'csv', 'text/csv',
        'stratbox.core.commands.products:product_render')
    rule = ProductMemberRule(MemberKey('product_content', product_id, (('role', 'table'),)),
        'table', ('data.source_dataset',), completeness='selected_scope',
        representation_profile_id=profile.profile_id)
    contract = ProductContract(product_id, '1', 'fixed_scope', (rule,), (profile,),
        ProductPublicationPolicy(require_current=False, required_profiles=(profile.profile_id,)),
        required_roles=('table',))
    scope = ProductScope(product_id, 'fixed_scope', (), 'selected', ScopeRef('source', dataset.source_id))
    requirements = contract.requirements(scope, snapshot.identity)
    content = AcceptedUseRef('fixture.stream', 'fixture.content', fingerprint(dataset))
    representation = AcceptedUseRef(content.stream_id, 'fixture.representation', 'fixture.representation.value')
    physical = ImmutableMaterialRef('objects/fixture', ByteIdentity.of(b'fixture'),
        effect_id='fixture.retention', provider_scope='fixture.files')
    artifact = ArtifactBinding(representation, physical, physical.effect_id, profile.identity, physical.identity)
    member = ProductMemberBinding(requirements.member_rules[0].key, content, representation, artifact)
    coverage = evaluate_coverage(requirements.expectation, (member.key,), phase='accepted', observation_closed=True)
    manifest = ProductManifest(requirements.definition, scope, requirements, (member,),
        BasisManifest((), build_identity), coverage)
    candidate = ProductCandidate(manifest)
    candidate_ref = AcceptedUseRef(content.stream_id, 'fixture.candidate', fingerprint(candidate))
    assessment = ProductAssessment(candidate_ref, requirements.policy.identity, coverage, 'pass',
        KnowledgeCut(content.stream_id, 0, 0))
    assessment_ref = AcceptedUseRef(content.stream_id, 'fixture.assessment', fingerprint(assessment))
    edition = ProductEdition(manifest, candidate_ref, assessment_ref, assessment, now)
    edition_ref = AcceptedUseRef(content.stream_id, 'fixture.edition', fingerprint(edition))
    publication = {'edition': edition, 'expected_token': PublicationToken(content.stream_id, scope.slot),
        'transition_id': 'fixture.publish', 'reason': 'Preparation fixture only.', 'evaluated_at': now}
    member_inputs = {'dataset': dataset, 'key': member.key, 'profile': profile, 'destination': 'members'}
    delivery = DeliveryIntent('fixture.delivery', edition_ref, requirements.expectation,
        (DeliveryMember(member.key, artifact, 'delivered.csv', 'fixture.files'),), 'fixture.files', 'fixture.destination',
        purpose='historical', evaluated_at=now)
    fixtures = (
        ('operation.product.build', {'requirements': requirements, 'members': (member,)}),
        ('operation.product.member', member_inputs), ('scenario.product.member', member_inputs),
        ('operation.release.publish', publication), ('scenario.release.publish', publication),
        ('operation.delivery.deliver', {'intent': delivery}),
        ('cascade.analysis.release', {'requirements': requirements, 'members': (member,),
            **{name: value for name, value in publication.items() if name != 'edition'}}),
    )
    for identifier, inputs in fixtures:
        add(identifier, identifier, inputs=inputs)
