"""Candidate qualification claims preserve exact scope and occurrence binding."""
from dataclasses import replace

import pytest

from stratbox.shared.data.assessment import Assessment
from stratbox.shared.data.codecs.canonical import canonical_tree
from stratbox.shared.data.codecs.portable import restore_tree
from stratbox.shared.data.processing.basis import BasisKey, BasisUse, BasisManifest
from stratbox.shared.data.qualifications import (
    ScopeRef, RuleRef, RuleDefinition, QualificationSubject, QualificationClaim, QualificationRequirement,
)
from stratbox.shared.data.state_evidence import AcceptedUseRef, ObjectRef

SCOPE = ScopeRef('series', 'fixture.balance', ('2026-01', '2026-02'))
RULE = RuleRef('fixture.valid_observations', 'rule-content')
PROOF = ObjectRef('qualification', 1, 'a' * 64, 10, 'fixture')


def claim(**kwargs):
    return QualificationClaim(**{
        'kind': 'valid_observations', 'subject': QualificationSubject(pending_member='dataset'),
        'scope': SCOPE, 'rule': RULE, 'basis_identity': 'actual-basis', 'outcome': 'pass',
        'proof_ref': PROOF, **kwargs})


def test_unevaluated_assessment_stays_unknown():
    assert Assessment().status == 'unknown'
    assert not Assessment().complete
    assert not Assessment(qualifications={'validated', 'coverage.complete'}).complete
    assert Assessment('complete').complete  # summary only; no accepted authority


@pytest.mark.parametrize('arguments', [
    {}, {'value_identity': 'value'},
    {'value_identity': 'value', 'accepted_use': AcceptedUseRef('stream', 'occurrence', 'other')},
    {'value_identity': 'value', 'session_id': 'session', 'pending_member': 'output'},
    {'pending_member': ''},
])
def test_subject_rejects_missing_or_ambiguous_occurrence(arguments):
    with pytest.raises(ValueError, match='subject_binding'):
        QualificationSubject(**arguments)


def test_pending_subject_binds_at_commit_and_cannot_promote_session_authority():
    reference = AcceptedUseRef('stream', 'occurrence', 'value')
    assert QualificationSubject(pending_member='dataset').bind(reference) == QualificationSubject('value', accepted_use=reference)
    with pytest.raises(ValueError, match='subject_commit'):
        QualificationSubject('other', pending_member='dataset').bind(reference)
    with pytest.raises(ValueError, match='subject_commit'):
        QualificationSubject('value', session_id='session').bind(reference)


def test_claim_requires_positive_proof_and_explicit_conditional_assumptions():
    with pytest.raises(ValueError, match='claim_invalid'):
        claim(proof_ref=None)
    with pytest.raises(ValueError, match='claim_invalid'):
        claim(outcome='conditional')
    with pytest.raises(ValueError, match='claim_invalid'):
        claim(outcome='pass', assumptions=('rounding_tolerance:1',))
    conditional = claim(outcome='conditional', assumptions=('rounding_tolerance:1',))
    assert not QualificationRequirement('valid_observations', SCOPE).matches(conditional)
    assert not QualificationRequirement('valid_observations', SCOPE, allowed_outcomes=('conditional',)).matches(conditional)
    assert QualificationRequirement('valid_observations', SCOPE, allowed_outcomes=('conditional',),
        permitted_assumptions=('rounding_tolerance:1',)).matches(conditional)


def test_producer_competence_and_scope_cannot_widen():
    rule = RuleDefinition(RULE, 'valid_observations', SCOPE, ('command.observations.validate',), ('qualification',))
    assert rule.permits(claim(), 'command.observations.validate')
    assert not rule.permits(claim(), 'command.raw.copy')
    assert not rule.permits(claim(scope=ScopeRef('series', 'other')), 'command.observations.validate')
    subset = ScopeRef('series', 'fixture.balance', ('2026-01',))
    assert QualificationRequirement('valid_observations', subset).matches(claim())
    assert not QualificationRequirement('valid_observations', SCOPE).matches(claim(scope=subset))
    assert not QualificationRequirement('valid_observations', ScopeRef('series', 'fixture.balance')).matches(claim())


def test_basis_distinguishes_data_occurrences_and_build_provenance():
    accepted = AcceptedUseRef('stream', 'first', 'body')
    first = BasisUse('data', BasisKey('data', 'fixture.balance'), 'body', 'source', SCOPE, accepted)
    second = replace(first, accepted_use=AcceptedUseRef('stream', 'second', 'body'))
    assert first.identity != second.identity
    with pytest.raises(ValueError, match='basis_use'):
        replace(first, accepted_use=None)
    with pytest.raises(ValueError, match='basis_use'):
        replace(first, exact_identity='other-body')
    manifest = BasisManifest((first,), 'build-a')
    assert manifest.identity == replace(manifest, build_identity='build-b').identity
    assert manifest.provenance_identity != replace(manifest, build_identity='build-b').provenance_identity
    with pytest.raises(ValueError, match='manifest_conflict'):
        BasisManifest((first, second))


@pytest.mark.parametrize('value', [SCOPE, RULE, claim(), QualificationRequirement('valid_observations', SCOPE),
    BasisManifest((BasisUse('method', BasisKey('method', 'fixture.interpret'), 'method-a', 'interpret', SCOPE),), 'build-a')])
def test_qualification_and_basis_have_exact_portable_roundtrips(value):
    restored = restore_tree(canonical_tree(value))
    assert restored == value
    assert canonical_tree(restored) == canonical_tree(value)


def test_unenumerated_scope_cannot_prove_disjointness_or_grant_subset_authority():
    parent = ScopeRef('series', 'fixture.balance')
    partition = ScopeRef('series', 'fixture.balance', ('2026-01',))
    other = ScopeRef('series', 'fixture.balance', ('2026-02',))
    assert parent.overlaps(partition) and partition.overlaps(parent)
    assert parent.overlap_status(partition) == 'unknown'
    assert not parent.contains(partition) and not partition.contains(parent)
    assert partition.overlap_status(other) == 'disjoint'
