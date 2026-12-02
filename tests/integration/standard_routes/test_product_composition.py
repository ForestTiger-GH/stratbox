"""Independent duties and relationship checks through ordinary acceptance.

Finite ad hoc products reuse actual accepted neutral tables and retained
representations. Their rules assert selected membership and exact coordinate
comparisons; they do not claim competence over a publisher's source universe.
"""
from dataclasses import replace
from datetime import datetime, timezone

import pytest

from stratbox.actions.catalog import DomainCatalog
from stratbox.core.storage.filestore import LocalFileStore
from stratbox.sdk import StrategyBox
from stratbox.shared.data.assessment import Assessment
from stratbox.shared.data.datasets.models import SourceDataset
from stratbox.shared.data.expectations import AlternativeGroup, MemberKey
from stratbox.shared.data.product_lifecycle import (
    ProductContract, ProductCrossMemberRule, ProductPublicationIntent,
)
from product_lifecycle_helpers import build_product


@pytest.fixture
def composition(tmp_path):
    with StrategyBox(domains=DomainCatalog({}),
            providers={'filestore': LocalFileStore(tmp_path)}) as box:
        yield box, build_product(box)


def requirements(box, base, *, required=(), optional=(), alternatives=(), minimum=1,
        allow_partial=False, hard_required=True, cross_member_rules=()):
    original = base.requirements.adhoc_contract
    roles = (*required, *optional, *alternatives)
    rules = tuple(replace(original.member_rules[0],
        key=MemberKey('product_content', original.product_id, (('role', role),)),
        role=role, hard_required=hard_required) for role in roles)
    by_role = {rule.role: rule for rule in rules}
    groups = ((AlternativeGroup('finite_alternatives',
        tuple(by_role[role].key for role in alternatives), minimum),) if alternatives else ())
    contract = ProductContract(original.product_id, 'composition-1', 'fixed_scope', rules,
        original.profiles, replace(original.policy, allow_known_partial=allow_partial),
        required_roles=required, optional_roles=optional, alternatives=groups,
        cross_member_rules=cross_member_rules)
    return contract.requirements(base.scope, box.snapshot.identity)


def member(base, requirements, role):
    rule = next(rule for rule in requirements.member_rules if rule.role == role)
    return replace(base.member, key=rule.key)


def accepted_member(box, base, requirements, role, row):
    # The ordinary neutral validator establishes this exact finite table. The
    # ad hoc policy requires no external-source or scientific qualification.
    dataset = SourceDataset('fixture', (row,), assessment=Assessment('complete'))
    with box.invoke('command.observations.validate', inputs={'dataset': dataset}) as accepted:
        assert accepted.outcome == 'succeeded', accepted.diagnostics
        content = accepted.accepted_use('dataset')
    key = next(rule.key for rule in requirements.member_rules if rule.role == role)
    with box.invoke('operation.product.member', inputs={
            'dataset': box.evidence.bind(content), 'key': key,
            'profile': base.profile, 'destination': 'composition'}) as formed:
        assert formed.outcome == 'succeeded', formed.diagnostics
        return formed.output('member')


def evaluate_and_seal(box, requirements, members, *, outcome, coverage, closed=True):
    before = len(box.products.editions().records)
    with box.invoke('command.release.assemble', inputs={
            'requirements': requirements, 'members': members},
            parameters={'observation_closed': closed}) as assembled:
        assert assembled.outcome == 'succeeded', assembled.diagnostics
        candidate, candidate_ref = assembled.output('candidate'), assembled.accepted_use('candidate')
    assert candidate.coverage.status == coverage
    assert candidate.manifest.requirements.expectation == requirements.expectation
    with box.invoke('command.product.qualify', inputs={
            'candidate': box.evidence.bind(candidate_ref)}) as assessed:
        assert assessed.outcome == 'succeeded', assessed.diagnostics
        assessment, assessment_ref = assessed.output('assessment'), assessed.accepted_use('assessment')
    assert assessment.outcome == outcome, assessment.findings
    claims = box.evidence.qualifications(assessment_ref).claims
    assert any(claim.kind == 'product_publication_eligibility'
        and claim.subject.accepted_use == assessment_ref and claim.outcome == outcome for claim in claims)
    with box.invoke('command.product.seal', inputs={
            'candidate': box.evidence.bind(candidate_ref),
            'assessment': box.evidence.bind(assessment_ref)}) as sealed:
        if outcome == 'pass':
            assert sealed.outcome == 'succeeded', sealed.diagnostics
            edition = box.products.edition(sealed.accepted_use('edition'))
            assert edition.manifest_identity == candidate.manifest.identity
        else:
            assert sealed.outcome == 'failed' and 'edition' not in sealed.outputs
    assert len(box.products.editions().records) == before + (outcome == 'pass')
    assert box.products.current(requirements.slot).current is None
    return candidate, assessment


