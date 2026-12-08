"""Normalized replay, precise source links, atomic cursors and exact entrances."""
from dataclasses import replace
from datetime import datetime, timedelta, timezone

import pytest

from stratbox.core.storage.evidence.store import StateEvidenceStore
from stratbox.core.observability.projections.source_state import SourceStateIndex, project_page
from stratbox.core.storage.source_state import MemorySourceState, SQLiteSourceState
from stratbox.shared.data.assessment import Assessment
from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.data.materials.acquisition import FetchEvidence
from stratbox.shared.data.materials.carriers import ImmutableMaterialRef
from stratbox.shared.data.processing import SourceStateKey, SourceStateReadBudget
from stratbox.shared.data.source_context import SourceCoordinate, SourceUse
from stratbox.shared.data.state_evidence import AcceptedUseRef, AuthorityQuery
from stratbox.shared.identity import ByteIdentity


def use(source='s', body=b'original', **changes):
    return SourceUse(SourceCoordinate(source, issue_id='2026-01-01', asset_id='main', material_identity=ByteIdentity.of(body)),
        changes.get('input_role', 'source'), changes.get('qualification', 'verified'), changes.get('evidence_ref'))


def accepted(journal, *, command='command.observations.validate', accepted_id='accepted', value_id='value',
             output='dataset', uses=None, reference=None, **data):
    from stratbox.actions.catalog import standard_action_catalog
    declaration = standard_action_catalog().get(command)
    stage = declaration.data_stages.get(output)
    authority = declaration.logical_output.authority
    authority = getattr(authority, 'value', authority)
    if not isinstance(authority, str):
        authority = 'validation' if command == 'command.observations.validate' else (
            'acquisition' if command in {'command.material.fetch', 'command.material.receive'} else
            'delivered_acquisition' if command == 'command.material.read' else 'none')
    return journal.acceptance.commit_acceptance(commit_id=accepted_id, run_id='run', command_id=command, records=({
        'action_id': command, 'producer_action_id': command, 'producer_authority': authority,
        'data_stage': stage, 'accepted_value_id': accepted_id, 'value_identity': value_id, 'output_name': output,
        'output_disposition': 'accepted', 'output_role': 'data',
        'processing_basis': ('inputs', 'rules', 'build'), 'source_uses': (use(),) if uses is None else uses,
        'assessment': Assessment(), 'persistent': reference is not None, 'retained_reference': reference, **data},))


@pytest.fixture(params=['memory', 'sqlite'])
def store(request, tmp_path):
    value = MemorySourceState() if request.param == 'memory' else SQLiteSourceState(tmp_path / 'state.sqlite')
    yield value
    value.close()


def test_retained_encoded_dataset_is_an_exact_semantic_restart_entrance(store):
    journal = StateEvidenceStore.memory()
    accepted(journal, accepted_id='dataset', value_id='dataset-content')
    accepted(journal, command='command.value.encode', accepted_id='encoding', value_id='encoded-content',
        output='representation', represents_value_identity='dataset-content', represents_accepted_id='dataset')
    reference = ImmutableMaterialRef('objects/abc', ByteIdentity.of(b'encoded'), accepted_value_id='encoding',
        effect_id='stored', provider_scope='test')
    accepted(journal, command='command.artifact.commit', accepted_id='commit', output='reference', reference=reference)
    SourceStateIndex(store).advance(journal.journal, evidence=journal.evidence, reconcile_capacity=journal.capacity.reconcile_projection_capacity, page_limit=1)
    state = store.read(('s',), stream_id=journal.journal.stream_id, minimum_applied_through=3)
    semantic = next(value for value in state.results if value.accepted_value_id == 'dataset')
    assert state.complete and semantic.persistent and semantic.retained_reference == reference
    assert semantic.restore_via == 'command.value.decode'
    assert journal.journal.checkpoint().consumers['source-state'] == 3
    assert store.validate_integrity()


def test_equal_content_cannot_authorize_a_different_logical_result(store):
    journal = StateEvidenceStore.memory()
    accepted(journal, accepted_id='first', value_id='same', processing_basis=('one',))
    accepted(journal, accepted_id='second', value_id='same', processing_basis=('two',))
    reference = ImmutableMaterialRef('objects/value', ByteIdentity.of(b'value'), accepted_value_id='first')
    accepted(journal, command='command.artifact.commit', accepted_id='receipt', output='reference', reference=reference)
    SourceStateIndex(store).advance(journal.journal, evidence=journal.evidence, reconcile_capacity=journal.capacity.reconcile_projection_capacity)
    values = {value.accepted_value_id: value for value in store.read(('s',), stream_id=journal.journal.stream_id).results}
    assert values['first'].persistent and not values['second'].persistent


