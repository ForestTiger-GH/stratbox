"""Sustained observation maintenance preserves current coverage and ledger proof."""
from datetime import datetime, timedelta, timezone

import pytest

from stratbox.core.storage.evidence.store import StateEvidenceStore
from stratbox.core.observability.projections.source_state import SourceStateIndex
from stratbox.core.storage.source_state import SQLiteSourceState, SourceStateRetention
from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.data.materials.acquisition import FetchEvidence
from stratbox.shared.data.state_evidence import AcceptedUseRef, AuthorityQuery
from stratbox.shared.identity import ByteIdentity
from test_source_state_projection import accepted


def poll(journal, number):
    evidence = FetchEvidence('request', datetime(2026, 1, 1, tzinfo=timezone.utc) + timedelta(seconds=number),
        200, ByteIdentity.of(b'unchanged'), observation_id=str(number))
    accepted(journal, command='command.material.fetch', accepted_id='poll-' + str(number),
        value_id=fingerprint(evidence), output='evidence', uses=(), acquisition_evidence_id=fingerprint(evidence),
        observation={'source_id': 's', 'issue_id': 'issue', 'asset_id': 'main',
            'observation_id': str(number), 'observed_at': evidence.observed_at,
            'evidence_identity': fingerprint(evidence), 'material_identity': evidence.material_identity,
            'acquisition_evidence': evidence})
    return fingerprint(evidence)


def maintain(store, journal, disposition, *, limit=4, **kwargs):
    results = []
    while True:
        report = store.maintain(stream_id=journal.journal.stream_id,
            policy=SourceStateRetention(journal.journal.checkpoint().tail, disposition, limit, **kwargs))
        assert report.records + report.source_links + report.representations + report.coordinates + report.retired_current <= limit
        results.append(report)
        if not report.has_more:
            return results
        assert len(results) < 100


def proof(journal, number, identity):
    return journal.evidence.authority(AuthorityQuery('acquisition', identity,
        AcceptedUseRef(journal.journal.stream_id, 'poll-' + str(number), identity))).authorized


def test_sustained_unchanged_polling_archives_under_a_small_hot_limit(tmp_path):
    journal = StateEvidenceStore.memory()
    with SQLiteSourceState(tmp_path / 'state.sqlite', max_records=5) as store:
        index, ids = SourceStateIndex(store), []
        for number in range(40):
            ids.append(poll(journal, number))
            index.advance(journal.journal, evidence=journal.evidence, reconcile_capacity=journal.capacity.reconcile_projection_capacity)
            maintain(store, journal, 'archive')
            assert store.storage_usage()['hot_records'] == 3  # observation, current pointer, checkpoint
            assert journal.journal.checkpoint().consumers['source-state'] == number + 1
        current = store.read(('s',), stream_id=journal.journal.stream_id)
        history = store.read(('s',), stream_id=journal.journal.stream_id, view='history')
        assert current.complete and len(current.observations) == 1
        assert history.complete and len(history.observations) == 40
        assert all(proof(journal, number, identity) for number, identity in enumerate(ids))
        assert store.storage_usage()['archive_records'] == 79
        store.export_checkpoint(tmp_path / 'snapshot.sqlite')
    with SQLiteSourceState(tmp_path / 'snapshot.sqlite') as restored:
        assert restored.validate_integrity()
        assert len(restored.read(('s',), stream_id=journal.journal.stream_id, view='history').observations) == 40


