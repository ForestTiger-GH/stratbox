"""Transfer one qualified writer after exact owner and dependency verification."""
from __future__ import annotations
from stratbox.shared.errors import StratboxValueError
from contextlib import ExitStack
from datetime import datetime, timezone
from pathlib import Path
from stratbox.shared.identity import ByteIdentity
from stratbox.core.storage.checkpoints import (
    atomic_json, metadata as _metadata, read_json as _read_json,
    file_identity as _file_identity, restore_file as _restore_file, fsync_directory,
)
from stratbox.core.recovery.contracts import RecoveryLimits
from stratbox.core.recovery.io import _relative, _file_entries, _write_json
from stratbox.core.recovery.verification import validate_recovery_package
from stratbox.core.recovery.dependencies import _verify_dependencies, _verify_projected_references
from stratbox.core.effects.state.recovery import verified_checkpoint as _verified_effect_checkpoint
from stratbox.core.notifications.checkpoint import verified_checkpoint as _verified_notification_checkpoint, notification_metadata as _notification_metadata
from stratbox.core.storage.evidence.recovery import recover_suffix as _recover_journal_suffix

def restore_recovery_package(directory, destination, *, providers=None, limits=None, admitted_types=None, payload_codecs=None):
    """Restore state only after excluding the original local journal writer.

    Available authoritative journal suffixes are preserved and genuinely replayed
    into source state. Missing or divergent suffixes fail closed. Old occurrence
    authority remains fenced even after the exact journal tail is recovered.
    """
    from stratbox.core.storage.ownership_lock import held_anchor
    from stratbox.core.effects.state import FileEffectState
    from stratbox.core.storage.evidence.store import StateEvidenceStore
    from stratbox.core.storage.source_state import SQLiteSourceState
    from stratbox.core.notifications.state import FileNotificationState
    from stratbox.core.runtime.source_projection import advance_source_state
    root, destination, limits = Path(directory).resolve(), Path(destination).resolve(), limits or RecoveryLimits()
    manifest = validate_recovery_package(root, limits=limits, admitted_types=admitted_types,payload_codecs=payload_codecs)
    if destination.is_relative_to(root):
        raise StratboxValueError('recovery.destination_inside_package')
    marker = destination / 'restore-in-progress.json'
    resuming = destination.exists()
    progress = _read_json(marker, limits.max_manifest_bytes) if resuming and marker.is_file() else {}
    if resuming and progress.get('package_id') != manifest['package_id']:
        raise FileExistsError(destination)
    original = Path(manifest['owners']['journal']['directory'])
    if not original.is_dir() or not (original / 'stream-id').is_file():
        raise StratboxValueError('recovery.original_owner_exclusion_required')
    if (original / 'stream-id').read_text().strip() != manifest['owners']['journal']['checkpoint']['stream_id']:
        raise StratboxValueError('recovery.original_owner_identity_conflict')
    if destination.is_relative_to(original):
        raise StratboxValueError('recovery.destination_inside_live_owner')
    from stratbox.core.storage.evidence.value_codecs import PayloadCodecs,read_payload_codec_requirements
    read_payload_codec_requirements(original,PayloadCodecs(payload_codecs or ()))
    destination.parent.mkdir(parents=True, exist_ok=True)
    # Exclude the whole original operating profile before capturing separately
    # owned receipts and queues. The journal anchor also excludes direct users
    # of that owner and remains the durable namespace transfer boundary.
    with held_anchor(original.parent / 'profile.lock'), held_anchor(original / 'writer.lock'):
        transfer_path = original / 'writer-closed.json'
        if transfer_path.exists():
            transfer = _read_json(transfer_path, limits.max_manifest_bytes)
            if (not resuming or transfer.get('package_id') != manifest['package_id']
                    or transfer.get('transferred_to') != str(destination / 'journal')
                    or transfer.get('stream_id') != manifest['owners']['journal']['checkpoint']['stream_id']):
                raise StratboxValueError('recovery.writer_already_transferred')
        _verify_dependencies(root, dict(providers or {}), limits)
        destination.mkdir(exist_ok=resuming)
        from stratbox.core.storage.schema import ensure_directory_schema
        ensure_directory_schema(destination, 'profile', ignored=('profile.lock',))
        if not resuming:
            progress = {'package_id': manifest['package_id'], 'phase': 'copy'}
            _write_json(marker, progress, limits.max_manifest_bytes)
        with held_anchor(destination / 'profile.lock'), ExitStack() as cleanup, ExitStack() as temporary:
            for item in _file_entries(root, limits):
                name = item['path']
                if name == 'source-state.sqlite' or name.startswith(('journal/', 'notifications/')):
                    outgoing, expected = destination / name, ByteIdentity(item['sha256'], item['size'])
                    if outgoing.exists():
                        replay_owner = name == 'source-state.sqlite' or name.startswith(('journal/', 'notifications/'))
                        if (not replay_owner or progress.get('phase', 'copy') == 'copy') and _file_identity(outgoing, limits.max_file_bytes) != expected:
                            raise StratboxValueError('recovery.partial_owner_changed')
                    else:
                        _restore_file(_relative(root, name), outgoing, limits, expected)
            progress = {**progress, 'phase': 'journal_merging'}
            atomic_json(marker, progress)
            recovered_tail = _recover_journal_suffix(root, original, destination / 'journal', manifest, limits,
                payload_codecs=payload_codecs)
            progress = {**progress, 'phase': 'journal_ready', 'recovered_tail': recovered_tail}
            atomic_json(marker, progress)
            authoritative_effects, recovered_effects = _verified_effect_checkpoint(root, manifest, temporary, limits,
                admitted_types=admitted_types)
            if (destination / 'effects').exists():
                config = _read_json(authoritative_effects / 'checkpoint.json', 65536)
                effects = FileEffectState(destination / 'effects', admitted_types=admitted_types,
                    **FileEffectState.checkpoint_limits(config))
                metadata = effects.recovery_metadata()
                if metadata['namespace_state'] != 'closed' or metadata['recovery_manifest_id'] != manifest['package_id']:
                    raise StratboxValueError('recovery.partial_effect_owner_conflict')
                # A resumed restore must still represent this captured exact
                # authority. Any intervening original settlement requires a
                # fresh explicit restore instead of an unnoticed mixed cut.
                current = FileEffectState.checkpoint_view(authoritative_effects, admitted_types=admitted_types)
                if effects.verify_retention_bases() != config['retention_basis_bytes']:
                    raise StratboxValueError('recovery.partial_effect_authority_changed')
                after = ''
                seen = 0
                while page := current.page(after=after, limit=256):
                    for item in page:
                        if effects.get(item['effect_id']) != current.get(item['effect_id']):
                            raise StratboxValueError('recovery.partial_effect_authority_changed')
                        seen += 1
                    after = page[-1]['effect_id']
                existing = effects.recovery_metadata()
                if seen != sum(existing[name] for name in ('unknown_count', 'confirmed_count', 'rejected_count')):
                    raise StratboxValueError('recovery.partial_effect_authority_changed')
            else:
                effects = FileEffectState.restore_checkpoint(authoritative_effects, destination / 'effects',
                    recovery_manifest_id=manifest['package_id'], admitted_types=admitted_types)
            result = dict(providers or {})
            if 'datasets' in result:
                for role in ('dataset_reader', 'dataset_writer'):
                    if role in result and result[role] is not result['datasets']:
                        raise StratboxValueError('recovery.dataset_owner_role_conflict')
                    result[role] = result['datasets']
            result['effect_state'] = effects
            state = SQLiteSourceState(destination / 'source-state.sqlite',
                **manifest['owners']['source_state'].get('limits', {}))
            cleanup.callback(state.close)
            result['source_state'] = state
            stream_id = manifest['owners']['journal']['checkpoint']['stream_id']
            restored_checkpoints = _metadata(state.recovery_metadata())['checkpoints']
            cutoff = manifest['owners']['journal']['checkpoint']['tail']
            if (len(restored_checkpoints) != 1 or restored_checkpoints[0]['stream_id'] != stream_id
                    or not cutoff <= restored_checkpoints[0]['applied_through'] <= recovered_tail
                    or not restored_checkpoints[0]['coverage_complete']):
                raise StratboxValueError('recovery.projection_owner_conflict')
            if 'notification_state' in manifest['owners']:
                config = manifest['owners']['notification_state']
                notification_checkpoint, recovered_notifications, expected_notification = _verified_notification_checkpoint(
                    root, manifest, temporary, limits, effects, recovered_tail, admitted_types=admitted_types)
                _restore_file(notification_checkpoint, destination / 'notifications' / 'dispatch.sqlite', limits)
                result['notification_state'] = FileNotificationState(destination / 'notifications',
                    capacity=config['capacity'], history_limit=config['history_limit'])
                if _notification_metadata(result['notification_state'].recovery_metadata()) != expected_notification:
                    raise StratboxValueError('recovery.notification_owner_conflict')
            store = StateEvidenceStore.open(destination / 'journal', payload_codecs=payload_codecs,
                **manifest['owners']['journal'].get('limits', {}))
            cleanup.callback(store.close)
            journal, evidence = store.journal, store.evidence
            if journal.stream_id != stream_id or journal.checkpoint().tail != recovered_tail:
                raise StratboxValueError('recovery.journal_owner_conflict')
            checkpoint = state.checkpoint(stream_id)
            acknowledged = journal.checkpoint().consumers.get('source-state', -1)
            while acknowledged < recovered_tail or checkpoint.applied_through < recovered_tail:
                before = acknowledged
                checkpoint = advance_source_state(state, journal, evidence,
                    store.capacity.reconcile_projection_capacity, max_pages=1000, page_limit=1000)
                acknowledged = journal.checkpoint().consumers.get('source-state', -1)
                if acknowledged <= before:
                    raise StratboxValueError('recovery.projection_replay_incomplete')
            if checkpoint.applied_through != recovered_tail or acknowledged != recovered_tail:
                raise StratboxValueError('recovery.projection_replay_incomplete')
            # Acquire the transferred writer even for an empty/no-new-facts cut.
            store.acquire_writer()
            # A stopped restore may have acknowledged the page before settling
            # its projection charges. The settled cut is safe to repeat.
            store.capacity.reconcile_projection_capacity(state.projection_capacity(stream_id))
            store.validate_integrity()
            state.validate_integrity()
            state.validate_against(journal, evidence=evidence, max_bytes=limits.max_bytes,
                max_object_bytes=min(limits.max_file_bytes, store.max_object_bytes))
            _verify_projected_references(state, effects, result, limits, store=store)
            if 'notification_state' in manifest['owners']:
                from stratbox.core.notifications.snapshot import open_snapshot
                from stratbox.core.recovery.owner_validation import validate_notification_cut
                with open_snapshot(destination / 'notifications' / 'dispatch.sqlite',
                                   expected_notification) as snapshot:
                    validate_notification_cut(snapshot, journal, evidence, effects)
            recovery = {'original_cut_tail': cutoff, 'recovered_tail': recovered_tail,
                'source_state_applied_through': checkpoint.applied_through,
                'effect_authority': 'surviving_original' if recovered_effects else 'backup_cut'}
            if 'notification_state' in manifest['owners']:
                recovery['notification_authority'] = 'surviving_original' if recovered_notifications else 'backup_cut'
            atomic_json(marker, {**progress, 'phase': 'projection_ready', **recovery})
            # Exclusion lasts beyond this call: the old journal remains readable
            # but cannot reopen as a competing writer of the restored namespace.
            atomic_json(original / 'writer-closed.json', {'stream_id': journal.stream_id,
                'package_id': manifest['package_id'], 'transferred_to': str(destination / 'journal'),
                'recovered_tail': recovered_tail})
            atomic_json(destination / 'recovery.json', {'package_id': manifest['package_id'],
                'state': 'ready', 'effect_namespace': 'closed', 'restored_at': datetime.now(timezone.utc).isoformat(), **recovery})
            marker.unlink()
            fsync_directory(destination)
            cleanup.pop_all()
            return {'providers': result, 'store': store, 'manifest': manifest, 'recovery': recovery,
                'recovered_tail': recovered_tail}