def test_authority_remains_in_canonical_ledger_and_never_comes_from_projection(store):
    journal = StateEvidenceStore.memory()
    accepted(journal, command='command.table.interpret', accepted_id='parser', certificate_ids=('forged',))
    accepted(journal, accepted_id='validator', certificate_ids=('valid',), trusted_source_uses=(use(),))
    SourceStateIndex(store).advance(journal.journal, evidence=journal.evidence, reconcile_capacity=journal.capacity.reconcile_projection_capacity)
    assert journal.evidence.authority(AuthorityQuery('validation_certificate', 'valid', AcceptedUseRef(journal.journal.stream_id, 'validator', 'value'))).authorized
    assert not journal.evidence.authority(AuthorityQuery('validation_certificate', 'forged', AcceptedUseRef(journal.journal.stream_id, 'parser', 'value'))).authorized
    assert journal.evidence.authority(AuthorityQuery('source_use', fingerprint(use()), AcceptedUseRef(journal.journal.stream_id, 'validator', 'value'), source_coordinate=use().coordinate)).authorized
    assert not hasattr(store, 'has_source_use')


def test_source_free_accepted_use_is_indexed_once_and_exactly_lookupable(store):
    journal = StateEvidenceStore.memory()
    accepted(journal, accepted_id='neutral', uses=(), value_id='neutral-value')
    SourceStateIndex(store).advance(journal.journal, evidence=journal.evidence, reconcile_capacity=journal.capacity.reconcile_projection_capacity)
    summary = store.result(AcceptedUseRef(journal.journal.stream_id, 'neutral', 'neutral-value'))
    assert summary.source_link_count == 0 and summary.accepted_value_id == 'neutral'
    assert not store.read(('s',), stream_id=journal.journal.stream_id).results


def test_observation_revisions_and_shared_evidence_are_compact(store):
    journal = StateEvidenceStore.memory()
    start = datetime(2026, 1, 1, tzinfo=timezone.utc)
    for number, body in enumerate((b'A', b'B', b'A')):
        evidence = FetchEvidence('request', start + timedelta(days=number), 200, ByteIdentity.of(body), observation_id=str(number))
        observation = {'source_id': 's', 'issue_id': '2026-01-01', 'asset_id': 'main',
            'observation_id': str(number), 'observed_at': evidence.observed_at,
            'comparison_scope': 'bytes', 'evidence_identity': fingerprint(evidence),
            'material_identity': evidence.material_identity, 'acquisition_evidence': evidence}
        for output in ('material', 'evidence'):
            accepted(journal, command='command.material.fetch', accepted_id=f'{output}-{number}',
                output=output, observation=observation, acquisition_evidence_id=fingerprint(evidence))
    journal.journal.append(kind='command.failed', run_id='run')
    SourceStateIndex(store).advance(journal.journal, evidence=journal.evidence, reconcile_capacity=journal.capacity.reconcile_projection_capacity)
    history = store.read(('s',), stream_id=journal.journal.stream_id, view='history')
    assert len(history.observations) == 3
    assert [v.material_identity for v in history.observations] == [ByteIdentity.of(v) for v in (b'A', b'B', b'A')]
    assert all(not hasattr(value, 'acquisition_evidence') and value.evidence_ref for value in history.observations)
    assert len(store.read(('s',), stream_id=journal.journal.stream_id).observations) == 1


def test_current_order_uses_observed_time_and_comparison_scope(store):
    journal = StateEvidenceStore.memory()
    start = datetime(2026, 1, 1, tzinfo=timezone.utc)
    for number in (0, 2, 1):
        journal.record_source_observation(run_id='run', data={
            'source_id': 's', 'observed_at': start + timedelta(days=number), 'observation_id': str(number),
            'evidence_identity': str(number), 'comparison_scope': 'bytes'})
    SourceStateIndex(store).advance(journal.journal, evidence=journal.evidence, reconcile_capacity=journal.capacity.reconcile_projection_capacity)
    current = store.read(('s',), stream_id=journal.journal.stream_id)
    assert [value.observation_id for value in current.observations] == ['2']