def test_missing_optional_member_preserves_complete_required_composition(composition):
    box, base = composition
    required = requirements(box, base, required=('required',), optional=('optional',))
    candidate, assessment = evaluate_and_seal(box, required,
        (member(base, required, 'required'),), outcome='pass', coverage='complete')
    assert candidate.coverage.counts.missing == candidate.coverage.counts.not_observed == 0
    assert len(required.expectation.optional) == 1 and assessment.complete


@pytest.mark.parametrize('provided,outcome,coverage,unsatisfied', (
    (('first',), 'fail', 'partial', 1),
    (('first', 'second'), 'pass', 'complete', 0),
    (('second', 'third'), 'pass', 'complete', 0),
))
def test_alternative_group_minimum_is_independent_of_successful_members(
        composition, provided, outcome, coverage, unsatisfied):
    box, base = composition
    required = requirements(box, base, alternatives=('first', 'second', 'third'), minimum=2)
    candidate, _ = evaluate_and_seal(box, required,
        tuple(member(base, required, role) for role in provided), outcome=outcome, coverage=coverage)
    assert candidate.coverage.counts.unsatisfied_groups == unsatisfied
    assert len(candidate.manifest.requirements.expectation.alternatives[0].members) == 3


@pytest.mark.parametrize('closed,outcome,coverage,missing,not_observed', (
    (True, 'fail', 'partial', 1, 0), (False, 'unknown', 'unknown', 0, 1),
))
def test_missing_closed_member_and_open_observation_have_distinct_accepted_meanings(
        composition, closed, outcome, coverage, missing, not_observed):
    box, base = composition
    required = requirements(box, base, required=('first', 'second'))
    candidate, assessment = evaluate_and_seal(box, required,
        (member(base, required, 'first'),), outcome=outcome, coverage=coverage, closed=closed)
    assert candidate.coverage.counts.missing == missing
    assert candidate.coverage.counts.not_observed == not_observed
    assert assessment.complete is closed


@pytest.mark.parametrize('mutation,outcome,coverage', (
    ('duplicate', 'conflicted', 'conflicted'), ('unexpected', 'fail', 'partial'),
))
def test_duplicate_and_unexpected_members_cannot_be_sealed_even_with_partial_permission(
        composition, mutation, outcome, coverage):
    box, base = composition
    required = requirements(box, base, required=('required',),
        allow_partial=True, hard_required=False)
    selected = member(base, required, 'required')
    extra = selected if mutation == 'duplicate' else replace(selected,
        key=MemberKey('product_content', required.slot.identity, (('role', 'undeclared'),)))
    candidate, _ = evaluate_and_seal(box, required, (selected, extra), outcome=outcome, coverage=coverage)
    assert (candidate.coverage.counts.conflicted if mutation == 'duplicate'
            else candidate.coverage.counts.unexpected) == 1


@pytest.mark.parametrize('allow_partial,hard_required,outcome', (
    (False, False, 'fail'), (True, False, 'pass'), (True, True, 'fail'),
))
def test_known_partial_requires_authored_permission_and_cannot_drop_a_hard_obligation(
        composition, allow_partial, hard_required, outcome):
    box, base = composition
    required = requirements(box, base, required=('first', 'second'),
        allow_partial=allow_partial, hard_required=hard_required)
    candidate, _ = evaluate_and_seal(box, required,
        (member(base, required, 'first'),), outcome=outcome, coverage='partial')
    assert candidate.coverage.counts.missing == 1


