"""Semantic identity, independent membership and exact authority boundaries."""
from dataclasses import replace
from datetime import date, timedelta

import pytest

from product_lifecycle_fixtures import NOW, product_lifecycle_fixtures
from stratbox.shared.data.codecs.canonical import canonical_tree
from stratbox.shared.data.codecs.portable import restore_tree
from stratbox.shared.data.expectations import evaluate_coverage
from stratbox.shared.data.observations import PeriodRef
from stratbox.shared.data.product_lifecycle import (
    ArtifactBinding, ProductCandidate, ProductManifest, ProductPublicationIntent,
    ProductPublicationReceipt, ProductSlotKey, PublicationToken, product_lifecycle_types,
)
from stratbox.shared.data.state_evidence import AcceptedUseRef
from stratbox.shared.errors import StratboxValueError

SAMPLES = product_lifecycle_fixtures()


def sample(name):
    return next(value for value in SAMPLES.values() if type(value).__name__ == name)


def test_every_product_portable_type_has_a_nonempty_authored_witness():
    assert {type(value) for value in SAMPLES.values()} == set(product_lifecycle_types())
    for value in SAMPLES.values():
        assert canonical_tree(restore_tree(canonical_tree(value))) == canonical_tree(value)


def test_slot_normalization_ignores_evaluation_cut_and_uses_semantic_axes():
    scope = sample('ProductScope')
    later = replace(scope, evaluated_at=NOW + timedelta(days=1),
        knowledge_cut=replace(scope.knowledge_cut, sequence=scope.knowledge_cut.sequence + 1))
    assert scope.slot == later.slot
    assert scope.identity != later.identity
    left = ProductSlotKey('fixture', (('region', 'RU'), ('measure', 'stock')))
    right = ProductSlotKey('fixture', (('measure', 'stock'), ('region', 'RU')))
    assert left == right and left.identity == right.identity
    assert replace(left, logical_period_key='next').identity != left.identity
    with pytest.raises(StratboxValueError, match='scope_invalid'):
        ProductSlotKey('fixture', (('region', 'RU'), ('region', 'US')))


def test_requirements_are_independent_of_actual_members_and_missing_is_visible():
    manifest = sample('ProductManifest')
    comparison = evaluate_coverage(manifest.requirements.expectation, (), phase='composed', observation_closed=True)
    missing = replace(manifest, members=(), coverage=comparison)
    assert missing.coverage.status == 'partial'
    assert missing.requirements == manifest.requirements
    assert missing.coverage.counts.missing == 1
    with pytest.raises(StratboxValueError, match='manifest_invalid'):
        replace(manifest, members=())


def test_duplicate_member_does_not_disappear_when_candidate_is_sealed():
    manifest = sample('ProductManifest')
    members = manifest.members * 2
    coverage = evaluate_coverage(manifest.requirements.expectation, (member.key for member in members),
        phase='composed', observation_closed=True)
    candidate = ProductCandidate(replace(manifest, members=members, coverage=coverage))
    assert candidate.coverage.status == 'conflicted'
    assert len(candidate.manifest.members) == 2


def test_open_observation_never_becomes_known_partial_or_complete():
    manifest = sample('ProductManifest')
    coverage = evaluate_coverage(manifest.requirements.expectation, (), phase='composed')
    candidate = ProductCandidate(replace(manifest, members=(), coverage=coverage), observation_closed=False)
    assert candidate.coverage.status == 'unknown'
    assert candidate.coverage.counts.not_observed == 1
    with pytest.raises(StratboxValueError, match='candidate_invalid'):
        replace(candidate, observation_closed=True)


def test_physical_dedup_never_replaces_logical_accepted_occurrence():
    original = sample('ArtifactBinding')
    new_use = replace(original.representation, accepted_value_id='new-logical-representation')
    reused = replace(original, representation=new_use)
    assert reused.reference == original.reference
    assert reused.retention_effect_id == original.retention_effect_id
    assert reused.identity != original.identity
    member = sample('ProductMemberBinding')
    with pytest.raises(StratboxValueError, match='member_invalid'):
        replace(member, artifact=reused)
    assert replace(member, artifact=reused, representation=new_use).identity != member.identity