def test_current_folding_keeps_distinct_basis_material_selection_and_roles(store):
    journal = StateEvidenceStore.memory()
    accepted(journal, accepted_id='base')
    accepted(journal, accepted_id='newer')
    accepted(journal, accepted_id='rules', processing_basis=('new-rules',))
    accepted(journal, accepted_id='material', uses=(use(body=b'changed'),))
    accepted(journal, accepted_id='selection', selection_identity='another')
    accepted(journal, accepted_id='roles', uses=(use(input_role='primary'), use(input_role='secondary')))
    SourceStateIndex(store).advance(journal.journal, evidence=journal.evidence, reconcile_capacity=journal.capacity.reconcile_projection_capacity)
    state = store.read(('s',), stream_id=journal.journal.stream_id)
    assert {value.accepted_value_id for value in state.results} == {'newer', 'rules', 'material', 'selection', 'roles'}
    assert {link.input_role for link in state.matching_links if link.accepted_value_id == 'roles'} == {'primary', 'secondary'}
    assert len(state.results) == 5 and len(state.matching_links) == 6


def test_later_ephemeral_result_keeps_its_own_exact_identity(store):
    journal = StateEvidenceStore.memory()
    reference = ImmutableMaterialRef('objects/body', ByteIdentity.of(b'old'), provider_scope='test')
    accepted(journal, accepted_id='old', reference=reference)
    accepted(journal, accepted_id='new')
    SourceStateIndex(store).advance(journal.journal, evidence=journal.evidence, reconcile_capacity=journal.capacity.reconcile_projection_capacity)
    current = store.read(('s',), stream_id=journal.journal.stream_id)
    assert [value.accepted_value_id for value in current.results] == ['new']
    assert not current.results[0].persistent
    history = store.read(('s',), stream_id=journal.journal.stream_id, view='history')
    assert next(value for value in history.results if value.accepted_value_id == 'old').persistent


def test_lost_acknowledgement_replays_idempotently(store):
    journal = StateEvidenceStore.memory()
    accepted(journal)
    original_ack = journal.journal.acknowledge
    def fail_once(consumer, page):
        journal.journal.acknowledge = original_ack
        raise OSError('lost acknowledgement')
    journal.journal.acknowledge = fail_once
    index = SourceStateIndex(store)
    with pytest.raises(OSError):
        index.advance(journal.journal, evidence=journal.evidence, reconcile_capacity=journal.capacity.reconcile_projection_capacity)
    assert store.checkpoint(journal.journal.stream_id).applied_through == 1
    assert journal.journal.checkpoint().consumers['source-state'] == 0
    index.advance(journal.journal, evidence=journal.evidence, reconcile_capacity=journal.capacity.reconcile_projection_capacity)
    assert len(store.read(('s',), stream_id=journal.journal.stream_id).results) == 1
    assert journal.journal.checkpoint().consumers['source-state'] == 1


def test_filtered_pages_and_partial_pages_never_claim_global_coverage(store):
    journal = StateEvidenceStore.memory()
    accepted(journal)
    accepted(journal, accepted_id='second')
    with pytest.raises(ValueError, match='unfiltered_page'):
        project_page(journal.journal.read_page(run_id='run'), journal.evidence)
    SourceStateIndex(store).advance(journal.journal, evidence=journal.evidence, reconcile_capacity=journal.capacity.reconcile_projection_capacity)
    first = store.read(('s',), stream_id=journal.journal.stream_id, limit=1, view='history')
    assert first.truncated and not first.complete
    last = store.read(('s',), stream_id=journal.journal.stream_id, limit=1, cursor=first.next_cursor, view='history')
    assert not last.truncated and not last.complete
    assert not store.read(('s',), stream_id=journal.journal.stream_id, minimum_applied_through=100).complete


def test_cursor_binds_query_and_expires_on_projection_mutation(store):
    journal = StateEvidenceStore.memory()
    accepted(journal)
    accepted(journal, accepted_id='second')
    SourceStateIndex(store).advance(journal.journal, evidence=journal.evidence, reconcile_capacity=journal.capacity.reconcile_projection_capacity)
    first = store.read(('s',), stream_id=journal.journal.stream_id, limit=1, view='history')
    with pytest.raises(ValueError, match='cursor_invalid'):
        store.read(('other',), stream_id=journal.journal.stream_id, cursor=first.next_cursor, view='history')
    accepted(journal, accepted_id='third')
    SourceStateIndex(store).advance(journal.journal, evidence=journal.evidence, reconcile_capacity=journal.capacity.reconcile_projection_capacity)
    with pytest.raises(ValueError, match='cursor_expired'):
        store.read(('s',), stream_id=journal.journal.stream_id, cursor=first.next_cursor, view='history')


