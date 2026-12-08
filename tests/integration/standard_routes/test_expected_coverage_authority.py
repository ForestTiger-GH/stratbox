"""A closed independent expectation becomes an exact accepted coverage proof."""
from dataclasses import replace
from datetime import datetime, timezone

from stratbox.actions.catalog.domains import DomainCatalog
from stratbox.core.storage.evidence.store import StateEvidenceStore
from stratbox.core.observability.projections.source_state import SourceStateIndex
from stratbox.core.storage.filestore import LocalFileStore
from stratbox.core.storage.source_state import SQLiteSourceState
from stratbox.sdk import StrategyBox
from stratbox.shared.data.assessment import Assessment
from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.data.datasets.models import SourceDataset
from stratbox.shared.data.expectations import ExpectationSet
from stratbox.shared.data.processing import (
    ProcessingGoal, ProcessingRequirement, ProcessingPolicy, ReferenceAvailability, retained_reference_identity,
)
from stratbox.shared.data.selection import ObservationQuery, observation_member_key

SOURCE = 'fixture.coverage'
GRAIN = ('subject', 'metric', 'period')


def inputs(*, closed=True, complete=True):
    rows = ({'subject': 'A', 'metric': 'debt', 'period': '2026-01-01', 'value': 10},
            {'subject': 'B', 'metric': 'debt', 'period': '2026-01-01', 'value': 20})
    expected = ExpectationSet(SOURCE, 'independent.fixture.census',
        tuple(observation_member_key(row, SOURCE, GRAIN) for row in rows), closed=closed)
    data = SourceDataset(SOURCE, rows if complete else rows[:1], issue_id='2026-01-01', assessment=Assessment('complete'))
    query = ObservationQuery(expectation=expected, expectation_grain=GRAIN)
    return data, query, expected


def test_standard_sdk_selection_commits_exact_coverage_claim_and_full_proof():
    data, query, expected = inputs()
    with StrategyBox(domains=DomainCatalog({})) as box:
        result = box.invoke('command.observations.select', inputs={'dataset': data, 'query': query})
        assert result.outcome == 'succeeded', result.diagnostic_codes
        ref = result.accepted_use('dataset')
        claims = tuple(claim for claim in box.evidence.qualifications(ref).claims if claim.kind == 'expected_coverage')
        assert len(claims) == 1 and claims[0].subject.accepted_use == ref
        assert claims[0].scope.key == expected.identity and claims[0].outcome == 'pass'
        proof = box.evidence.proof(claims[0].proof_ref)
        assert proof['expectation'] == expected
        assert proof['evaluation'].phase == 'accepted' and proof['evaluation'].status == 'complete'
        assert proof['evaluation'].expectation_identity == expected.identity
        assert claims[0].basis_identity == proof['basis'].identity
        assert len(proof['actual']) == 2
        # Membership proves this finite request without certifying source science.
        assert not any(claim.kind == 'valid_observations' for claim in box.evidence.qualifications(ref).claims)


def test_open_or_partial_expectation_cannot_establish_complete_accepted_coverage():
    for closed, complete in ((False, True), (True, False)):
        data, query, _ = inputs(closed=closed, complete=complete)
        with StrategyBox(domains=DomainCatalog({})) as box:
            result = box.invoke('command.observations.select', inputs={'dataset': data, 'query': query})
            assert result.outcome == 'succeeded', result.diagnostic_codes
            ref = result.accepted_use('dataset')
            claims = box.evidence.qualifications(ref).claims
            assert not any(claim.kind == 'expected_coverage' and claim.outcome == 'pass' for claim in claims)
            assert not result.output('dataset').assessment.complete


def test_retained_exact_coverage_reuse_resolves_the_canonical_proof(tmp_path):
    data, query, expected = inputs()
    journal = StateEvidenceStore.memory()
    with SQLiteSourceState(tmp_path / 'state.sqlite') as state:
        providers = {'filestore': LocalFileStore(str(tmp_path / 'objects')), 'source_state': state}
        with StrategyBox(domains=DomainCatalog({}), store=journal, providers=providers) as box:
            basis = fingerprint(box.processing_basis('command.observations.select', inputs={'dataset': data, 'query': query}))
            selected = box.invoke('command.observations.select', inputs={'dataset': data, 'query': query})
            assert selected.outcome == 'succeeded', selected.diagnostic_codes
            ref = selected.accepted_use('dataset')
            retained = box.invoke('operation.dataset.retain', inputs={'dataset': selected.output('dataset'), 'destination': 'datasets'})
            assert retained.outcome == 'succeeded', retained.diagnostic_codes
            SourceStateIndex(state).advance(journal.journal, evidence=journal.evidence, reconcile_capacity=journal.capacity.reconcile_projection_capacity)
            snapshot = box.state.read((SOURCE,), accepted_ids=(ref.accepted_value_id,))
            output = next(value for value in snapshot.results if value.accepted_use_ref == ref)
            key = next(link.key for link in snapshot.matching_links if link.accepted_value_id == ref.accepted_value_id)
            requirement = ProcessingRequirement('observations', basis, expectation_identity=expected.identity,
                currentness='not_required')
            goal = ProcessingGoal(key, (requirement,))
            instant = datetime.now(timezone.utc)
            policy = ProcessingPolicy(availability=(ReferenceAvailability(
                retained_reference_identity(output.retained_reference), instant, 'available'),))
            result = box.assess_processing(goal, state=snapshot, policy=policy, evaluation_time=instant)
            assert result.outcome == 'succeeded', result.diagnostic_codes
            assessment = result.output('assessment')
            assert assessment.no_work and assessment.decisions[0].accepted_use == ref
            # An equal-size alternative census cannot borrow this exact proof.
            other = replace(expected, basis_identity='other.independent.census')
            result = box.assess_processing(replace(goal, requirements=(replace(requirement,
                expectation_identity=other.identity),)), state=snapshot, policy=policy, evaluation_time=instant)
            assert result.outcome == 'succeeded', result.diagnostic_codes
            assert not result.output('assessment').no_work