def test_declared_history_retirement_bounds_derived_rows_without_revoking_ledger(tmp_path):
    journal = StateEvidenceStore.memory()
    with SQLiteSourceState(tmp_path / 'state.sqlite', max_records=5) as store:
        index, first = SourceStateIndex(store), None
        for number in range(60):
            identity = poll(journal, number)
            first = first or identity
            index.advance(journal.journal, evidence=journal.evidence, reconcile_capacity=journal.capacity.reconcile_projection_capacity)
            maintain(store, journal, 'discard')
            assert store.storage_usage()['hot_records'] == 3
            assert store.storage_usage()['archive_records'] == 0
            assert proof(journal, number, identity)
        current = store.read(('s',), stream_id=journal.journal.stream_id)
        history = store.read(('s',), stream_id=journal.journal.stream_id, view='history')
        assert current.complete and current.history_retained_after == 60
        assert not history.complete and history.history_retained_after == 60
        assert proof(journal, 0, first)
        assert store.storage_usage()['physical_bytes']['database'] > 0


def test_archive_capacity_failure_rolls_back_entire_maintenance_batch(tmp_path):
    journal = StateEvidenceStore.memory()
    with SQLiteSourceState(tmp_path / 'state.sqlite', max_archive_records=1) as store:
        for number in range(2):
            poll(journal, number)
        SourceStateIndex(store).advance(journal.journal, evidence=journal.evidence, reconcile_capacity=journal.capacity.reconcile_projection_capacity)
        before = store.recovery_metadata()
        with pytest.raises(ValueError, match='source_state.capacity_exhausted') as failure:
            maintain(store, journal, 'archive', limit=10)
        assert failure.value.context['dimension'].startswith('archive_')
        assert before == store.recovery_metadata()
        assert len(store.read(('s',), stream_id=journal.journal.stream_id, view='history').observations) == 2


def test_explicit_accepted_pin_survives_retirement_and_cold_history_is_retirable(tmp_path):
    journal = StateEvidenceStore.memory()
    with SQLiteSourceState(tmp_path / 'state.sqlite') as store:
        first = poll(journal, 0)
        poll(journal, 1)
        SourceStateIndex(store).advance(journal.journal, evidence=journal.evidence, reconcile_capacity=journal.capacity.reconcile_projection_capacity)
        maintain(store, journal, 'archive')
        ref = AcceptedUseRef(journal.journal.stream_id, 'poll-0', first)
        maintain(store, journal, 'discard', protected_accepted_ids=('poll-0',))
        assert store.result(ref) is not None
        assert len(store.read(('s',), stream_id=journal.journal.stream_id, view='history').observations) == 1
        maintain(store, journal, 'discard')
        assert store.result(ref) is None and proof(journal, 0, first)


def test_reported_and_diagnostic_ports_cannot_create_reusable_scientific_state(tmp_path):
    journal = StateEvidenceStore.memory()
    for disposition, role in (('reported', 'data'), ('accepted', 'diagnostic')):
        accepted(journal, accepted_id=disposition + role, output_disposition=disposition, output_role=role)
    with SQLiteSourceState(tmp_path / 'state.sqlite') as store:
        SourceStateIndex(store).advance(journal.journal, evidence=journal.evidence, reconcile_capacity=journal.capacity.reconcile_projection_capacity)
        assert not store.read(('s',), stream_id=journal.journal.stream_id).results


def test_exact_observation_proof_remains_protected_in_archive_tier(tmp_path):
    from dataclasses import replace
    journal = StateEvidenceStore.memory()
    poll(journal, 0)
    poll(journal, 1)
    with SQLiteSourceState(tmp_path / 'state.sqlite') as state:
        SourceStateIndex(state).advance(journal.journal, evidence=journal.evidence, reconcile_capacity=journal.capacity.reconcile_projection_capacity)
        page = state.read(('s',), stream_id=journal.journal.stream_id, view='history')
        reference = page.observations[0].evidence_ref
        assert state.observation_proof_referenced(reference)
        maintain(state, journal, 'archive')
        assert state.observation_proof_referenced(reference)
        assert not state.observation_proof_referenced(replace(reference, realm='different-stream'))
        assert not state.observation_proof_referenced(replace(reference, kind='different.kind'))
        maintain(state, journal, 'discard')
        assert not state.observation_proof_referenced(reference)
