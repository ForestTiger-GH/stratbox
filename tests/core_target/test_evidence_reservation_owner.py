"""Admission, durable projection charges and rollback share one capacity owner."""
import os
from pathlib import Path
import subprocess
import sys

import pytest

from stratbox.core.runtime.source_projection import bind_source_state
from stratbox.core.storage.evidence.store import StateEvidenceStore
from stratbox.core.observability.projections.source_state import SourceStateIndex
from stratbox.core.storage.source_state import MemorySourceState, SQLiteSourceState
from stratbox.shared.data.source_context import SourceCoordinate, SourceUse


def commit(journal, name, **options):
    return journal.acceptance.commit_acceptance(commit_id=name, run_id='reservation-owner', records=({
        'accepted_value_id': name, 'value_identity': name + '-value',
        'producer_action_id': 'command.fixture', 'producer_authority': 'none',
        'output_name': 'value', 'data_stage': 'raw',
        'source_uses': (SourceUse(SourceCoordinate('source')) ,),
    },), **options)


def test_live_reservation_identity_is_exact_and_release_remains_available_when_full():
    with StateEvidenceStore.memory(capacity=4) as journal:
        initial = journal.capacity.reserve_work('work', output_slots=0, service_only=True)
        assert journal.capacity.reserve_work('work', output_slots=0, service_only=True) == initial
        with pytest.raises(ValueError, match='reservation_conflict'):
            journal.capacity.reserve_work('work', output_slots=1)
        with pytest.raises(RuntimeError, match='capacity_exhausted'):
            journal.journal.append(kind='fixture', run_id='unreserved')
        for number in range(3):
            journal.journal.append(kind='fixture', run_id=str(number), reservation_id='work')
        with pytest.raises(RuntimeError, match='capacity_exhausted'):
            journal.journal.append(kind='fixture', run_id='consumed-minimum', reservation_id='work')
        journal.journal.append(kind='run.finished', run_id='final', reservation_id='work')
        assert journal.usage()['reserved_records'] == 0
        assert journal.usage()['work_reservations'] == 1
        assert journal.capacity.release_work('work')
        assert not journal.capacity.release_work('work')
        with pytest.raises(ValueError, match='reservation_missing'):
            journal.journal.append(kind='fixture', run_id='stale', reservation_id='work')


def test_prepared_payload_spends_own_cas_minimum_without_spending_competing_work():
    with StateEvidenceStore.memory(max_objects=8) as journal:
        journal.capacity.reserve_work('left', output_slots=1)
        journal.capacity.reserve_work('right', output_slots=1)
        journal.acceptance.prepare_value({'fixture': 'prepared payload'}, lease_id='left')
        usage = journal.usage()
        assert usage['objects'] == 1
        assert usage['reserved_objects'] == 7
        before_right = journal._backend._work_reservations.entries['right'][1]
        with pytest.raises(RuntimeError, match='capacity_exhausted'):
            journal.capacity.reserve_work('third', output_slots=1)
        assert journal._backend._work_reservations.entries['right'][1] == before_right
        journal.acceptance.release_prepared('left')
        journal.capacity.release_work('left')
        assert journal.usage()['reserved_objects'] == 4
        journal.capacity.release_work('right')


def test_exact_projection_backlog_refuses_before_claim_and_releases_after_applied_ack():
    with MemorySourceState(max_records=11) as state, StateEvidenceStore.memory() as journal:
        bind_source_state(journal, state)
        commit(journal, 'first')
        commit(journal, 'second')
        assert journal.usage()['pending_projection_records'] == 8
        cut = journal.journal.checkpoint()
        with pytest.raises(RuntimeError, match='projection_capacity_exhausted'):
            commit(journal, 'third')
        assert journal.journal.checkpoint() == cut
        assert journal.usage()['accepted_uses'] == 2
        assert journal.usage()['work_reservations'] == 0
        SourceStateIndex(state).advance(journal.journal, evidence=journal.evidence, reconcile_capacity=journal.capacity.reconcile_projection_capacity)
        assert journal.usage()['pending_projection_records'] == 0
        assert state.storage_usage()['hot_records'] == 7
        commit(journal, 'third')
        assert journal.usage()['pending_projection_records'] == 4