def test_sqlite_survives_restart_and_readonly_backup_after_journal_pruning(tmp_path):
    journal = StateEvidenceStore.memory()
    accepted(journal)
    backup = tmp_path / 'backup.sqlite'
    with SQLiteSourceState(tmp_path / 'state.sqlite') as state:
        SourceStateIndex(state).advance(journal.journal, evidence=journal.evidence, reconcile_capacity=journal.capacity.reconcile_projection_capacity)
        metadata = state.recovery_metadata()
        state.export_checkpoint(backup)
    with SQLiteSourceState.checkpoint_view(backup) as state:
        assert state.validate_integrity() and state.recovery_metadata() == metadata
    journal.journal.prune(1)
    with SQLiteSourceState(backup) as restored:
        SourceStateIndex(restored).advance(journal.journal, evidence=journal.evidence, reconcile_capacity=journal.capacity.reconcile_projection_capacity)
        assert restored.read(('s',), stream_id=journal.journal.stream_id).complete
    with pytest.raises(ValueError, match='history_missing'):
        SourceStateIndex(MemorySourceState()).advance(journal.journal, evidence=journal.evidence, reconcile_capacity=journal.capacity.reconcile_projection_capacity)


def test_projection_capacity_failure_keeps_every_row_cursor_and_ack_unchanged(tmp_path):
    journal = StateEvidenceStore.memory()
    accepted(journal)
    with SQLiteSourceState(tmp_path / 'limited.sqlite', max_records=1) as state:
        with pytest.raises(ValueError, match='capacity_exhausted'):
            SourceStateIndex(state).advance(journal.journal, evidence=journal.evidence, reconcile_capacity=journal.capacity.reconcile_projection_capacity)
        assert state.checkpoint(journal.journal.stream_id) is None
        assert state.storage_usage()['hot_records'] == 0
        assert journal.journal.checkpoint().consumers['source-state'] == 0


@pytest.mark.parametrize('count', (50, 4000))
def test_many_sources_have_one_bounded_result_and_distinct_links(tmp_path, count):
    journal = StateEvidenceStore.memory(max_object_bytes=32 * 1024 * 1024)
    uses = tuple(use(f'source-{number}', str(number).encode()) for number in range(count))
    accepted(journal, uses=uses, certificate_ids=tuple(f'proof-{number}' for number in range(count)))
    with SQLiteSourceState(tmp_path / 'state.sqlite', max_record_bytes=4096) as state:
        SourceStateIndex(state).advance(journal.journal, evidence=journal.evidence, reconcile_capacity=journal.capacity.reconcile_projection_capacity)
        usage = state.storage_usage()['logical_rows']
        assert usage['result_index'] == 1 and usage['source_links'] == count
        summary = state.result(AcceptedUseRef(journal.journal.stream_id, 'accepted', 'value'), max_bytes=4096)
        assert summary.source_link_count == count and summary.certificate_count == count and summary.material_count == count
        assert not hasattr(summary, 'source_uses') and not hasattr(summary, 'assessment')
        page = state.read(tuple(SourceStateKey(f'source-{n}') for n in range(min(count, 1000))),
            stream_id=journal.journal.stream_id, limit=17, max_bytes=256 * 1024)
        assert len(page.results) == 1 and len(page.matching_links) == 17 and page.truncated
        exact = state.links(summary.accepted_use_ref, budget=SourceStateReadBudget(23, 64 * 1024, 10000))
        assert len(exact.results) == 1 and len(exact.matching_links) == 23
        assert state.validate_integrity()


def test_family_only_and_duplicate_coordinate_uses_keep_distinct_provenance(store):
    journal = StateEvidenceStore.memory()
    family = SourceUse(SourceCoordinate(family_id='family'), 'family', 'declared', 'family-proof')
    accepted(journal, uses=(use(evidence_ref='proof-a'), use(evidence_ref='proof-b'), family))
    SourceStateIndex(store).advance(journal.journal, evidence=journal.evidence, reconcile_capacity=journal.capacity.reconcile_projection_capacity)
    ref = AcceptedUseRef(journal.journal.stream_id, 'accepted', 'value')
    page = store.links(ref)
    assert page.results[0].source_link_count == 3 and len(page.matching_links) == 3
    assert len({link.link_id for link in page.matching_links}) == 3
    assert len(store.read(('s',), stream_id=journal.journal.stream_id).matching_links) == 2
    assert sum(link.key is None for link in page.matching_links) == 1


