"""Epoch-two recovery validates semantic closure before granting one writer."""
from hashlib import sha256
from datetime import datetime, timezone
import json
from pathlib import Path
import sqlite3

import pytest

from stratbox.core.recovery import RecoveryLimits, restore_recovery_package, validate_recovery_package
from stratbox.core.recovery.io import _index_files
from stratbox.core.storage.checkpoints import json_bytes
from stratbox.sdk import LocalProfile, PersistentLimits, MaintenancePolicy
from stratbox.core.effects.contracts import EffectReceipt
from stratbox.shared.data.materials.carriers import Material


def _inventory(root):
    return {path.relative_to(root).as_posix(): sha256(path.read_bytes()).hexdigest()
            for path in root.rglob('*') if path.is_file()}


def _repack(package):
    """Fault injection: recompute checksums so owner semantics must catch loss."""
    manifest = json.loads((package / 'manifest.json').read_bytes())
    (package / 'files.jsonl').unlink()
    count, size, identity = _index_files(package, RecoveryLimits())
    manifest.update(files=count, bytes=size, index_sha256=identity.sha256, index_bytes=identity.size)
    manifest.pop('package_id')
    manifest['package_id'] = sha256(json_bytes(manifest)).hexdigest()
    (package / 'manifest.json').write_bytes(json_bytes(manifest))


def test_v3_readonly_verifier_keeps_exact_package_and_declares_dependency_guarantee(tmp_path):
    with LocalProfile(tmp_path / 'profile', artifact_root=tmp_path / 'files') as profile:
        empty = profile.export_recovery(tmp_path / 'self-contained')
        assert empty['format'] == 'stratbox.recovery.v4'
        assert empty['guarantee'] == 'self-contained'
        with profile.box.invoke('command.artifact.commit', inputs={
                'material': Material(b'exact immutable dependency', source_id='fixture'),
                'destination': 'objects'}) as result:
            assert result.outcome == 'succeeded', result.diagnostics
        external = profile.export_recovery(tmp_path / 'external')
        assert external['guarantee'] == 'external-dependent'
        assert external['dependencies'] == 1
    before = _inventory(tmp_path / 'external')
    validate_recovery_package(tmp_path / 'external')
    validate_recovery_package(tmp_path / 'external')
    assert _inventory(tmp_path / 'external') == before
    assert 'journal/ledger.sqlite' in before
    assert any(name.startswith('journal/objects/') for name in before)
    assert all(not name.endswith(('-wal', '-shm')) for name in before)


def test_epoch_one_profile_rejection_preserves_old_obligations_byte_for_byte(tmp_path):
    old = tmp_path / 'epoch-one'
    (old / 'effects').mkdir(parents=True)
    (old / 'schema.json').write_bytes(json_bytes({'schema': 'stratbox.storage/1', 'epoch': 1, 'owner': 'profile'}))
    (old / 'effects' / 'unknown-obligation').write_bytes(b'old effect authority must remain untouched')
    before = _inventory(old)
    with pytest.raises(ValueError, match='schema_incompatible'):
        LocalProfile(old, artifact_root=tmp_path / 'new-artifacts')
    assert _inventory(old) == before
    assert not (tmp_path / 'new-artifacts').exists()


def test_v2_package_cannot_be_promoted_by_the_new_restore_reader(tmp_path):
    package = tmp_path / 'package'
    with LocalProfile(tmp_path / 'profile', artifact_root=tmp_path / 'files') as profile:
        profile.export_recovery(package)
    manifest = json.loads((package / 'manifest.json').read_bytes())
    manifest['format'] = 'stratbox.recovery.v2'
    manifest.pop('package_id')
    manifest['package_id'] = sha256(json_bytes(manifest)).hexdigest()
    (package / 'manifest.json').write_bytes(json_bytes(manifest))
    before = _inventory(package)
    with pytest.raises(ValueError, match='manifest_identity_invalid'):
        restore_recovery_package(package, tmp_path / 'destination')
    assert _inventory(package) == before
    assert not (tmp_path / 'destination').exists()


def test_repacked_package_with_missing_canonical_proof_fails_before_destination_creation(tmp_path):
    package = tmp_path / 'package'
    with LocalProfile(tmp_path / 'profile', artifact_root=tmp_path / 'files') as profile:
        with profile.box.invoke('command.artifact.commit', inputs={
                'material': Material(b'proof closure', source_id='fixture'), 'destination': 'objects'}) as result:
            assert result.outcome == 'succeeded', result.diagnostics
        profile.export_recovery(package)
    objects = tuple(path for path in (package / 'journal' / 'objects').rglob('*') if path.is_file())
    assert objects
    objects[0].unlink()
    _repack(package)
    with pytest.raises(ValueError, match='object_missing|closure'):
        restore_recovery_package(package, tmp_path / 'destination')
    assert not (tmp_path / 'destination').exists()
    assert not (tmp_path / 'profile' / 'journal' / 'writer-closed.json').exists()