def test_failed_commit_restores_work_minimum_and_leaves_no_pending_projection(monkeypatch):
    with MemorySourceState() as state, StateEvidenceStore.memory() as journal:
        bind_source_state(journal, state)
        journal.capacity.reserve_work('work', output_slots=1)
        minimum = journal._backend._work_reservations.entries['work'][1]
        guard = journal._backend.ledger.capacity_guard
        def fail_after_staging():
            guard()
            raise OSError('lost before durable claim')
        monkeypatch.setattr(journal._backend.ledger, 'capacity_guard', fail_after_staging)
        with pytest.raises(OSError, match='before durable claim'):
            commit(journal, 'first', reservation_id='work')
        monkeypatch.setattr(journal._backend.ledger, 'capacity_guard', guard)
        usage = journal.usage()
        assert usage['records'] == usage['accepted_uses'] == usage['pending_projection_records'] == 0
        remaining = journal._backend._work_reservations.entries['work'][1]
        assert remaining.records == minimum.records
        assert remaining.accepted_uses == minimum.accepted_uses
        assert usage['objects'] > 0  # Published but uncommitted objects stay charged.
        assert remaining.objects < minimum.objects
        commit(journal, 'first', reservation_id='work')
        assert journal.usage()['pending_projection_records'] == 4
        journal.capacity.release_work('work')


@pytest.mark.parametrize('terminal_kind', ('work.finished', 'work.reused', 'work.consumer_finished'))
def test_excess_command_facts_leave_its_terminal_after_refusing_actual_acceptance(terminal_kind):
    with StateEvidenceStore.memory(capacity=8) as journal:
        journal.capacity.reserve_work('command', output_slots=1)
        for number in range(7):
            journal.journal.append(kind='stage.completed', run_id=str(number), reservation_id='command')
        assert journal.usage()['reserved_records'] == 1
        with pytest.raises(RuntimeError, match='capacity_exhausted'):
            commit(journal, 'refused', reservation_id='command')
        assert journal.usage()['accepted_uses'] == 0
        assert journal.usage()['reserved_records'] == 1
        journal.journal.append(kind=terminal_kind, run_id='terminal', reservation_id='command')
        assert journal.usage()['records'] == 8
        journal.capacity.release_work('command')


def test_foreign_projection_ack_cannot_release_the_bound_owners_backlog():
    with MemorySourceState() as state, MemorySourceState() as other, StateEvidenceStore.memory() as journal:
        bind_source_state(journal, state)
        commit(journal, 'first')
        with pytest.raises(ValueError, match='projection_cut_invalid'):
            SourceStateIndex(other).advance(journal.journal, evidence=journal.evidence, reconcile_capacity=journal.capacity.reconcile_projection_capacity)
        assert journal.usage()['pending_projection_records'] == 4
        assert state.projection_capacity(journal.journal.stream_id)['applied_through'] == 0
        assert journal.journal.checkpoint().consumers['source-state'] == 0
        journal.journal.archive(1)
        with pytest.raises(ValueError, match='consumer_lagging'):
            journal.journal.prune(1)
        SourceStateIndex(state).advance(journal.journal, evidence=journal.evidence, reconcile_capacity=journal.capacity.reconcile_projection_capacity)
        assert journal.journal.checkpoint().consumers['source-state'] == 1
        assert journal.usage()['pending_projection_records'] == 0


