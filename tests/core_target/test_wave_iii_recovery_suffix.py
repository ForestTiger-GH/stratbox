"""A later retired authority never reappears while recovering saved history."""
from datetime import datetime, timezone

import pytest

from stratbox.core.storage.evidence.store import Journal, StateEvidenceStore
from stratbox.core.recovery import restore_recovery_package
from stratbox.sdk import LocalProfile, MaintenancePolicy
from stratbox.shared.data.materials.carriers import Material
from stratbox.shared.data.state_evidence import AcceptedUseRef, AuthorityQuery


def _accept(journal, identity):
    journal.acceptance.commit_acceptance(commit_id='commit-' + identity, run_id='run-' + identity, records=({
        'accepted_value_id': identity, 'value_identity': 'value-' + identity,
        'producer_action_id': 'command.fixture', 'producer_authority': 'acquisition',
        'acquisition_evidence_id': 'proof-' + identity, 'output_role': 'data',
        'output_disposition': 'accepted'},))
    return AcceptedUseRef(journal.journal.stream_id, identity, 'value-' + identity)


def test_monotonic_suffix_keeps_saved_facts_without_reviving_retired_roots(tmp_path):
    with StateEvidenceStore.open(tmp_path / 'live') as live:
        accepted = _accept(live, 'first')
        live.journal.register_consumer('source-state')
        live.journal.acknowledge('source-state', live.journal.read_page())
        live.export_checkpoint(tmp_path / 'saved')
        original_fact = live.journal.read()[0]
        live.retire_accepted((accepted,))
        live.journal.acknowledge('source-state', live.journal.read_page(after=1))
        live.journal.archive(1)
        live.journal.prune(1)
        assert live.retire_group('commit-first')
        live.collect_objects(limit=1000)
        with StateEvidenceStore.open(tmp_path / 'saved') as pending:
            assert pending.import_suffix(live, after=1) == 2
            assert pending.journal.read()[0] == original_fact
            assert pending.evidence.authority(AuthorityQuery('acquisition', 'proof-first', accepted)).status == 'retired'
            assert pending._backend._db.execute('SELECT count(*) FROM authority').fetchone()[0] == 0
            assert pending._backend._db.execute("SELECT count(*) FROM roots WHERE owner_type IN ('accepted','group')").fetchone()[0] == 0
            assert pending._backend._db.execute("SELECT retired FROM acceptance_groups WHERE commit_id='commit-first'").fetchone() == (1,)
            # The old source projection must replay the retirement event. The
            # original owner's independently advanced cursor cannot skip it.
            assert pending.journal.checkpoint().consumers['source-state'] == 1
            pending.validate_integrity()
            assert pending.import_suffix(live, after=2) == 2


@pytest.mark.parametrize('budget', ({'max_bytes': 1}, {'max_files': 1}, {'max_file_bytes': 1}))
def test_suffix_copy_quota_preserves_exact_destination_cut(tmp_path, budget):
    with StateEvidenceStore.open(tmp_path / 'live') as live:
        _accept(live, 'first')
        live.export_checkpoint(tmp_path / 'saved')
        _accept(live, 'second')
        with StateEvidenceStore.open(tmp_path / 'saved') as pending:
            before = pending.recovery_metadata()
            objects = dict(pending._backend.objects._sizes)
            with pytest.raises(ValueError, match='checkpoint_size_limit'):
                pending.import_suffix(live, after=1, **budget)
            assert pending.recovery_metadata() == before
            assert pending._backend.objects._sizes == objects
            assert len(pending.journal.read()) == 1
            pending.validate_integrity()
            assert pending.import_suffix(live, after=1) == 2


def test_suffix_cannot_expand_the_destination_fact_capacity(tmp_path):
    with StateEvidenceStore.open(tmp_path / 'live') as live:
        live.journal.append(kind='fixture', run_id='first')
        live.export_checkpoint(tmp_path / 'saved')
        live.journal.append(kind='fixture', run_id='second')
        with StateEvidenceStore.open(tmp_path / 'saved', capacity=1) as pending:
            before = pending.recovery_metadata()
            with pytest.raises(RuntimeError, match='capacity_exhausted'):
                pending.import_suffix(live, after=1)
            assert pending.recovery_metadata() == before
            assert pending.journal.read()[0].run_id == 'first'


def test_suffix_failure_inside_install_rolls_back_authority_and_horizon(tmp_path, monkeypatch):
    with StateEvidenceStore.open(tmp_path / 'live') as live:
        first = _accept(live, 'first')
        live.export_checkpoint(tmp_path / 'saved')
        second = _accept(live, 'second')
        with StateEvidenceStore.open(tmp_path / 'saved') as pending:
            before = pending.recovery_metadata()
            validate = pending._backend.validate_integrity
            failed = False
            def interrupt_install():
                nonlocal failed
                if pending._backend._db.in_transaction and not failed:
                    failed = True
                    raise OSError('injected suffix installation interruption')
                return validate()
            monkeypatch.setattr(pending._backend, 'validate_integrity', interrupt_install)
            with pytest.raises(OSError, match='suffix installation'):
                pending.import_suffix(live, after=1)
            assert pending.recovery_metadata() == before
            assert pending.evidence.authority(AuthorityQuery('acquisition', 'proof-first', first)).status == 'authorized'
            with pytest.raises(ValueError, match='accepted_use_missing'):
                pending.evidence.accepted_record(second)
            assert pending.import_suffix(live, after=1) == 2
            assert pending.evidence.authority(AuthorityQuery('acquisition', 'proof-second', second)).status == 'authorized'