def test_repacked_projection_with_forged_usage_cannot_pass_independent_verifier(tmp_path):
    package = tmp_path / 'package'
    with LocalProfile(tmp_path / 'profile', artifact_root=tmp_path / 'files') as profile:
        profile.export_recovery(package)
    with sqlite3.connect(package / 'source-state.sqlite') as db:
        db.execute('UPDATE usage SET count=count+1 WHERE tier=0')
    _repack(package)
    with pytest.raises(ValueError, match='source_state'):
        restore_recovery_package(package, tmp_path / 'destination')
    assert not (tmp_path / 'destination').exists()


def test_repacked_package_cannot_hide_external_owner_dependencies(tmp_path):
    package = tmp_path / 'package'
    with LocalProfile(tmp_path / 'profile', artifact_root=tmp_path / 'files') as profile:
        with profile.box.invoke('command.artifact.commit', inputs={
                'material': Material(b'external proof closure', source_id='fixture'), 'destination': 'objects'}) as result:
            assert result.outcome == 'succeeded', result.diagnostics
        profile.export_recovery(package)
    manifest = json.loads((package / 'manifest.json').read_bytes())
    assert manifest['dependencies'] > 0
    (package / 'dependencies.jsonl').write_bytes(b'')
    manifest.update(dependencies=0, dependency_bytes=0, guarantee='self-contained')
    (package / 'manifest.json').write_bytes(json_bytes(manifest))
    _repack(package)
    with pytest.raises(ValueError, match='dependency_closure_incomplete'):
        validate_recovery_package(package)
    with pytest.raises(ValueError, match='dependency_closure_incomplete'):
        restore_recovery_package(package, tmp_path / 'destination')
    assert not (tmp_path / 'destination').exists()
    assert not (tmp_path / 'profile' / 'journal' / 'writer-closed.json').exists()


def test_coherently_repacked_projection_cannot_invent_a_canonical_value_binding(tmp_path):
    from dataclasses import replace
    from stratbox.core.storage.source_state import SQLiteSourceState
    from stratbox.core.storage.source_state.ports import decode, encode
    from stratbox.core.storage.checkpoints import metadata
    package = tmp_path / 'package'
    with LocalProfile(tmp_path / 'profile', artifact_root=tmp_path / 'files') as profile:
        with profile.box.invoke('command.material.inspect', inputs={'material': Material(b'exact source', source_id='fixture')}) as result:
            assert result.outcome == 'succeeded', result.diagnostics
        profile.export_recovery(package)
    with sqlite3.connect(package / 'source-state.sqlite') as db:
        stream, identity, payload, old_size, tier = db.execute('SELECT stream,id,payload,size,tier FROM result_index LIMIT 1').fetchone()
        original = decode(payload)
        forged = replace(original, value_identity='invented-value-identity',
            accepted_use_ref=replace(original.accepted_use_ref, value_identity='invented-value-identity'))
        raw = encode(forged)
        size = len(stream.encode()) + len(identity.encode()) + len(raw.encode())
        db.execute('UPDATE result_index SET value_identity=?,payload=?,size=? WHERE stream=? AND id=?',
            (forged.value_identity, raw, size, stream, identity))
        db.execute('UPDATE usage SET bytes=bytes+? WHERE tier=?', (size - old_size, tier))
    manifest = json.loads((package / 'manifest.json').read_bytes())
    with SQLiteSourceState.checkpoint_view(package / 'source-state.sqlite',
            **manifest['owners']['source_state']['limits']) as state:
        state.validate_integrity()
        manifest['owners']['source_state'] = metadata(state.recovery_metadata())
    (package / 'manifest.json').write_bytes(json_bytes(manifest))
    _repack(package)
    with pytest.raises(ValueError, match='canonical|accepted_use|immutable_conflict'):
        restore_recovery_package(package, tmp_path / 'destination')
    assert not (tmp_path / 'destination').exists()
    assert not (tmp_path / 'profile' / 'journal' / 'writer-closed.json').exists()


def test_same_volume_space_is_counted_once_and_wal_is_reported_separately(tmp_path):
    with LocalProfile(tmp_path / 'profile', artifact_root=tmp_path / 'files') as profile:
        profile.journal.append(kind='fixture', run_id='wal')
        usage = profile.usage()
        volumes = usage['physical']['volumes']
        assert len(volumes) == 1 and len(volumes[0]['roots']) == 3
        expected_wal = sum(path.stat().st_size for path in (profile.directory / 'journal').glob('*-wal'))
        expected_wal += sum(path.stat().st_size for path in profile.directory.glob('*-wal'))
        assert usage['physical']['wal_bytes'] >= expected_wal > 0
        physical = usage['physical']
        assert physical['owner_database_bytes'] == sum(physical[key] for key in (
            'database_bytes', 'wal_bytes', 'shared_memory_bytes'))


