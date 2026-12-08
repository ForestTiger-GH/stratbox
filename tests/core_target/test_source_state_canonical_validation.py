"""A self-consistent derived checkpoint still needs exact canonical evidence."""
from dataclasses import replace
from datetime import datetime, timezone
from types import SimpleNamespace

import pytest

from stratbox.core.storage.evidence.store import StateEvidenceStore
from stratbox.core.observability.projections.source_state import SourceStateIndex, project_page
from stratbox.core.storage.source_state import MemorySourceState, SQLiteSourceState, SourceStateRetention
from stratbox.core.storage.source_state.errors import SourceStateCapacityExceeded
from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.data.materials.acquisition import FetchEvidence
from stratbox.shared.data.processing import SourceStateKey
from stratbox.shared.data.source_context import SourceCoordinate, SourceUse
from stratbox.shared.data.state_evidence import AcceptedUseRef
from stratbox.shared.identity import ByteIdentity


def commit(acceptance, identity='accepted', *, source='source', observation=None, **changes):
    record = {'accepted_value_id': identity, 'value_identity': identity + '-value',
        'producer_action_id': 'command.fixture', 'producer_authority': 'none',
        'data_stage': 'raw', 'output_name': 'material', 'processing_basis': ('rules',),
        'source_uses': (SourceUse(SourceCoordinate(source)),), **changes}
    if observation is not None:
        record.update(observation=observation, acquisition_evidence_id=observation['evidence_identity'],
            producer_authority='acquisition')
    return acceptance.commit_acceptance(commit_id=identity, run_id='fixture', records=(record,))


def observed(source='source', observation_id='observed'):
    evidence = FetchEvidence('request', datetime(2026, 1, 1, tzinfo=timezone.utc), 200,
        ByteIdentity.of(b'value'), observation_id=observation_id)
    return {'source_id': source, 'observation_id': observation_id, 'observed_at': evidence.observed_at,
        'comparison_scope': 'bytes', 'evidence_identity': fingerprint(evidence),
        'material_identity': evidence.material_identity, 'acquisition_evidence': evidence}


@pytest.fixture(params=['memory', 'sqlite'])
def state(request, tmp_path):
    with (MemorySourceState() if request.param == 'memory' else SQLiteSourceState(tmp_path / 'state.sqlite')) as state:
        yield state


def test_canonical_validation_checks_retained_rows_after_history_discard(state):
    owner = StateEvidenceStore.memory()
    journal = owner.journal
    commit(owner.acceptance, 'old')
    commit(owner.acceptance, 'latest')
    SourceStateIndex(state).advance(journal, evidence=owner.evidence,
        reconcile_capacity=owner.capacity.reconcile_projection_capacity)
    state.maintain(stream_id=journal.stream_id, policy=SourceStateRetention(2, 'discard', 20))
    assert state.result(AcceptedUseRef(journal.stream_id, 'old', 'old-value')) is None
    assert state.validate_against(journal, evidence=owner.evidence)


def test_self_consistent_fabricated_accepted_id_is_rejected(state):
    owner = StateEvidenceStore.memory()
    journal = owner.journal
    commit(owner.acceptance)
    page = journal.read_page()
    batch = project_page(page, owner.evidence)
    summary = replace(batch.results[0], accepted_value_id='fabricated',
        accepted_use_ref=AcceptedUseRef(journal.stream_id, 'fabricated', 'accepted-value'))
    links = tuple(replace(link, accepted_value_id='fabricated',
        link_id=fingerprint(('fabricated', link.ordinal, link.source_use_id))) for link in batch.links)
    state.apply_page(page, replace(batch, results=(summary,), links=links))
    assert state.validate_integrity()
    with pytest.raises(ValueError, match='accepted_use_missing|canonical_conflict'):
        state.validate_against(journal, evidence=owner.evidence)


def test_real_accepted_id_cannot_rebind_its_exact_source_coordinate(state):
    owner = StateEvidenceStore.memory()
    journal = owner.journal
    fact = commit(owner.acceptance)
    record = dict(next(owner.evidence.acceptance_records(fact)))
    record['source_uses'] = (SourceUse(SourceCoordinate('fabricated-source')),)
    page = journal.read_page()
    batch = project_page(page, SimpleNamespace(acceptance_records=lambda _fact: (record,)))
    state.apply_page(page, batch)
    assert state.validate_integrity()
    with pytest.raises(ValueError, match='source_state.canonical_conflict'):
        state.validate_against(journal, evidence=owner.evidence)


def test_exact_representation_relation_cannot_be_redirected_to_equal_content(state):
    owner = StateEvidenceStore.memory()
    journal = owner.journal
    commit(owner.acceptance, 'first', value_identity='same-content')
    commit(owner.acceptance, 'second', value_identity='same-content')
    commit(owner.acceptance, 'encoding', represents_accepted_id='first', represents_value_identity='same-content')
    page = journal.read_page()
    batch = project_page(page, owner.evidence)
    original = batch.representations[0]
    redirect = (fingerprint(('encoding', 'second', None)), 'encoding', 'second', *original[3:])
    state.apply_page(page, replace(batch, representations=(redirect,)))
    assert state.validate_integrity()
    with pytest.raises(ValueError, match='source_state.canonical_conflict'):
        state.validate_against(journal, evidence=owner.evidence)


