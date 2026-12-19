"""One local operating owner set, writer anchor and execution service."""
from __future__ import annotations

from contextlib import ExitStack
from pathlib import Path
from types import MappingProxyType
from threading import RLock
import shutil

from stratbox.shared.errors import StratboxValueError
from stratbox.shared.errors.failures import ExecutionFailure
from stratbox.core.runtime.profiles.contracts import PersistentLimits
from stratbox.core.runtime.session import SessionAttachment


_PROFILE_ROLES = frozenset({
    'source_state', 'effect_state', 'notification_state', 'filestore',
    'datasets', 'dataset_reader', 'dataset_writer',
})


class OperatingProfile:
    """Own local state independently of catalog discovery or SDK projection."""
    def __init__(self, directory, *, artifact_root, dataset_root=None, file_locations=(), limits=None,
                 settings=None, providers=None, provider_discovery=None, provider_policy=None, payload_codecs=None,
                 build_identity=None, catalog_identity=None, error_catalog=None, observer=None):
        from stratbox.core.runtime.activation import RuntimeActivation
        from stratbox.core.runtime.configuration import RuntimeConfiguration
        from stratbox.core.storage.ownership_lock import held_anchor
        from stratbox.core.storage.source_state import SQLiteSourceState
        from stratbox.core.storage.filestore import LocalFileStore
        from stratbox.core.storage.datasets import FileDatasetStore
        from stratbox.core.effects.state import FileEffectState
        from stratbox.core.storage.evidence.store import StateEvidenceStore
        from stratbox.core.runtime.source_projection import bind_source_state
        from stratbox.core.notifications.state import FileNotificationState
        self.directory, self.limits = Path(directory).resolve(), limits or PersistentLimits()
        self.configuration = RuntimeConfiguration(settings, providers, provider_discovery,
                                                  provider_policy=provider_policy, limits=self.limits)
        if self.configuration.providers.keys() & _PROFILE_ROLES:
            raise StratboxValueError('profile.owned_provider_override')
        self._build_identity, self._build_lock = build_identity, RLock()
        self._service_options = MappingProxyType({
            'catalog_identity': catalog_identity, 'error_catalog': error_catalog,
            'observer': observer, 'payload_codecs': payload_codecs,
        })
        from stratbox.core.storage.evidence.value_codecs import PayloadCodecs,read_payload_codec_requirements
        read_payload_codec_requirements(self.directory/'journal',PayloadCodecs(payload_codecs or ()))
        from stratbox.core.storage.schema import ensure_directory_schema
        ensure_directory_schema(self.directory, 'profile', ignored=('profile.lock',))
        self.artifact_root = Path(artifact_root).resolve()
        self.dataset_root = Path(dataset_root).resolve() if dataset_root is not None else self.directory / 'datasets'
        self._stack = ExitStack()
        self._activation = None
        self._attachment = SessionAttachment(lambda: ExecutionFailure('profile.closed'), cleanup=self._close_resources)
        self._capacity_lock = RLock()
        self._backpressure = set()
        try:
            self._stack.enter_context(held_anchor(self.directory / 'profile.lock'))
            if (self.directory / 'restore-in-progress.json').exists():
                raise StratboxValueError('profile.restore_incomplete')
            if (self.directory / 'journal' / 'writer-closed.json').exists():
                raise StratboxValueError('profile.writer_namespace_closed')
            self.artifact_root.mkdir(parents=True, exist_ok=True)
            state = self._own(SQLiteSourceState(self.directory / 'source-state.sqlite', **self.limits.source_state))
            self._store = self._own(StateEvidenceStore.open(self.directory / 'journal',
                payload_codecs=payload_codecs, **self.limits.journal))
            journal = self._store.journal
            owned = {
                'source_state': state,
                'effect_state': self._own(FileEffectState(self.directory / 'effects', **self.limits.effects)),
                'notification_state': self._own(FileNotificationState(
                    self.directory / 'notifications', **self.limits.notifications)),
                'filestore': self._own(LocalFileStore(str(self.artifact_root), locations=file_locations)),
                'datasets': self._own(FileDatasetStore(self.dataset_root)),
            }
            owned['dataset_reader'] = owned['dataset_writer'] = owned['datasets']
            self.configured_providers = MappingProxyType({**self.configuration.providers, **owned})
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
            self._activation = RuntimeActivation(self.configuration, store=self._store, kind='local')
            for role, provider in owned.items():
                self._activation.register(role, provider)
        except BaseException:
            self._close_resources()
            raise

    def _own(self, provider):
        close = getattr(provider, 'close', None)
        if callable(close):
            self._stack.callback(close)
        return provider

    def _close_resources(self):
        failures = []
        try:
            if self._activation is not None:
                failures.extend(self._activation.close())
        except BaseException:
            failures.append(ExecutionFailure('execution.cleanup_failed', context={'subject': 'activation'}))
        finally:
            try:
                self._stack.close()
            except BaseException:
                failures.append(ExecutionFailure('execution.cleanup_failed', context={'subject': 'profile'}))
        return tuple(failures)

    @property
    def journal(self):
        return self._store.journal

    @property
    def store(self):
        return self._store

    @property
    def providers(self):
        return self._activation.providers

    @property
    def build_identity(self):
        with self._build_lock:
            if self._build_identity is None:
                from stratbox.shared.build import implementation_identity
                self._build_identity = implementation_identity()
            return self._build_identity

    def describe_role(self, role):
        return self._activation.describe_role(role)

    def provider_read_operations(self, role):
        """Return selected operation names without attaching an execution service."""
        return self._activation.provider_read_operations(role)

    def session_if_started(self):
        return self._attachment.session_if_started()

    def session(self):
        """Construct exactly one service around this profile's actual owners."""
        return self._attachment.attach(self._create_service)

    def _create_service(self):
        from stratbox.core.execution.service import ExecutionService
        from stratbox.core.observability.timing_history import TimingHistory

        history = self._own(TimingHistory(self.directory / 'execution-timing.json'))
        return ExecutionService._attach(self._activation, **self._service_options,
            build_identity=self.build_identity, admission_guard=self.admit, cleanup=self._attachment.finish,
            timing_history=history)

    def admit(self, context):
        from stratbox.core.runtime.maintenance import admit_profile
        with self._attachment.resource_use(draining=context.phase != 'plan'):
            return admit_profile(self, context)

    def maintain(self, **options):
        from stratbox.core.runtime.maintenance import maintain_profile
        with self._attachment.administration() as session:
            return maintain_profile(self, session=session, **options)

    def preview_maintenance(self, *, policy=None):
        from stratbox.core.runtime.maintenance import preview_maintenance
        with self._attachment.administration() as session:
            return preview_maintenance(self, session=session, policy=policy)

    def usage(self):
        with self._attachment.administration():
            return self._usage()

    def _usage(self):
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
        from stratbox.core.recovery.contracts import RecoveryLimits
        from stratbox.core.recovery.export import export_recovery_cut
        if options.get('limits') is None:
            options['limits'] = RecoveryLimits(**self.limits.recovery)
        with self._attachment.administration() as session:
            pause = session.admission_pause if session is not None else None
            return export_recovery_cut(self.store, self.providers, destination, pause=pause, **options)

    def close(self, *, wait=True, cancel=False):
        self._attachment.close(wait=wait, cancel=cancel)

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.close()
