"""Qualification reliance cannot stand in for freshness or bypass revocation."""
from dataclasses import replace
from stratbox.core.processing.assessment import assess_processing
from stratbox.shared.data.lifecycle import KnowledgeCut, CurrentnessAssessment
from stratbox.shared.data.qualifications import (QualificationRequirement, QualificationClaim,
    QualificationSubject, ScopeRef, RuleRef)
from stratbox.shared.data.state_evidence import ObjectRef
from stratbox.shared.data.processing import ProcessingGoal, ProcessingRequirement, ProcessingBasis
from stratbox.shared.data.processing.contracts import ProcessingRoute
from tests.core_target.test_processing_assessment import KEY, NOW, output, state, available

SCOPE = ScopeRef('source', 's')


def policy_for(value, *, invalidated=False):
    claim = QualificationClaim('valid_observations', QualificationSubject(value.value_identity,
        accepted_use=value.accepted_use_ref), SCOPE, RuleRef('rule', 'rule-v1'),
        'manifest', 'pass', ObjectRef('value.canonical', 1, 'a'*64, 10, 'stream'))
    q = CurrentnessAssessment(value.accepted_use_ref, 'invalidated' if invalidated else 'current',
        KnowledgeCut('stream', 10, 0), NOW, SCOPE, 'latest', complete=True, qualification_only=True)
    temporal = CurrentnessAssessment(value.accepted_use_ref, 'stale', KnowledgeCut('stream', 10, 0),
        NOW, SCOPE, 'latest', complete=True)
    return available(value, qualifications=(claim,), currentness=(q, temporal), knowledge_cut=q.knowledge_cut)


def test_qualification_only_current_cannot_hide_temporal_staleness():
    value = output('observations')
    goal = ProcessingGoal(KEY, (ProcessingRequirement('observations', value.basis_identity,
        scope=SCOPE, currentness='latest', qualifications=(QualificationRequirement('valid_observations', SCOPE),)),))
    assessed = assess_processing(goal, None, state(value), ProcessingBasis(), policy_for(value), evaluation_time=NOW)
    assert not assessed.no_work
    assert assessed.decisions[0].action != 'reuse'


def test_explicit_no_freshness_still_refuses_revoked_required_scientific_claim():
    value = output('observations')
    goal = ProcessingGoal(KEY, (ProcessingRequirement('observations', value.basis_identity,
        scope=SCOPE, currentness='not_required', qualifications=(QualificationRequirement('valid_observations', SCOPE),)),))
    assessed = assess_processing(goal, None, state(value), ProcessingBasis(), policy_for(value, invalidated=True), evaluation_time=NOW)
    assert not assessed.no_work
    assert assessed.decisions[0].status == 'conflict'


def test_missing_qualification_selects_declared_revalidation_with_exact_input():
    value = output('observations')
    requirement = ProcessingRequirement('observations', value.basis_identity, scope=SCOPE,
        currentness='not_required', qualifications=(QualificationRequirement('valid_observations', SCOPE),),
        allowed_actions=('command.test.revalidate',))
    route = ProcessingRoute('command.test.revalidate', 'observations', 'dataset',
        ('dataset',), ('observations',), work_kind='validate', qualification_kinds=('valid_observations',))
    assessed = assess_processing(ProcessingGoal(KEY, (requirement,)), None, state(value), ProcessingBasis(),
        available(value), routes=(route,), evaluation_time=NOW)
    decision, = assessed.decisions
    assert decision.action == 'revalidate' and decision.action_id == route.action_id
    assert decision.accepted_use == value.accepted_use_ref
    assert decision.entrance == value.retained_reference