@pytest.mark.parametrize('forgery', ['orphan', 'other-proof', 'foreign-realm'])
def test_observation_requires_its_exact_committed_proof(state, forgery):
    owner = StateEvidenceStore.memory()
    journal = owner.journal
    commit(owner.acceptance, observation=observed())
    commit(owner.acceptance, 'other', observation=observed('other-source', 'other-observation'))
    page = journal.read_page()
    batch = project_page(page, owner.evidence)
    value = batch.observations[0]
    if forgery == 'orphan':
        details = observed('fabricated-source')
        reference = owner._backend.objects.put('source.observation', {'observation': details,
            'accepted_use_ref': AcceptedUseRef(journal.stream_id, 'accepted', 'accepted-value')})
        value = replace(value, key=SourceStateKey('fabricated-source', ''), evidence_ref=reference)
    elif forgery == 'other-proof':
        value = replace(value, evidence_ref=batch.observations[1].evidence_ref)
    else:
        value = replace(value, evidence_ref=replace(value.evidence_ref, realm='another-stream'))
    state.apply_page(page, replace(batch, observations=(value, *batch.observations[1:])))
    assert state.validate_integrity()
    with pytest.raises(ValueError, match=r'source_state.canonical_conflict|evidence\.'):
        state.validate_against(journal, evidence=owner.evidence)


def test_retirement_suffix_must_replay_before_validation_and_preserves_observation_proof(state):
    owner = StateEvidenceStore.memory()
    journal = owner.journal
    commit(owner.acceptance, observation=observed())
    SourceStateIndex(state).advance(journal, evidence=owner.evidence,
        reconcile_capacity=owner.capacity.reconcile_projection_capacity)
    assert state.validate_against(journal, evidence=owner.evidence)
    owner.retire_accepted((AcceptedUseRef(journal.stream_id, 'accepted', 'accepted-value'),))
    with pytest.raises(ValueError, match='source_state.canonical_cut_incomplete'):
        state.validate_against(journal, evidence=owner.evidence)
    SourceStateIndex(state).advance(journal, evidence=owner.evidence,
        reconcile_capacity=owner.capacity.reconcile_projection_capacity)
    journal.prune(2)
    owner.retire_group('accepted')
    owner.collect_objects(limit=100, max_scan=1000)
    assert state.read(('source',), stream_id=journal.stream_id).observations
    assert state.validate_against(journal, evidence=owner.evidence)


def test_canonical_validation_enforces_finite_admission(state):
    owner = StateEvidenceStore.memory()
    journal = owner.journal
    commit(owner.acceptance)
    SourceStateIndex(state).advance(journal, evidence=owner.evidence,
        reconcile_capacity=owner.capacity.reconcile_projection_capacity)
    with pytest.raises(SourceStateCapacityExceeded) as error:
        state.validate_against(journal, evidence=owner.evidence, max_records=1)
    assert error.value.dimension == 'validation_records'
    with pytest.raises(SourceStateCapacityExceeded) as error:
        state.validate_against(journal, evidence=owner.evidence, max_bytes=1)
    assert error.value.dimension == 'validation_bytes'
    with pytest.raises(SourceStateCapacityExceeded) as error:
        state.validate_against(journal, evidence=owner.evidence, max_object_bytes=1)
    assert error.value.dimension == 'validation_object_bytes'


def test_generic_observation_defaults_remain_verifiable_after_fact_pruning(state):
    owner = StateEvidenceStore.memory()
    journal = owner.journal
    owner.record_source_observation(run_id='observed', data={'source_id': 'source', 'evidence_identity': 'fixture'})
    SourceStateIndex(state).advance(journal, evidence=owner.evidence,
        reconcile_capacity=owner.capacity.reconcile_projection_capacity)
    journal.prune(1)
    owner.collect_objects(limit=100, max_scan=1000)
    assert state.validate_against(journal, evidence=owner.evidence)


def test_observation_cannot_claim_a_different_committed_ordering_sequence(state):
    owner = StateEvidenceStore.memory()
    journal = owner.journal
    commit(owner.acceptance, observation=observed())
    journal.append(kind='command.completed', run_id='other')
    page = journal.read_page()
    batch = project_page(page, owner.evidence)
    state.apply_page(page, replace(batch, observations=(replace(batch.observations[0], sequence=2),)))
    assert state.validate_integrity()
    with pytest.raises(ValueError, match='source_state.canonical_conflict'):
        state.validate_against(journal, evidence=owner.evidence)


def test_active_result_remains_verifiable_after_its_commit_fact_is_pruned(state):
    owner = StateEvidenceStore.memory()
    journal = owner.journal
    commit(owner.acceptance)
    SourceStateIndex(state).advance(journal, evidence=owner.evidence,
        reconcile_capacity=owner.capacity.reconcile_projection_capacity)
    journal.prune(1)
    assert state.validate_against(journal, evidence=owner.evidence)


def test_validation_total_budget_charges_shared_proof_reads_before_hydration(state):
    owner = StateEvidenceStore.memory()
    journal = owner.journal
    basis = tuple(f'{index:04d}' + 'x' * 500 for index in range(1000))
    commit(owner.acceptance, processing_basis=basis)
    SourceStateIndex(state).advance(journal, evidence=owner.evidence,
        reconcile_capacity=owner.capacity.reconcile_projection_capacity)
    original, read_bytes = owner.evidence.read_object, []
    def read(reference, **options):
        read_bytes.append(reference.size)
        return original(reference, **options)
    evidence = SimpleNamespace(
        accepted_summary=owner.evidence.accepted_summary, accepted_fact=owner.evidence.accepted_fact,
        resolve_fact=owner.evidence.resolve_fact, read_object=read)

    with pytest.raises(SourceStateCapacityExceeded) as error:
        state.validate_against(journal, evidence=evidence, max_bytes=state.storage_usage()['hot_bytes'] + 10000)
    assert error.value.dimension == 'validation_bytes'
    assert sum(read_bytes) < 10000
    assert state.validate_integrity()
