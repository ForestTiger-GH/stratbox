"""Future projection charges bound actual writes and survive the ack boundary."""
from datetime import datetime, timezone
from types import SimpleNamespace

import pytest

from stratbox.core.storage.evidence.store import StateEvidenceStore
from stratbox.core.observability.projections.source_state import SourceStateIndex
from stratbox.core.runtime.source_projection import bind_source_state
from stratbox.core.storage.source_state import MemorySourceState, SQLiteSourceState
from stratbox.core.storage.source_state.errors import SourceStateCapacityExceeded
from stratbox.shared.data.source_context import SourceCoordinate, SourceUse


def commit(acceptance, identity, *, uses=1, **changes):
    return acceptance.commit_acceptance(commit_id=identity, run_id='reservation-fixture', records=({
        'accepted_value_id': identity, 'value_identity': identity + '-value',
        'producer_action_id': 'command.fixture', 'producer_authority': 'none',
        'data_stage': 'raw', 'output_name': 'material', 'processing_basis': ('rules',),
        'source_uses': tuple(SourceUse(SourceCoordinate('source-' + str(number))) for number in range(uses)),
        **changes,
    },))


@pytest.fixture(params=['memory', 'sqlite'])
def state(request, tmp_path):
    with (MemorySourceState() if request.param == 'memory' else SQLiteSourceState(tmp_path / 'state.sqlite')) as value:
        yield value


@pytest.mark.parametrize('uses', [1, 50, 4000])
def test_candidate_charge_covers_actual_unique_rows_without_repeating_proof(state, uses):
    with StateEvidenceStore.memory() as owner:
        journal = owner.journal
        fact = commit(owner.acceptance, 'first', uses=uses, processing_basis=tuple('rule-' + str(n) for n in range(1000)))
        before = state.projection_capacity(journal.stream_id)
        journal_before = journal.checkpoint()
        charge = state.projection_delta(fact, records=owner.evidence.acceptance_records(fact))
        assert charge['records'] == 1 + 3 * uses
        assert charge['max_record_bytes'] <= 4096
        assert state.projection_capacity(journal.stream_id) == before
        assert journal.checkpoint() == journal_before
        SourceStateIndex(state).advance(journal, evidence=owner.evidence,
            reconcile_capacity=owner.capacity.reconcile_projection_capacity)
        after = state.projection_capacity(journal.stream_id)
        assert after['hot_records'] <= before['hot_records'] + before['checkpoint_records'] + charge['records']
        assert after['hot_bytes'] <= before['hot_bytes'] + before['checkpoint_bytes'] + charge['bytes']
        assert after['checkpoint_records'] == 0
        assert after['hot_bytes'] + after['checkpoint_bytes'] == charge['bytes'] + state.max_record_bytes
        assert state.validate_integrity()


def test_existing_coordinates_and_fold_updates_release_conservative_headroom(state):
    with StateEvidenceStore.memory() as owner:
        journal = owner.journal
        first = commit(owner.acceptance, 'first', uses=10)
        first_charge = state.projection_delta(first, records=owner.evidence.acceptance_records(first))
        SourceStateIndex(state).advance(journal, evidence=owner.evidence,
            reconcile_capacity=owner.capacity.reconcile_projection_capacity)
        before = state.projection_capacity(journal.stream_id)
        second = commit(owner.acceptance, 'second', uses=10)
        charge = state.projection_delta(second, records=owner.evidence.acceptance_records(second))
        assert charge['records'] == first_charge['records']
        SourceStateIndex(state).advance(journal, evidence=owner.evidence,
            reconcile_capacity=owner.capacity.reconcile_projection_capacity)
        after = state.projection_capacity(journal.stream_id)
        # Ten existing coordinates and ten current pointers are updated/reused.
        assert after['hot_records'] - before['hot_records'] == 11
        assert after['hot_records'] - before['hot_records'] < charge['records']
        assert after['hot_bytes'] - before['hot_bytes'] <= charge['bytes'] + before['checkpoint_bytes']


def test_session_only_reported_member_keeps_canonical_sibling_and_capacity_cut_exact(state):
    with StateEvidenceStore.memory() as owner:
        journal = owner.journal
        bind_source_state(owner, state)
        fact = owner.acceptance.commit_acceptance(commit_id='mixed', run_id='fixture', records=({
            'accepted_value_id': 'graph', 'value_identity': 'graph-value',
            'producer_action_id': 'command.fixture', 'producer_authority': 'none',
            'data_stage': None, 'output_name': 'graph',
            'source_uses': (SourceUse(SourceCoordinate('source')),),
        }, {
            'output_name': 'state', 'output_authority_epoch': 2,
            'output_disposition': 'accepted', 'producer_outcome': 'succeeded',
            'output_role': 'data', 'payload_status': 'session_only',
            'value_kind': 'fixture:NativeState',
        }))
        records = tuple(owner.evidence.acceptance_records(fact))
        assert {record['record_ref'].kind for record in records} == {'accepted.record', 'output.record'}
        assert fact.data['member_count'] == 2 and fact.data['accepted_count'] == 1
        assert state.projection_delta(fact, records=records)['records'] == 4
        assert owner.usage()['pending_projection_records'] == 4
        SourceStateIndex(state).advance(journal, evidence=owner.evidence,
            reconcile_capacity=owner.capacity.reconcile_projection_capacity)
        page = state.read(('source',), stream_id=journal.stream_id)
        assert page.complete and [value.accepted_value_id for value in page.results] == ['graph']
        assert len(page.matching_links) == 1
        assert state.storage_usage()['logical_rows']['result_index'] == 1
        assert journal.checkpoint().consumers['source-state'] == fact.sequence
        assert owner.usage()['pending_projection_records'] == 0
        assert state.validate_against(journal, evidence=owner.evidence)


