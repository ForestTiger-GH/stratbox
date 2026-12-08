"""One local operating owner set, writer anchor and execution service."""
from __future__ import annotations

from contextlib import ExitStack
from pathlib import Path
from threading import RLock
import shutil

from stratbox.shared.errors import StratboxValueError
from stratbox.shared.errors.failures import ExecutionFailure
from stratbox.core.runtime.profiles.contracts import PersistentLimits


class OperatingProfile:
    """Own local state independently of catalog discovery or SDK projection."""
    def __init__(self, directory, *, artifact_root, dataset_root=None, file_locations=(), limits=None,
                 providers=None, payload_codecs=None):
        from stratbox.core.storage.ownership_lock import held_anchor
        from stratbox.core.storage.source_state import SQLiteSourceState
        from stratbox.core.storage.filestore import LocalFileStore
        from stratbox.core.storage.datasets import FileDatasetStore
        from stratbox.core.effects.state import FileEffectState
        from stratbox.core.storage.evidence.store import StateEvidenceStore
        from stratbox.core.runtime.source_projection import bind_source_state
        from stratbox.core.notifications.state import FileNotificationState
        self.directory, self.limits = Path(directory).resolve(), limits or PersistentLimits()
        from stratbox.core.storage.evidence.value_codecs import PayloadCodecs,read_payload_codec_requirements
        read_payload_codec_requirements(self.directory/'journal',PayloadCodecs(payload_codecs or ()))
        from stratbox.core.storage.schema import ensure_directory_schema
        ensure_directory_schema(self.directory, 'profile', ignored=('profile.lock',))
        self.artifact_root = Path(artifact_root).resolve()
        self.dataset_root = Path(dataset_root).resolve() if dataset_root is not None else self.directory / 'datasets'
        self._stack, self._closed = ExitStack(), False
        self._session, self._session_lock = None, RLock()
        self._maintenance_lock = RLock()
        self._capacity_lock = RLock()
        self._backpressure = set()
        try:
            self._stack.enter_context(held_anchor(self.directory / 'profile.lock'))
            if (self.directory / 'restore-in-progress.json').exists():
                raise StratboxValueError('profile.restore_incomplete')
            if (self.directory / 'journal' / 'writer-closed.json').exists():
                raise StratboxValueError('profile.writer_namespace_closed')
            self.artifact_root.mkdir(parents=True, exist_ok=True)
            state = SQLiteSourceState(self.directory / 'source-state.sqlite', **self.limits.source_state)
            self._stack.callback(state.close)
            self._store = StateEvidenceStore.open(self.directory / 'journal',
                payload_codecs=payload_codecs, **self.limits.journal)
            self._stack.callback(self._store.close)
            journal = self._store.journal
            owned = {'source_state': state, 'effect_state': FileEffectState(self.directory / 'effects', **self.limits.effects),
                'notification_state': FileNotificationState(self.directory / 'notifications', **self.limits.notifications),
                'filestore': LocalFileStore(str(self.artifact_root), locations=file_locations),
                'datasets': FileDatasetStore(self.dataset_root)}
            owned['dataset_reader'] = owned['dataset_writer'] = owned['datasets']
            extra = dict(providers or {})
            if extra.keys() & owned.keys():
                raise StratboxValueError('profile.owned_provider_override')
            self.providers = {**owned, **extra}
            # This registration is durable before work can consume journal space.
            checkpoint = state.checkpoint(journal.stream_id)
            applied = checkpoint.applied_through if checkpoint else 0
            journal_checkpoint = journal.checkpoint()
            if applied < journal_checkpoint.retained_after:
                raise StratboxValueError('source_state.checkpoint_expired')
            registered = journal_checkpoint.consumers.get('source-state')
            if registered is not None and registered > applied:
                raise StratboxValueError('source_state.acknowledgement_ahead')
            # A process may exit after the SQLite transaction and before the
            # journal acknowledgement. Preserve that older protected cursor so
            # normal projection replay can complete the original handshake.
            journal.register_consumer('source-state', after=applied if registered is None else registered)
            bind_source_state(self._store, state)
        except BaseException:
            self._stack.close()
            raise


    @property
    def journal(self):
        return self._store.journal

    @property
    def store(self):
        return self._store

    def session(self, **configuration):
        """Construct exactly one service around this profile's actual owners."""
        with self._session_lock:
            if self._closed:
                raise ExecutionFailure('profile.closed')
            if configuration.get('store', self.store) is not self.store:
                raise StratboxValueError('profile.owned_provider_override')
            if self._session is None:
                from stratbox.core.execution.service import ExecutionService
                supplied = configuration.get('providers', self.providers)
                if supplied.keys() != self.providers.keys() or any(
                        supplied[role] is not provider for role, provider in self.providers.items()):
                    raise StratboxValueError('profile.owned_provider_override')
                configuration.update(providers=self.providers, store=self.store,
                                     admission_guard=self.admit)
                self._session = ExecutionService(**configuration)
            return self._session

    def admit(self, context):
        from stratbox.core.runtime.maintenance import admit_profile
        return admit_profile(self, context)

    def maintain(self, **options):
        from stratbox.core.runtime.maintenance import maintain_profile
        with self._maintenance_lock:
            return maintain_profile(self, **options)

    def preview_maintenance(self, *, policy=None):
        from stratbox.core.runtime.maintenance import preview_maintenance
        with self._maintenance_lock:
            return preview_maintenance(self, policy=policy)

    def usage(self):
        from stratbox.core.runtime.maintenance import physical_usage
        checkpoint = self.journal.checkpoint()
        applied = self.providers['source_state'].checkpoint(self.journal.stream_id)
        return {'source_state': self.providers['source_state'].storage_usage(),
                'effects': dict(self.providers['effect_state'].usage()),
                'notifications': self.providers['notification_state'].recovery_metadata(),
                'journal': checkpoint,
                'ledger': dict(self.store.usage()),
                'projection_backlog': checkpoint.tail - (applied.applied_through if applied else 0),
                'physical': physical_usage(self),
                'filesystem_free_bytes': shutil.disk_usage(self.directory).free}

    def export_recovery(self, destination, **options):
        from stratbox.core.recovery import export_recovery_package
        from stratbox.core.recovery.contracts import RecoveryLimits
        if self._session is None:
            raise ExecutionFailure('profile.closed')
        options.setdefault('limits', RecoveryLimits(**self.limits.recovery))
        with self._maintenance_lock:
            return export_recovery_package(self._session, destination, **options)

    def close(self):
        with self._maintenance_lock, self._session_lock:
            if self._closed:
                return
            try:
                if self._session is not None:
                    self._session.close(wait=True)
            finally:
                self._closed = True
                self._stack.close()

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.close()