def test_admitted_terminal_and_settlement_service_need_no_new_object_at_full_cas():
    with StateEvidenceStore.memory(max_objects=5) as journal:
        journal.capacity.reserve_work('command', output_slots=1)
        commit(journal, 'fills-cas', reservation_id='command')
        assert journal.usage()['objects'] == 5
        journal.journal.append(kind='work.finished', run_id='first', reservation_id='command', data={
            'outcome': 'succeeded', 'diagnostic_refs': (), 'diagnostic_count': 0})
        journal.capacity.release_work('command')
        journal.capacity.reserve_work('plan', output_slots=0, service_only=True, settlement=True)
        for kind in ('run.admitted', 'run.started'):
            journal.journal.append(kind=kind, run_id='settlement', reservation_id='plan')
        journal.capacity.reserve_work('settle', output_slots=1, settlement=True)
        journal.journal.append(kind='work.started', run_id='settlement', reservation_id='settle', data={
            'dependency_count': 0, 'plan_identity': 'retained-plan'})
        journal.journal.append(kind='work.finished', run_id='settlement', reservation_id='settle', data={
            'outcome': 'failed', 'diagnostic_refs': ('existing-diagnostic',),
            'diagnostic_count': 1, 'diagnostic_details_complete': False})
        journal.capacity.release_work('settle')
        journal.journal.append(kind='run.finished', run_id='settlement', reservation_id='plan', data={'outcome': 'failed'})
        journal.capacity.release_work('plan')
        assert journal.usage()['objects'] == 5
        assert journal.usage()['work_reservations'] == 0


def test_service_pool_remains_available_through_the_final_plan_fact():
    with StateEvidenceStore.memory(capacity=20, max_record_bytes=4096, settlement_reserve_records=8) as journal:
        for number in range(12):
            journal.journal.append(kind='fixture', run_id=str(number))
        with pytest.raises(RuntimeError, match='capacity_exhausted'):
            journal.journal.append(kind='fixture', run_id='ordinary-full')
        with pytest.raises(RuntimeError, match='capacity_exhausted'):
            journal.capacity.reserve_work('ordinary', output_slots=1)
        journal.capacity.reserve_work('plan', output_slots=0, service_only=True, settlement=True)
        for kind in ('run.admitted', 'run.started'):
            journal.journal.append(kind=kind, run_id='settlement', reservation_id='plan')
        journal.capacity.reserve_work('command', output_slots=1, settlement=True)
        for kind in ('work.started', 'work.finished'):
            journal.journal.append(kind=kind, run_id='settlement', reservation_id='command')
        journal.capacity.release_work('command')
        journal.journal.append(kind='run.finished', run_id='settlement', reservation_id='plan')
        journal.capacity.release_work('plan')
        assert journal.usage()['records'] == 17
        assert journal.usage()['work_reservations'] == 0
        with pytest.raises(RuntimeError, match='capacity_exhausted'):
            journal.capacity.reserve_work('ordinary', output_slots=1)
        journal.journal.register_consumer('maintenance', after=17)
        journal.journal.archive(17)
        journal.journal.prune(17)
        journal.capacity.reserve_work('ordinary', output_slots=1)
        journal.capacity.release_work('ordinary')


def test_refilling_settlement_pool_preserves_previously_admitted_ordinary_work():
    with StateEvidenceStore.memory(capacity=20, max_record_bytes=4096, settlement_reserve_records=8) as journal:
        for number in range(8):
            journal.journal.append(kind='fixture', run_id=str(number))
        journal.capacity.reserve_work('ordinary', output_slots=1)
        journal.capacity.reserve_work('plan', output_slots=0, service_only=True, settlement=True)
        journal.journal.append(kind='run.admitted', run_id='settlement', reservation_id='plan')
        journal.journal.append(kind='run.started', run_id='settlement', reservation_id='plan')
        journal.capacity.reserve_work('command', output_slots=1, settlement=True)
        journal.journal.append(kind='work.started', run_id='settlement', reservation_id='command')
        journal.journal.append(kind='work.finished', run_id='settlement', reservation_id='command')
        journal.capacity.release_work('command')
        journal.journal.append(kind='run.finished', run_id='settlement', reservation_id='plan')
        journal.capacity.release_work('plan')
        with pytest.raises(RuntimeError, match='capacity_exhausted'):
            journal.capacity.reserve_work('new-ordinary', output_slots=0, service_only=True)
        journal.journal.append(kind='work.finished', run_id='earlier-ordinary', reservation_id='ordinary')
        journal.capacity.release_work('ordinary')
        assert journal.usage()['work_reservations'] == 0


