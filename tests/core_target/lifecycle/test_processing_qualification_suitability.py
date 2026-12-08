"""Qualification suitability and temporal freshness remain separate inputs."""
from dataclasses import replace

from tests.core_target.lifecycle.test_canonical_lifecycle import (
    NOW, SCOPE, accept, basis, change, current,
)
from tests.core_target.test_processing_assessment import KEY, available, output, state, assess_processing
from stratbox.core.storage.evidence.store import StateEvidenceStore
from stratbox.shared.data.lifecycle import CurrentnessRequest
from stratbox.shared.data.processing import ProcessingBasis, ProcessingGoal, ProcessingRequirement
from stratbox.shared.data.qualifications import QualificationRequirement


def test_suitability_cannot_supply_freshness_or_ignore_later_revocation():
    with StateEvidenceStore.memory() as journal:
        reference = accept(journal, 'accepted-observations')
        evidence = accept(journal, 'method-v2-proof', manifest=basis('v2'), receipt=True)
        change(journal, evidence)
        required = QualificationRequirement('valid_observations', SCOPE)
        cut = journal.evidence.knowledge_cut()
        suitability = journal.evidence.currentness(CurrentnessRequest(reference, SCOPE, cut, NOW,
            qualification_only=True, required_qualifications=(required,)))
        temporal = current(journal, reference)
        assert suitability.status == 'current' and suitability.qualification_only
        assert temporal.status == 'stale' and not temporal.qualification_only
        accepted = replace(output('observations'), accepted_use_ref=reference, value_identity=reference.value_identity)
        snapshot = state(accepted)
        snapshot = replace(snapshot, checkpoint=replace(snapshot.checkpoint, stream_id=journal.journal.stream_id,
            applied_through=cut.sequence, observed_tail=cut.sequence))
        requirement = ProcessingRequirement('observations', accepted.basis_identity,
            currentness='latest', scope=SCOPE, qualifications=(required,))
        goal = ProcessingGoal(KEY, (requirement,))
        policy = available(accepted, qualifications=journal.evidence.qualifications(reference).claims,
            currentness=(suitability, temporal), knowledge_cut=cut)
        result = assess_processing(goal, None, snapshot, ProcessingBasis(), policy, evaluation_time=NOW)
        assert not result.no_work and result.decisions[0].action != 'reuse'
        # A caller may use still-valid historical operands without asking for
        # the latest method; this does not remove qualification obligations.
        historical_goal = replace(goal, requirements=(replace(requirement, currentness='not_required'),))
        result = assess_processing(historical_goal, None, snapshot, ProcessingBasis(), policy, evaluation_time=NOW)
        assert result.no_work and result.decisions[0].action == 'reuse'
        invalidator = accept(journal, 'invalidator', manifest=basis('v2'), receipt=True, outcome='fail')
        change(journal, invalidator, name='invalidated', kind='qualification_invalidated', new=None)
        cut = journal.evidence.knowledge_cut()
        suitability = journal.evidence.currentness(CurrentnessRequest(reference, SCOPE, cut, NOW,
            qualification_only=True, required_qualifications=(required,)))
        assert suitability.status == 'invalidated'
        snapshot = replace(snapshot, checkpoint=replace(snapshot.checkpoint,
            applied_through=cut.sequence, observed_tail=cut.sequence))
        policy = replace(policy, currentness=(suitability,), knowledge_cut=cut)
        result = assess_processing(historical_goal, None, snapshot, ProcessingBasis(), policy, evaluation_time=NOW)
        assert not result.no_work and result.decisions[0].action == 'resolve_conflict'
