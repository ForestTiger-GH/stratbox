"""Known partial coverage is usable only under an explicit partial goal."""
from datetime import datetime, timezone

from tests.integration.standard_routes.test_expected_coverage_authority import SOURCE, inputs
from stratbox.actions.catalog.domains import DomainCatalog
from stratbox.core.storage.evidence.store import StateEvidenceStore
from stratbox.core.storage.filestore import LocalFileStore
from stratbox.core.storage.source_state import SQLiteSourceState
from stratbox.sdk import StrategyBox
from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.data.lifecycle import ChangeObservation
from stratbox.shared.data.processing import ProcessingGoal, ProcessingRequirement
from stratbox.shared.data.processing.basis import BasisKey, BasisManifest, BasisUse
from stratbox.shared.data.qualifications import QualificationClaim, QualificationSubject, RuleRef
from stratbox.shared.data.state_evidence import AcceptedUseRef


def select_and_retain(box, *, closed):
    dataset, query, expectation = inputs(closed=closed, complete=False)
    basis = fingerprint(box.processing_basis('command.observations.select', inputs={'dataset': dataset, 'query': query}))
    result = box.invoke('command.observations.select', inputs={'dataset': dataset, 'query': query})
    assert result.outcome == 'succeeded', result.diagnostic_codes
    reference = result.accepted_use('dataset')
    retained = box.invoke('operation.dataset.retain', inputs={'dataset': result.output('dataset'), 'destination': 'datasets'})
    assert retained.outcome == 'succeeded', retained.diagnostic_codes
    box.state.advance()
    page = box.state.read((SOURCE,), accepted_ids=(reference.accepted_value_id,))
    key = next(link.key for link in page.matching_links if link.accepted_value_id == reference.accepted_value_id)
    goal = ProcessingGoal(key, (ProcessingRequirement('observations', basis,
        expectation_identity=expectation.identity, currentness='not_required'),))
    return result, reference, expectation, page, goal


def assess(box, goal, page, *, allow_partial):
    from dataclasses import replace
    goal = replace(goal, requirements=(replace(goal.requirements[0], allow_partial=allow_partial),))
    result = box.assess_processing(goal, state=page, evaluation_time=datetime.now(timezone.utc))
    assert result.outcome == 'succeeded', result.diagnostic_codes
    return result.output('assessment')


def invalidate_evaluated_coverage(journal, claim):
    """A fixture validator establishes an exact negative scoped rule witness."""
    key = BasisKey('semantic_rule', claim.rule.rule_id)
    manifest = BasisManifest((BasisUse('semantic_rule', key, claim.rule.identity,
        'invalidated_qualification', claim.scope),))
    proof = journal._backend.objects.put('proof.fixture', {'reason': 'fixture coverage rule revoked'})
    rule = RuleRef('fixture.coverage.invalidation', 'reviewed-invalidation-rule')
    negative = QualificationClaim('coverage_evaluated', QualificationSubject('invalidator', pending_member='data'),
        claim.scope, rule, manifest.identity, 'fail', proof)
    journal.acceptance.commit_acceptance(commit_id='invalidator', run_id='fixture', records=({
        'accepted_value_id': 'invalidator', 'value_identity': 'invalidator', 'output_name': 'data',
        'producer_action_id': 'command.fixture.invalidate_coverage', 'producer_authority': 'validation',
        'basis_manifest': manifest, 'basis_complete': True, 'basis_cut': journal.evidence.knowledge_cut(),
        'qualification_claims': (negative,), 'change_receipts': ((key, claim.scope, rule.identity),),
    },))
    reference = AcceptedUseRef(journal.journal.stream_id, 'invalidator', 'invalidator')
    journal.lifecycle.observe_change(ChangeObservation('coverage-invalidated', 'qualification_invalidated', key, claim.scope,
        claim.rule.identity, None, reference, datetime.now(timezone.utc), rule.identity))


def test_closed_partial_goal_reuses_only_when_explicit_and_revocation_still_blocks(tmp_path):
    with StateEvidenceStore.memory() as journal, SQLiteSourceState(tmp_path / 'state.sqlite') as state:
        providers = {'filestore': LocalFileStore(str(tmp_path / 'objects')), 'source_state': state}
        with StrategyBox(domains=DomainCatalog({}), store=journal, providers=providers) as box:
            result, reference, expectation, page, goal = select_and_retain(box, closed=True)
            assert result.output('dataset').assessment.status == 'partial'
            claims = box.evidence.qualifications(reference).claims
            evaluated = tuple(claim for claim in claims if claim.kind == 'coverage_evaluated' and claim.outcome == 'pass')
            assert len(evaluated) == 1 and evaluated[0].subject.accepted_use == reference
            assert not any(claim.kind == 'expected_coverage' and claim.outcome == 'pass' for claim in claims)
            proof = box.evidence.proof(evaluated[0].proof_ref)
            assert proof['expectation'] == expectation and expectation.closed
            assert proof['evaluation'].status == 'partial' and proof['evaluation'].counts.missing == 1
            assert proof['evaluation'].phase == 'accepted'
            strict = assess(box, goal, page, allow_partial=False)
            assert not strict.no_work
            permitted = assess(box, goal, page, allow_partial=True)
            assert permitted.no_work and permitted.decisions[0].accepted_use == reference
            invalidate_evaluated_coverage(journal, evaluated[0])
            revoked = assess(box, goal, page, allow_partial=True)
            assert not revoked.no_work and revoked.decisions[0].action != 'reuse'
            assert box.evidence.value(reference).assessment.status == 'partial'


def test_open_expectation_never_becomes_qualified_partial_coverage(tmp_path):
    with StateEvidenceStore.memory() as journal, SQLiteSourceState(tmp_path / 'state.sqlite') as state:
        providers = {'filestore': LocalFileStore(str(tmp_path / 'objects')), 'source_state': state}
        with StrategyBox(domains=DomainCatalog({}), store=journal, providers=providers) as box:
            result, reference, _, page, goal = select_and_retain(box, closed=False)
            assert result.output('dataset').assessment.status == 'unknown'
            claims = box.evidence.qualifications(reference).claims
            assert not any(claim.kind in {'coverage_evaluated', 'expected_coverage'} and claim.outcome == 'pass'
                for claim in claims)
            assert not assess(box, goal, page, allow_partial=False).no_work
            assert not assess(box, goal, page, allow_partial=True).no_work