def test_crash_releases_uncommitted_leases_but_keeps_committed_projection_charges(tmp_path):
    program = '''
import os, sys
from stratbox.core.runtime.source_projection import bind_source_state
from stratbox.core.storage.evidence.store import StateEvidenceStore
from stratbox.core.storage.source_state import SQLiteSourceState
from stratbox.shared.data.source_context import SourceCoordinate, SourceUse
root = sys.argv[1]
state = SQLiteSourceState(root + '/state.sqlite')
journal = StateEvidenceStore.open(root + '/journal')
bind_source_state(journal, state)
journal.capacity.reserve_work('process-work', output_slots=1)
journal.acceptance.commit_acceptance(commit_id='first', run_id='process', reservation_id='process-work', records=({
 'accepted_value_id':'first', 'value_identity':'first-value', 'output_name':'value', 'data_stage':'raw',
 'producer_action_id':'command.fixture', 'producer_authority':'none',
 'source_uses':(SourceUse(SourceCoordinate('source')),),
},))
os._exit(29)
'''
    result = subprocess.run([sys.executable, '-c', program, str(tmp_path)], check=False,
        env={**os.environ, 'PYTHONPATH': str(Path(__file__).resolve().parents[2] / 'src')}, timeout=20)
    assert result.returncode == 29
    with StateEvidenceStore.open(tmp_path / 'journal') as journal, SQLiteSourceState(tmp_path / 'state.sqlite') as state:
        assert journal.usage()['work_reservations'] == 0
        assert journal.usage()['pending_projection_records'] == 4
        assert journal.usage()['accepted_uses'] == 1
        bind_source_state(journal, state)
        assert journal.usage()['pending_projection_records'] == 0
        assert state.checkpoint(journal.journal.stream_id).applied_through == journal.journal.checkpoint().tail


def test_checkpoint_refuses_live_work_and_preserves_pending_charges_across_suffix(tmp_path):
    with MemorySourceState() as state, StateEvidenceStore.open(tmp_path / 'live') as live:
        bind_source_state(live, state)
        commit(live, 'first')
        live.capacity.reserve_work('busy', output_slots=0, service_only=True)
        with pytest.raises(ValueError, match='reservations_active'):
            live.export_checkpoint(tmp_path / 'rejected')
        assert not (tmp_path / 'rejected').exists()
        live.capacity.release_work('busy')
        live.export_checkpoint(tmp_path / 'saved')
        SourceStateIndex(state).advance(live.journal, evidence=live.evidence, reconcile_capacity=live.capacity.reconcile_projection_capacity)
        commit(live, 'second')
        with StateEvidenceStore.open(tmp_path / 'saved') as saved:
            assert saved.usage()['pending_projection_records'] == 4
            saved.import_suffix(live, after=1)
            assert saved.usage()['pending_projection_records'] == 8
            with MemorySourceState() as restored_state:
                bind_source_state(saved, restored_state)
                assert saved.usage()['pending_projection_records'] == 0
                assert restored_state.validate_against(saved.journal, evidence=saved.evidence)


def test_counter_forgery_is_detected_before_writable_or_readonly_admission(tmp_path):
    with StateEvidenceStore.open(tmp_path / 'journal') as journal:
        journal.journal.append(kind='fixture', run_id='first')
        journal._backend._db.execute("UPDATE ledger_usage SET records=0,bytes=0 WHERE name='facts'")
    with pytest.raises(ValueError, match='ledger_corrupt'):
        StateEvidenceStore.open(tmp_path / 'journal')
    with pytest.raises(ValueError, match='ledger_corrupt'):
        with StateEvidenceStore.checkpoint_view(tmp_path / 'journal'):
            pass