@pytest.mark.parametrize('kind,field,different', (
    ('same_period', 'period', '2026-10'),
    ('same_unit', 'unit', 'USD'),
    ('same_perimeter', 'perimeter', 'different-selected-scope'),
))
def test_cross_member_relationships_compare_exact_accepted_coordinates(
        composition, kind, field, different):
    box, base = composition
    required = requirements(box, base, required=('left', 'right'),
        cross_member_rules=(ProductCrossMemberRule(kind, ('left', 'right')),))
    row = {'period': '2026-11', 'metric': 'balance', 'value': 12,
        'unit': 'RUB', 'perimeter': 'selected-scope'}
    left = accepted_member(box, base, required, 'left', row)
    right = accepted_member(box, base, required, 'right', {**row, field: different})
    candidate, assessment = evaluate_and_seal(box, required, (left, right),
        outcome='fail', coverage='complete')
    assert candidate.coverage.counts.satisfied == 2
    assert [(finding.dimension, finding.outcome) for finding in assessment.findings] == [('relationship', 'fail')]



def test_different_accepted_content_under_one_role_conflicts_in_both_input_orders(composition):
    box, base = composition
    required = requirements(box, base, required=('required',),
        allow_partial=True, hard_required=False)
    first = member(base, required, 'required')
    second = accepted_member(box, base, required, 'required',
        {'period': '2026-11', 'metric': 'balance', 'value': 13})
    assert first.content != second.content
    assert first.artifact.byte_identity != second.artifact.byte_identity
    candidates = []
    for members in ((first, second), (second, first)):
        candidate, _ = evaluate_and_seal(box, required, members,
            outcome='conflicted', coverage='conflicted')
        assert len(candidate.manifest.members) == 2
        assert {item.content for item in candidate.manifest.members} == {first.content, second.content}
        assert candidate.coverage.counts.conflicted == 1
        candidates.append(candidate)
    assert candidates[0] == candidates[1]
    assert candidates[0].identity == candidates[1].identity


@pytest.mark.parametrize('operation', ('publish', 'replace'))
def test_authored_known_partial_can_publish_but_strict_replacement_preserves_current(
        composition, operation):
    box, base = composition
    required = requirements(box, base, required=('first', 'second'),
        allow_partial=True, hard_required=False)
    assert required.policy.allow_known_partial and not required.policy.allow_partial_replacement
    first = member(base, required, 'first')
    if operation == 'replace':
        with box.invoke('operation.product.build', inputs={'requirements': required,
                'members': (first, member(base, required, 'second'))}) as complete:
            assert complete.outcome == 'succeeded', complete.diagnostics
            current_ref = complete.accepted_use('edition')
            assert complete.output('edition').manifest.coverage.status == 'complete'
        initial = ProductPublicationIntent('complete-before-partial', 'publish', required.slot,
            box.products.current(required.slot), current_ref, 'Publish the complete selected composition.',
            datetime.now(timezone.utc))
        with box.invoke('command.release.publish', inputs={'intent': initial}) as published:
            assert published.outcome == 'succeeded', published.diagnostics
    with box.invoke('operation.product.build', inputs={
            'requirements': required, 'members': (first,)}) as built:
        assert built.outcome == 'succeeded', built.diagnostics
        partial_ref, edition = built.accepted_use('edition'), built.output('edition')
    assert edition.qualification.outcome == 'pass'
    assert edition.manifest.coverage.status == 'partial'
    assert edition.manifest.coverage.counts.missing == 1
    assert edition.manifest.requirements.expectation == required.expectation
    assert len(edition.manifest.requirements.expectation.required) == 2
    before = box.products.current(required.slot)
    history = box.products.history(slot=required.slot).records
    intent = ProductPublicationIntent('partial-' + operation, operation, required.slot,
        before, partial_ref, 'Apply the authored selected-composition policy.', datetime.now(timezone.utc),
        before.current if operation == 'replace' else None)
    with box.invoke('command.release.' + operation, inputs={'intent': intent}) as transitioned:
        if operation == 'publish':
            assert transitioned.outcome == 'succeeded', transitioned.diagnostics
            receipt = transitioned.output('publication')
            assert receipt.confirmation == 'confirmed' and receipt.edition == partial_ref
            assert box.products.current(required.slot) == receipt.current
            assert receipt.current.current == partial_ref and receipt.current.generation == before.generation + 1
            assert box.products.history(slot=required.slot).records == (*history, receipt)
        else:
            assert transitioned.outcome == 'failed', transitioned.diagnostics
            assert any(item.code == 'product.qualification_required' for item in transitioned.diagnostics)
            assert 'publication' not in transitioned.outputs
            assert box.products.current(required.slot) == before
            assert box.products.history(slot=required.slot).records == history
    assert box.products.value(partial_ref) == edition