def test_wildcard_and_exact_empty_issue_asset_queries_never_expand_each_other(store):
    journal = StateEvidenceStore.memory()
    for identity, issue, asset in (('undated', None, None), ('undated-main', None, 'main'),
            ('dated-main', '2026-01-01', 'main')):
        accepted(journal, accepted_id=identity,
            uses=(SourceUse(SourceCoordinate('s', issue_id=issue, asset_id=asset)),))
    journal.record_source_observation(run_id='observed', data={
        'source_id': 's', 'issue_id': '', 'asset_id': '', 'evidence_identity': 'empty-coordinate',
    })
    SourceStateIndex(store).advance(journal.journal, evidence=journal.evidence, reconcile_capacity=journal.capacity.reconcile_projection_capacity)
    wildcard = store.read((SourceStateKey('s'),), stream_id=journal.journal.stream_id, view='history')
    assert {item.accepted_value_id for item in wildcard.results} == {'undated', 'undated-main', 'dated-main'}
    empty_issue = store.read((SourceStateKey('s', ''),), stream_id=journal.journal.stream_id, view='history')
    assert {item.accepted_value_id for item in empty_issue.results} == {'undated', 'undated-main'}
    empty_asset = store.read((SourceStateKey('s', asset_id=''),), stream_id=journal.journal.stream_id, view='history')
    assert not empty_asset.results and len(empty_asset.observations) == 1
    exact = store.read((SourceStateKey('s', '', 'main'),), stream_id=journal.journal.stream_id, view='history')
    assert [item.accepted_value_id for item in exact.results] == ['undated-main']
    assert not exact.observations


def test_byte_budget_and_exact_reference_are_checked_before_returning_a_page(store):
    journal = StateEvidenceStore.memory()
    accepted(journal, uses=tuple(use(f's-{number}') for number in range(20)))
    SourceStateIndex(store).advance(journal.journal, evidence=journal.evidence, reconcile_capacity=journal.capacity.reconcile_projection_capacity)
    ref = AcceptedUseRef(journal.journal.stream_id, 'accepted', 'value')
    with pytest.raises(ValueError, match='capacity_exhausted'):
        store.links(ref, budget=SourceStateReadBudget(max_bytes=128))
    with pytest.raises(ValueError, match='immutable_conflict'):
        store.links(replace(ref, value_identity='different'))
    first = store.links(ref, budget=SourceStateReadBudget(max_records=3))
    with pytest.raises(ValueError, match='cursor_invalid'):
        store.read((), stream_id=journal.journal.stream_id, accepted_ids=('accepted',),
            view='history', cursor=first.next_cursor)


def test_required_cut_can_be_complete_while_tail_is_later(store):
    journal = StateEvidenceStore.memory()
    accepted(journal)
    journal.journal.append(kind='command.completed', run_id='other')
    SourceStateIndex(store).advance(journal.journal, evidence=journal.evidence, reconcile_capacity=journal.capacity.reconcile_projection_capacity, page_limit=1, max_pages=1)
    state = store.read(('s',), stream_id=journal.journal.stream_id, minimum_applied_through=1)
    assert state.complete and state.checkpoint.applied_through == 1 and state.checkpoint.observed_tail == 2
    assert not store.read(('s',), stream_id=journal.journal.stream_id, minimum_applied_through=2).complete


def test_conflicting_replay_does_not_replace_existing_immutable_result(store):
    journal = StateEvidenceStore.memory()
    accepted(journal)
    page = journal.journal.read_page()
    batch = project_page(page, journal.evidence)
    store.apply_page(page, batch)
    before = store.recovery_metadata()
    changed = replace(batch, results=(replace(batch.results[0], value_identity='forged'),))
    with pytest.raises(ValueError, match='immutable_conflict'):
        store.apply_page(page, changed)
    assert store.recovery_metadata() == before


