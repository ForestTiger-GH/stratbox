"""Quiesce execution and compose independently owned checkpoints."""
from __future__ import annotations
from contextlib import nullcontext
from stratbox.shared.errors import StratboxValueError
from datetime import datetime, timezone
from hashlib import sha256
from pathlib import Path
import shutil
import tempfile
from stratbox.core.storage.checkpoints import json_bytes as _json, metadata as _metadata, fsync_directory
from stratbox.core.recovery.contracts import RecoveryLimits
from stratbox.core.recovery.io import _export_remaining, _index_files, _write_json
from stratbox.core.recovery.checkpoint import _validate_cut
from stratbox.core.recovery.dependencies import _export_dependencies
from stratbox.core.recovery.verification import validate_recovery_package

def export_recovery_package(session, destination, *, timeout=60, limits=None, retained_references=()):
    """Pause admission, drain, commit projection coverage and export a verified cut."""
    return export_recovery_cut(session.store, session.providers, destination, pause=session.admission_pause,
        timeout=timeout, limits=limits, retained_references=retained_references)


def export_recovery_cut(store, providers, destination, *, pause=None, timeout=60, limits=None, retained_references=()):
    """Export the persistent owners associated with one administrative cut."""
    from stratbox.core.runtime.capabilities import available_provider
    from stratbox.core.runtime.source_projection import advance_source_state
    from stratbox.core.storage.source_state import SQLiteSourceState
    from stratbox.core.effects.state import FileEffectState
    from stratbox.core.notifications.state import FileNotificationState
    limits = limits or RecoveryLimits()
    destination = Path(destination).resolve()
    if destination.exists():
        raise FileExistsError(destination)
    journal = store.journal
    state, effects, notifications = (available_provider(providers.get(role))
                                    for role in ('source_state', 'effect_state', 'notification_state'))
    if (store.directory is None or not isinstance(state, SQLiteSourceState)
            or not isinstance(effects, FileEffectState)
            or notifications is not None and not isinstance(notifications, FileNotificationState)):
        raise StratboxValueError('recovery.persistent_local_profile_required')
    source_roots = (store.directory.resolve(), effects.directory.resolve(), state.path.parent.resolve())
    if any(destination.is_relative_to(root) for root in source_roots):
        raise StratboxValueError('recovery.destination_inside_live_state')
    destination.parent.mkdir(parents=True, exist_ok=True)
    temporary = Path(tempfile.mkdtemp(prefix='stratbox-recovery-', dir=destination.parent))
    try:
        with pause(timeout=timeout) if pause is not None else nullcontext():
            checkpoint = advance_source_state(state, journal, store.evidence,
                store.capacity.reconcile_projection_capacity, max_pages=1000, page_limit=1000)
            head = journal.checkpoint()
            if checkpoint.applied_through != head.tail or head.consumers.get('source-state') != head.tail:
                raise StratboxValueError('recovery.projection_lag_limit')
            owners = {'journal': _metadata(store.recovery_metadata()),
                      'source_state': _metadata(state.recovery_metadata()),
                      'effect_state': _metadata(effects.recovery_metadata())}
            store.export_checkpoint(temporary / 'journal', max_bytes=limits.max_bytes,
                max_files=limits.max_files, max_file_bytes=limits.max_file_bytes)
            _files, remaining = _export_remaining(temporary, limits)
            state.export_checkpoint(temporary / 'source-state.sqlite',
                max_bytes=min(remaining, limits.max_file_bytes))
            files, remaining = _export_remaining(temporary, limits)
            effects.export_checkpoint(temporary / 'effects', max_bytes=remaining,
                max_files=files, max_file_bytes=limits.max_file_bytes)
            if notifications is not None:
                owners['notification_state'] = _metadata(notifications.recovery_metadata())
                _files, remaining = _export_remaining(temporary, limits)
                notifications.export_checkpoint(temporary / 'notifications' / 'dispatch.sqlite',
                    max_bytes=min(remaining, limits.max_file_bytes))
            _validate_cut(owners)
            dependencies_by_role = {role: available_provider(providers.get(role)) for role in ('filestore', 'datasets')}
            dependencies, dependency_bytes = _export_dependencies(temporary, state, effects, dependencies_by_role,
                retained_references, limits, store=store)
            if (_metadata(store.recovery_metadata()) != owners['journal']
                    or _metadata(effects.recovery_metadata()) != owners['effect_state']
                    or _metadata(state.recovery_metadata()) != owners['source_state']
                    or notifications is not None and _metadata(notifications.recovery_metadata()) != owners['notification_state']):
                raise StratboxValueError('recovery.owner_changed_during_export')
            count, total, index = _index_files(temporary, limits)
            from stratbox import __version__
            manifest = {'format': 'stratbox.recovery.v4', 'core_version': __version__,
                'created_at': datetime.now(timezone.utc).isoformat(), 'profile': 'local_single_coordinator',
                'owners': owners, 'files': count, 'bytes': total, 'index_sha256': index.sha256,
                'index_bytes': index.size, 'dependencies': dependencies, 'dependency_bytes': dependency_bytes,
                'completeness': 'verified_at_cut', 'restore_effect_policy': 'close_prior_occurrence_namespace',
                'artifact_policy': 'verify_original_provider_scopes',
                'guarantee': 'external-dependent' if dependencies else 'self-contained',
                'limits': _metadata(limits)}
            manifest['package_id'] = sha256(_json(manifest)).hexdigest()
            _write_json(temporary / 'manifest.json', manifest, limits.max_manifest_bytes)
            validate_recovery_package(temporary, limits=limits, admitted_types=effects.admitted_types,
                payload_codecs=store.payload_codecs)
            temporary.rename(destination)
            fsync_directory(destination.parent)
        return manifest
    finally:
        if temporary.exists():
            shutil.rmtree(temporary)