def test_restore_replays_post_cut_retirement_and_keeps_canonical_tombstones(tmp_path):
    package = tmp_path / 'package'
    with LocalProfile(tmp_path / 'live', artifact_root=tmp_path / 'files') as profile:
        with profile.box.invoke('command.artifact.commit', inputs={
                'material': Material(b'retained before cut', source_id='fixture'), 'destination': 'objects'}) as result:
            assert result.outcome == 'succeeded', result.diagnostics
            accepted = result.accepted_use('reference')
        group_fact = next(fact for fact in profile.journal.read() if fact.kind == 'acceptance.committed'
            and any(record.get('accepted_use_ref') == accepted for record in profile.box.session.evidence.acceptance_records(fact)))
        group = group_fact.data['commit_id']
        members = tuple(record['accepted_use_ref'] for record in profile.box.session.evidence.acceptance_records(group_fact)
            if record.get('accepted_use_ref') is not None)
        manifest = profile.export_recovery(package)
        cut = manifest['owners']['journal']['checkpoint']['tail']
        policy = MaintenancePolicy(disposition='discard', retire_current_accepted_ids=tuple(ref.accepted_value_id for ref in members),
            retire_persistent=True, retire_accepted_uses=members, retire_groups=(group,), prune_through=cut)
        preview = profile.preview_maintenance(policy=policy)
        report = profile.maintain(policy=policy, expected_preview=preview['preview_id'])
        assert report['accepted_uses_retired'] == len(members)
        assert report['acceptance_groups_retired'] == 1
        assert profile.providers['source_state'].result(accepted) is None
        providers = {'filestore': profile.providers['filestore']}
        expected_tail = profile.journal.checkpoint().tail
        assert expected_tail > cut
    restored = restore_recovery_package(package, tmp_path / 'restored', providers=providers)
    try:
        journal, state = restored['store'], restored['providers']['source_state']
        assert journal.journal.checkpoint().tail == state.checkpoint(journal.journal.stream_id).applied_through == expected_tail
        assert state.result(accepted) is None
        assert journal.evidence.authority(AuthorityQuery('acquisition', 'fixture', accepted)).status == 'retired'
        assert journal._backend._db.execute("SELECT count(*) FROM roots WHERE owner_type='accepted' AND owner_id=?",
            (accepted.accepted_value_id,)).fetchone()[0] == 0
        assert journal._backend._db.execute("SELECT count(*) FROM roots WHERE owner_type='group' AND owner_id=?", (group,)).fetchone()[0] == 0
        journal.validate_integrity()
    finally:
        restored['providers']['source_state'].close()
        restored['store'].close()


@pytest.mark.parametrize('acknowledged', (False, True))
def test_restore_resumes_projection_after_committed_apply(tmp_path, monkeypatch, acknowledged):
    package, destination = tmp_path / 'package', tmp_path / 'restored'
    with LocalProfile(tmp_path / 'live', artifact_root=tmp_path / 'files') as profile:
        backup = profile.export_recovery(package)
        fact = profile.box.session.store.record_source_observation(run_id='post-cut', data={
            'source_id': 'source', 'observation_id': 'observation', 'evidence_identity': 'proof',
            'observed_at': datetime(2026, 1, 1, tzinfo=timezone.utc),
        })
        assert profile.box.session.store.usage()['pending_projection_records'] > 0

    acknowledge = Journal.acknowledge

    def interrupt(journal, consumer_id, page):
        if acknowledged:
            acknowledge(journal, consumer_id, page)
        raise OSError('interrupted projection settlement')

    with monkeypatch.context() as patch:
        patch.setattr(Journal, 'acknowledge', interrupt)
        with pytest.raises(OSError, match='interrupted projection settlement'):
            restore_recovery_package(package, destination)

    assert not (tmp_path / 'live/journal/writer-closed.json').exists()
    with StateEvidenceStore.checkpoint_view(destination / 'journal', immutable=False,
            **backup['owners']['journal']['limits']) as interrupted:
        cursor = interrupted.journal.checkpoint().consumers['source-state']
        assert cursor == (fact.sequence if acknowledged else fact.sequence - 1)
        assert interrupted.usage()['pending_projection_records'] > 0

    restored = restore_recovery_package(package, destination)
    store, state = restored['store'], restored['providers']['source_state']
    try:
        checkpoint = store.journal.checkpoint()
        assert checkpoint.consumers['source-state'] == checkpoint.tail == fact.sequence
        assert store.usage()['pending_projection_records'] == 0
        observations = state.read(('source',), stream_id=checkpoint.stream_id).observations
        assert len(observations) == 1 and observations[0].observation_id == 'observation'
    finally:
        state.close()
        store.close()