def test_projection_backpressure_releases_after_durable_catchup(tmp_path):
    limits = PersistentLimits(max_projection_backlog=100)
    with LocalProfile(tmp_path / 'profile', artifact_root=tmp_path / 'files', limits=limits) as profile:
        for number in range(80):
            profile.journal.append(kind='fixture', run_id=str(number))
        with pytest.raises(Exception, match='profile.projection_backlog_exhausted'):
            profile.box.invoke('command.material.inspect', inputs={'material': Material(b'bounded')})
        assert profile.box.session.quiescent
        report = profile.maintain(max_pages=2, page_limit=100)
        assert report['before']['projection_backlog'] == 80
        assert report['remaining_projection_backlog'] == 0
        with profile.box.invoke('command.material.inspect', inputs={'material': Material(b'bounded')}) as result:
            assert result.outcome == 'succeeded', result.diagnostics


def test_canonical_retirement_requires_current_preview_and_rechecks_projection_roots(tmp_path):
    with LocalProfile(tmp_path / 'profile', artifact_root=tmp_path / 'files') as profile:
        with profile.box.invoke('command.artifact.commit', inputs={
                'material': Material(b'protected accepted occurrence', source_id='fixture'),
                'destination': 'objects'}) as result:
            assert result.outcome == 'succeeded', result.diagnostics
            accepted = result.accepted_use('reference')
        profile.box.advance_source_state()
        policy = MaintenancePolicy(disposition='discard', retire_accepted_uses=(accepted,))
        preview = profile.preview_maintenance(policy=policy)
        assert preview['blocked_roots']['projection'] == 1
        with pytest.raises(ValueError, match='maintenance_preview_required'):
            profile.maintain(policy=policy)
        profile.journal.append(kind='fixture.changed_cut', run_id='new')
        with pytest.raises(ValueError, match='maintenance_preview_expired'):
            profile.maintain(policy=policy, expected_preview=preview['preview_id'])
        preview = profile.preview_maintenance(policy=policy)
        with pytest.raises(ValueError, match='maintenance_retention_protected'):
            profile.maintain(policy=policy, expected_preview=preview['preview_id'])
        assert profile.box.session.evidence.accepted_record(accepted)['accepted_use_ref'] == accepted
        policy = MaintenancePolicy(disposition='discard', retire_accepted_uses=(accepted,),
            retire_current_accepted_ids=(accepted.accepted_value_id,), retire_persistent=True)
        preview = profile.preview_maintenance(policy=policy)
        report = profile.maintain(policy=policy, expected_preview=preview['preview_id'])
        assert report['accepted_uses_retired'] == 1
        assert profile.providers['source_state'].result(accepted) is None
        with pytest.raises(ValueError, match='accepted_use_missing'):
            profile.box.session.evidence.accepted_record(accepted)
        from stratbox.shared.data.state_evidence import AuthorityQuery
        assert profile.box.session.evidence.authority(AuthorityQuery('acquisition', 'fixture', accepted)).status == 'retired'
        repeated = profile.preview_maintenance(policy=policy)
        assert profile.maintain(policy=policy, expected_preview=repeated['preview_id'])['accepted_uses_retired'] == 0


def test_unknown_external_obligation_prevents_canonical_retirement(tmp_path):
    with LocalProfile(tmp_path / 'profile', artifact_root=tmp_path / 'files') as profile:
        with profile.box.invoke('command.artifact.commit', inputs={
                'material': Material(b'pending obligation', source_id='fixture'), 'destination': 'objects'}) as result:
            assert result.outcome == 'succeeded', result.diagnostics
            accepted = result.accepted_use('reference')
        profile.box.advance_source_state()
        profile.providers['effect_state'].begin(EffectReceipt('uncertain', 'test.write', 'unknown', intent={'id': 'exact'}))
        policy = MaintenancePolicy(disposition='discard', retire_accepted_uses=(accepted,),
            retire_current_accepted_ids=(accepted.accepted_value_id,), retire_persistent=True)
        preview = profile.preview_maintenance(policy=policy)
        assert preview['blocked_roots']['effect_unsettled'] == 1
        with pytest.raises(ValueError, match='maintenance_retention_protected'):
            profile.maintain(policy=policy, expected_preview=preview['preview_id'])
        assert profile.providers['source_state'].result(accepted) is not None
        assert profile.providers['effect_state'].get('uncertain').status == 'unknown'