def test_canonical_retirement_suffix_removes_current_and_archived_results_after_seed(tmp_path):
    from stratbox.core.storage.source_state import SourceStateRetention
    journal = StateEvidenceStore.memory()
    accepted(journal, accepted_id='old', processing_basis=('same',))
    accepted(journal, accepted_id='current', processing_basis=('same',))
    seed = tmp_path / 'seed.sqlite'
    with SQLiteSourceState(tmp_path / 'state.sqlite') as state:
        SourceStateIndex(state).advance(journal.journal, evidence=journal.evidence, reconcile_capacity=journal.capacity.reconcile_projection_capacity)
        state.maintain(stream_id=journal.journal.stream_id, policy=SourceStateRetention(2, 'archive', 10))
        state.export_checkpoint(seed)
        old = AcceptedUseRef(journal.journal.stream_id, 'old', 'value')
        current = AcceptedUseRef(journal.journal.stream_id, 'current', 'value')
        assert journal.retire_accepted((old, current)) == 2
        SourceStateIndex(state).advance(journal.journal, evidence=journal.evidence, reconcile_capacity=journal.capacity.reconcile_projection_capacity)
        assert state.result(old) is None and state.result(current) is None
        assert not state.read(('s',), stream_id=journal.journal.stream_id).results
        assert not state.read(('s',), stream_id=journal.journal.stream_id, view='history').complete
        assert state.validate_integrity()
        with SQLiteSourceState(seed) as restored:
            SourceStateIndex(restored, consumer_id='restored-source-state').advance(journal.journal, evidence=journal.evidence, reconcile_capacity=journal.capacity.reconcile_projection_capacity)
            assert restored.result(old) is None and restored.result(current) is None
            assert restored.storage_usage()['logical_rows']['source_links'] == 0
            assert restored.storage_usage()['logical_rows']['source_coordinates'] == 0
            assert restored.validate_integrity()


def test_ambiguous_same_cut_current_targets_refuse_the_whole_group(store):
    journal = StateEvidenceStore.memory()
    records = tuple({'accepted_value_id': identity, 'value_identity': identity + '-value',
        'producer_action_id': 'command.fixture', 'producer_authority': 'none', 'data_stage': 'raw',
        'output_name': 'material', 'source_uses': (use(),), 'processing_basis': ('same',)} for identity in ('a', 'b'))
    journal.acceptance.commit_acceptance(commit_id='ambiguous', run_id='fixture', records=records)
    with pytest.raises(ValueError, match='source_state.current_order_conflict'):
        SourceStateIndex(store).advance(journal.journal, evidence=journal.evidence, reconcile_capacity=journal.capacity.reconcile_projection_capacity)
    assert store.checkpoint(journal.journal.stream_id) is None
    assert store.storage_usage()['hot_records'] == 0
    assert journal.journal.checkpoint().consumers['source-state'] == 0


def test_replayed_old_page_cannot_lower_retained_floor_or_change_generation(store):
    journal = StateEvidenceStore.memory()
    accepted(journal)
    old_page = journal.journal.read_page()
    old_batch = project_page(old_page, journal.evidence)
    SourceStateIndex(store).advance(journal.journal, evidence=journal.evidence, reconcile_capacity=journal.capacity.reconcile_projection_capacity)
    journal.journal.prune(1)
    SourceStateIndex(store).advance(journal.journal, evidence=journal.evidence, reconcile_capacity=journal.capacity.reconcile_projection_capacity)
    before = store.checkpoint(journal.journal.stream_id)
    assert before.retained_after == 1
    assert store.apply_page(old_page, old_batch) == before


def test_memory_and_sqlite_match_exact_normalized_pages_at_one_canonical_cut(tmp_path):
    with StateEvidenceStore.memory() as journal, MemorySourceState() as memory, SQLiteSourceState(tmp_path / 'parity.sqlite') as persistent:
        accepted(journal, accepted_id='first', uses=(use(), use(input_role='secondary')))
        accepted(journal, accepted_id='revision', uses=(use(body=b'revised'),), processing_basis=('revised-rules',))
        journal.record_source_observation(run_id='observed', data={
            'source_id': 's', 'issue_id': '2026-01-01', 'asset_id': 'main', 'evidence_identity': 'revision-proof',
        })
        page = journal.journal.read_page()
        batch = project_page(page, journal.evidence)
        assert memory.apply_page(page, batch) == persistent.apply_page(page, batch)
        for view in ('current', 'history'):
            assert memory.read(('s',), stream_id=journal.journal.stream_id, view=view) == persistent.read(
                ('s',), stream_id=journal.journal.stream_id, view=view)
        reference = AcceptedUseRef(journal.journal.stream_id, 'first', 'value')
        assert memory.links(reference) == persistent.links(reference)
        assert memory.result(reference) == persistent.result(reference)
        assert memory.storage_usage()['logical_rows'] == persistent.storage_usage()['logical_rows']
        assert memory.storage_usage()['hot_bytes'] == persistent.storage_usage()['hot_bytes']