def test_physical_binding_rejects_receipt_and_bytes_substitution():
    binding = sample('ArtifactBinding')
    with pytest.raises(StratboxValueError, match='artifact_binding_invalid'):
        replace(binding, retention_effect_id='foreign-effect')
    with pytest.raises(StratboxValueError, match='artifact_binding_invalid'):
        replace(binding, byte_identity=type(binding.byte_identity).of(b'other'))


def test_assessment_is_exact_and_unknown_cannot_seal_edition():
    assessment, edition = sample('ProductAssessment'), sample('ProductEdition')
    other = replace(assessment.candidate, accepted_value_id='same-bytes-other-occurrence')
    with pytest.raises(StratboxValueError, match='assessment_invalid'):
        replace(assessment, candidate=other)
    unknown = replace(assessment, outcome='unknown', claims=(), complete=False)
    with pytest.raises(StratboxValueError, match='edition_invalid'):
        replace(edition, qualification=unknown)
    with pytest.raises(StratboxValueError, match='assessment_invalid'):
        replace(assessment, complete=False)


def test_transition_identity_binds_payload_and_full_generation_token():
    intent = sample('ProductPublicationIntent')
    changed = replace(intent, reason='A different reason.')
    assert intent.transition_id == changed.transition_id and intent.identity != changed.identity
    current = sample('PublicationToken')
    later = replace(current, generation=3, last_transition_id='later')
    assert current.current == later.current and current.identity != later.identity
    with pytest.raises(StratboxValueError, match='token_invalid'):
        replace(current, generation=0)


def test_historical_withdrawal_preserves_another_current_edition():
    token = sample('PublicationToken')
    historical = AcceptedUseRef(token.stream_id, 'old-edition', 'old-identity')
    intent = ProductPublicationIntent('withdraw-old', 'withdraw', token.slot, token, historical,
        'Historical source correction.', NOW)
    current = replace(token, generation=token.generation + 1, last_transition_id=intent.transition_id)
    receipt = ProductPublicationReceipt(intent.identity, intent.transition_id, 'withdraw', token,
        current, historical, 25, 'confirmed')
    assert receipt.current.current == token.current
    with pytest.raises(StratboxValueError, match='receipt_invalid'):
        replace(receipt, current=replace(current, current=None))


def test_delivery_defaults_to_current_and_cannot_silently_drop_members():
    intent = sample('DeliveryIntent')
    assert intent.purpose == 'current'
    with pytest.raises(StratboxValueError, match='delivery_invalid'):
        replace(intent, expected=None)
    with pytest.raises(StratboxValueError, match='delivery_invalid'):
        replace(intent, members=())
    assert replace(intent, purpose='historical', expected=None).edition == intent.edition


def test_withdrawn_or_incomplete_is_never_an_ordinary_usable_product():
    assessment = sample('ProductUseAssessment')
    with pytest.raises(StratboxValueError, match='query_invalid'):
        replace(assessment, publication_status='withdrawn')
    incomplete = replace(assessment.currentness, status='unknown', complete=False)
    with pytest.raises(StratboxValueError, match='query_invalid'):
        replace(assessment, currentness=incomplete)


@pytest.mark.parametrize('expected,supplied', (
    ('physical', 'publication'), ('physical', 'delivery'),
    ('publication', 'physical'), ('publication', 'delivery'),
    ('delivery', 'physical'), ('delivery', 'publication'),
))
def test_physical_publication_and_delivery_proofs_have_distinct_typed_boundaries(expected, supplied):
    binding = sample('ArtifactBinding')
    publication = sample('ProductHistoryPage')
    delivery = sample('ProductDeliveryRecord')
    proofs = {'physical': binding.reference, 'publication': publication.records[0],
        'delivery': delivery.receipt}
    assert replace(binding, reference=proofs['physical']) == binding
    assert replace(publication, records=(proofs['publication'],)) == publication
    assert replace(delivery, receipt=proofs['delivery']) == delivery
    with pytest.raises(StratboxValueError):
        if expected == 'physical':
            replace(binding, reference=proofs[supplied])
        elif expected == 'publication':
            replace(publication, records=(proofs[supplied],))
        else:
            replace(delivery, receipt=proofs[supplied])