def test_observation_proof_retirement_respects_current_and_historical_rows(tmp_path):
    with LocalProfile(tmp_path / 'profile', artifact_root=tmp_path / 'files') as profile:
        def observe(number):
            profile.box.session.store.acceptance.commit_acceptance(commit_id='observation-' + str(number), run_id='observation', records=({
                'accepted_value_id': 'observation-value-' + str(number), 'value_identity': 'value-' + str(number),
                'producer_action_id': 'command.fixture.observe', 'producer_authority': 'acquisition',
                'acquisition_evidence_id': 'proof-' + str(number), 'output_role': 'data', 'output_disposition': 'accepted',
                'observation': {'source_id': 'fixture', 'observation_id': str(number),
                    'observed_at': datetime(2026, 1, number, tzinfo=timezone.utc),
                    'evidence_identity': 'proof-' + str(number), 'comparison_scope': 'same-source'}},))
            profile.box.advance_source_state()
        observe(1)
        state = profile.providers['source_state']
        proof = state.read(('fixture',), stream_id=profile.journal.stream_id).observations[0].evidence_ref
        policy = MaintenancePolicy(disposition='discard', retire_observation_proofs=(proof,))
        preview = profile.preview_maintenance(policy=policy)
        assert preview['blocked_roots']['observation'] == 1
        with pytest.raises(ValueError, match='maintenance_retention_protected'):
            profile.maintain(policy=policy, expected_preview=preview['preview_id'])
        observe(2)
        profile.maintain()
        assert state.observation_proof_referenced(proof)
        profile.maintain(policy=MaintenancePolicy(disposition='discard'))
        assert not state.observation_proof_referenced(proof)
        preview = profile.preview_maintenance(policy=policy)
        report = profile.maintain(policy=policy, expected_preview=preview['preview_id'])
        assert report['observation_proofs_retired'] == 1
        # The old accepted occurrence independently protects its proof after
        # the observation-specific retention root is explicitly released.
        assert profile.box.session.evidence.read_object(proof)['observation']['evidence_identity'] == 'proof-1'


def test_open_result_retains_exact_canonical_authority_until_release(tmp_path):
    from dataclasses import replace
    with LocalProfile(tmp_path / 'profile', artifact_root=tmp_path / 'files') as profile:
        result = profile.box.invoke('command.artifact.commit', inputs={
            'material': Material(b'active result', source_id='fixture'), 'destination': 'objects'})
        assert result.outcome == 'succeeded', result.diagnostics
        accepted = result.accepted_use('reference')
        profile.box.advance_source_state()
        policy = MaintenancePolicy(disposition='discard', retire_current_accepted_ids=(accepted.accepted_value_id,),
            retire_accepted_uses=(accepted,), retire_persistent=True)
        wrong_stream = replace(accepted, stream_id='another-stream')
        wrong_value = replace(accepted, value_identity='another-value')
        assert profile.box.session.protected_accepted_uses((accepted, wrong_stream, wrong_value)) == (accepted,)
        preview = profile.preview_maintenance(policy=policy)
        assert preview['blocked_roots']['runtime_active'] == 1
        with pytest.raises(ValueError, match='maintenance_retention_protected'):
            profile.maintain(policy=policy, expected_preview=preview['preview_id'])
        assert profile.providers['source_state'].result(accepted) is not None
        result.close()
        assert profile.box.session.protected_accepted_uses((accepted,)) == ()
        preview = profile.preview_maintenance(policy=policy)
        assert profile.maintain(policy=policy, expected_preview=preview['preview_id'])['accepted_uses_retired'] == 1
        coordinator = profile.box.session._coordinator
        assert accepted.accepted_value_id not in coordinator.acceptance.records
        assert profile.box.session.statistics()['completed_work'] == 0
        with profile.box.invoke('command.artifact.commit', inputs={
                'material': Material(b'active result', source_id='fixture'), 'destination': 'objects'}) as later:
            assert later.outcome == 'succeeded', later.diagnostics
            assert later.accepted_use('reference') != accepted
            assert accepted.accepted_value_id not in coordinator.acceptance.records
        from stratbox.shared.data.state_evidence import AuthorityQuery
        assert profile.box.session.evidence.authority(AuthorityQuery('source_use', 'fixture', accepted)).status == 'retired'


def test_notification_subscription_protects_unread_prefix_without_a_host_alias(tmp_path):
    with LocalProfile(tmp_path / 'profile', artifact_root=tmp_path / 'files') as profile:
        profile.providers['notification_state'].register('reader', stream_id=profile.journal.stream_id)
        profile.journal.append(kind='fixture', run_id='unconsumed')
        profile.box.advance_source_state()
        policy = MaintenancePolicy(prune_through=profile.journal.checkpoint().tail)
        preview = profile.preview_maintenance(policy=policy)
        assert preview['blocked_roots']['notification_cursor'] == 1
        with pytest.raises(ValueError, match='maintenance_retention_protected'):
            profile.maintain(policy=policy)
        assert profile.journal.checkpoint().retained_after == 0
        assert profile.journal.read()[0].run_id == 'unconsumed'