@pytest.mark.parametrize('change', ('accepted_record', 'partial_identity', 'retained_payload', 'missing_kind'))
def test_missing_canonical_identity_never_becomes_a_session_only_projection_escape(state, change):
    from stratbox.core.observability.projections.source_state import project_page
    with StateEvidenceStore.memory() as owner:
        journal = owner.journal
        fact = commit(owner.acceptance, 'canonical')
        original = tuple(owner.evidence.acceptance_records(fact))[0]
        transient = {'record_ref': owner._backend.objects.put('output.record', {}),
            'output_disposition': 'accepted', 'producer_outcome': 'succeeded',
            'output_authority_epoch': 2, 'payload_status': 'session_only', 'value_kind': 'fixture:NativeState'}
        if change == 'accepted_record':
            transient['record_ref'] = original['record_ref']
        elif change == 'partial_identity':
            transient['accepted_value_id'] = 'canonical'
        elif change == 'retained_payload':
            transient['value_payload_ref'] = owner._backend.objects.put('value.payload', {})
        else:
            transient.pop('value_kind')
        resolver = SimpleNamespace(acceptance_records=lambda _: (original, transient))
        before = state.projection_capacity(journal.stream_id)
        with pytest.raises(ValueError, match='source_state.manifest_invalid'):
            project_page(journal.read_page(), resolver)
        assert state.projection_capacity(journal.stream_id) == before
        assert journal.checkpoint().consumers == {}


def test_observation_pointer_and_nonsemantic_terminal_cursor_have_separate_costs(state):
    with StateEvidenceStore.memory() as owner:
        journal = owner.journal
        observed = owner.record_source_observation(run_id='fixture', data={
            'source_id': 'source', 'observation_id': 'observation', 'evidence_identity': 'proof',
            'observed_at': datetime(2026, 1, 1, tzinfo=timezone.utc),
        })
        before = state.projection_capacity(journal.stream_id)
        charge = state.projection_delta(observed, data=owner.evidence.resolve_fact(observed).data)
        assert charge['records'] == 2
        terminal = journal.append(kind='run.failed', run_id='fixture')
        assert state.projection_delta(terminal) == {'records': 0, 'bytes': 0, 'max_record_bytes': 0}
        SourceStateIndex(state).advance(journal, evidence=owner.evidence,
            reconcile_capacity=owner.capacity.reconcile_projection_capacity)
        after = state.projection_capacity(journal.stream_id)
        assert after['hot_records'] == 3
        assert after['hot_bytes'] <= charge['bytes'] + before['checkpoint_bytes']
        assert after['applied_through'] == terminal.sequence


def test_oversized_future_row_refuses_estimate_without_changing_either_owner(state):
    with StateEvidenceStore.memory() as owner:
        journal = owner.journal
        fact = commit(owner.acceptance, 'large', source_uses=(SourceUse(SourceCoordinate('s' * 4000)),))
        before = state.projection_capacity(journal.stream_id)
        checkpoint = journal.checkpoint()
        with pytest.raises(SourceStateCapacityExceeded) as caught:
            state.projection_delta(fact, records=owner.evidence.acceptance_records(fact))
        assert caught.value.dimension == 'record_bytes'
        assert caught.value.required > caught.value.limit == 4096
        assert state.projection_capacity(journal.stream_id) == before
        assert journal.checkpoint() == checkpoint


def test_projection_charge_release_waits_for_durable_ack_and_recovers_lost_ack(state):
    with StateEvidenceStore.memory() as owner:
        journal = owner.journal
        bind_source_state(owner, state)
        fact = commit(owner.acceptance, 'accepted')
        pending = owner.usage()['pending_projection_records']
        assert pending > 0
        snapshots = []

        def reconcile(snapshot):
            snapshots.append(snapshot)
            owner.capacity.reconcile_projection_capacity(snapshot)

        def fail_ack(consumer, page):
            raise OSError('lost durable acknowledgement')

        history = SimpleNamespace(checkpoint=journal.checkpoint, read_page=journal.read_page,
            register_consumer=journal.register_consumer, acknowledge=fail_ack)
        with pytest.raises(OSError):
            SourceStateIndex(state).advance(history, evidence=owner.evidence, reconcile_capacity=reconcile)
        assert state.checkpoint(journal.stream_id).applied_through == fact.sequence
        assert journal.checkpoint().consumers['source-state'] == 0
        assert owner.usage()['pending_projection_records'] == pending
        assert not snapshots
        committed_usage = state.storage_usage()['hot_bytes']
        SourceStateIndex(state).advance(journal, evidence=owner.evidence, reconcile_capacity=reconcile)
        assert journal.checkpoint().consumers['source-state'] == fact.sequence
        assert len(snapshots) == 1 and snapshots[0]['applied_through'] == fact.sequence
        assert owner.usage()['pending_projection_records'] == 0
        assert state.storage_usage()['hot_bytes'] == committed_usage