@pytest.mark.parametrize('change', ('scope', 'expectation', 'rules', 'basis'))
def test_candidate_identity_binds_independent_contract_and_basis_with_identical_content(change):
    original = sample('ProductCandidate')
    contract, scope = sample('ProductContract'), original.manifest.scope
    basis = original.manifest.basis
    if change == 'scope':
        scope = replace(scope, slot_axes=(('selection', 'another-reviewed-selection'),))
    elif change == 'expectation':
        contract = replace(contract, required_roles=(), optional_roles=('content',))
    elif change == 'rules':
        contract = replace(contract, member_rules=(replace(contract.member_rules[0],
            required_metrics=('balance', 'interest')),))
    else:
        basis = replace(basis, build_identity='another-exact-build')
    requirements = contract.requirements(scope, original.manifest.definition.catalog_snapshot_identity)
    member = replace(original.manifest.members[0], key=requirements.member_rules[0].key)
    coverage = evaluate_coverage(requirements.expectation, (member.key,),
        phase=original.coverage.phase, observation_closed=True)
    candidate = ProductCandidate(ProductManifest(requirements.definition, scope,
        requirements, (member,), basis, coverage))
    assert candidate.manifest.members[0].content == original.manifest.members[0].content
    assert candidate.manifest.members[0].representation == original.manifest.members[0].representation
    assert candidate.manifest.members[0].artifact.byte_identity == original.manifest.members[0].artifact.byte_identity
    assert candidate.manifest.identity != original.manifest.identity
    assert candidate.identity != original.identity


@pytest.mark.parametrize('policy,first_key,next_key,same_slot', (
    ('fixed_period', '2026-11', '2026-12', False),
    ('fixed_scope', 'selected', 'selected', True),
    ('rolling_window', 'latest-window', 'latest-window', True),
))
def test_slot_policy_separates_logical_period_from_actual_measurement_window(
        policy, first_key, next_key, same_slot):
    contract = replace(sample('ProductContract'), slot_policy=policy)
    first = replace(sample('ProductScope'), slot_policy=policy, logical_period_key=first_key,
        measurement_window=PeriodRef('interval', start=date(2026, 11, 1), end=date(2026, 11, 30)))
    advanced = replace(first, logical_period_key=next_key,
        measurement_window=PeriodRef('interval', start=date(2026, 12, 1), end=date(2026, 12, 31)))
    first_requirements = contract.requirements(first, 'fixture-snapshot')
    advanced_requirements = contract.requirements(advanced, 'fixture-snapshot')
    assert (first.slot == advanced.slot) is same_slot
    assert first.identity != advanced.identity
    assert first_requirements.identity != advanced_requirements.identity
    assert first_requirements.expectation.identity != advanced_requirements.expectation.identity
    assert first_requirements.scope.measurement_window == first.measurement_window
    assert advanced_requirements.scope.measurement_window == advanced.measurement_window
    later_evaluation = replace(advanced, evaluated_at=NOW + timedelta(days=2),
        knowledge_cut=replace(advanced.knowledge_cut, sequence=advanced.knowledge_cut.sequence + 1))
    assert later_evaluation.slot == advanced.slot
    assert replace(first.slot, slot_policy='fixed_scope' if policy != 'fixed_scope'
        else 'rolling_window').identity != first.slot.identity


def test_fixed_period_scope_requires_an_explicit_typed_measurement_window():
    with pytest.raises(StratboxValueError, match='product.scope_invalid'):
        replace(sample('ProductScope'), slot_policy='fixed_period', measurement_window=None)
    with pytest.raises(StratboxValueError, match='product.scope_invalid'):
        replace(sample('ProductScope'), slot_policy='fixed_period', measurement_window='2026-11')


@pytest.mark.parametrize('mutation', ('missing-required-axis', 'unknown-axis', 'wrong-policy'))
def test_product_contract_refuses_missing_unknown_axes_and_wrong_slot_policy(mutation):
    contract, scope = sample('ProductContract'), sample('ProductScope')
    if mutation == 'missing-required-axis':
        scope = replace(scope, slot_axes=())
    elif mutation == 'unknown-axis':
        scope = replace(scope, slot_axes=(*scope.slot_axes, ('undeclared-axis', 'value')))
    else:
        scope = replace(scope, slot_policy='rolling_window')
    with pytest.raises(StratboxValueError, match='product.scope_invalid'):
        contract.requirements(scope, 'fixture-snapshot')
