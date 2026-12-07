"""Public composition and lifecycle facade for one bounded execution system."""
from __future__ import annotations
from functools import partial
from stratbox.core.execution.coordinator.engine import Coordinator


class ExecutionService:
    def __init__(self, *, providers=None, settings=None, journal=None, observer=None, admission_guard=None,
                 build_identity=None, error_catalog=None, catalog_identity=None, payload_codecs=None):
        from stratbox.shared.errors import StratboxTypeError, standard_error_catalog
        from stratbox.shared.build import implementation_identity
        from stratbox.core.execution.contracts import ExecutionSettings
        from stratbox.core.notifications import MemoryNotificationState
        from stratbox.core.observability.journal.stream import MemoryJournal
        from stratbox.core.observability.observers import ObserverDispatcher
        from stratbox.core.observability.diagnostics.registry import DiagnosticRegistry
        from stratbox.core.observability.facts import FactPublisher
        from stratbox.core.storage.evidence.acceptance import commit_acceptance
        from stratbox.core.storage.staged_values import StagedValueStore
        from stratbox.core.execution.values.owned import OwnedValues
        from stratbox.core.execution.scheduling import Scheduling
        from stratbox.core.execution.values.work import WorkValues
        from stratbox.core.effects.execution import EffectOwner
        from stratbox.core.execution.admission.owner import Admission
        from stratbox.core.execution.acceptance.engine import Acceptance
        from stratbox.core.execution.acceptance.scopes import ScopeAcceptance
        from stratbox.core.execution.graph.engine import GraphEngine
        from stratbox.core.execution.runner.invocation import Runner

        if observer is not None and not callable(observer):
            raise StratboxTypeError('observation.callback_required')
        if admission_guard is not None and not callable(admission_guard):
            raise StratboxTypeError('admission.guard_callable_required')
        settings = settings or ExecutionSettings()
        providers = dict(providers or {})
        providers.setdefault('notification_state', MemoryNotificationState())
        errors = error_catalog if error_catalog is not None else standard_error_catalog()
        journal = journal if journal is not None else MemoryJournal(settings.event_capacity)
        if payload_codecs is not None:
            journal.bind_payload_codecs(payload_codecs)
        required_journal_ports = ('append', 'commit_acceptance', 'resolve_commit',
            'authority', 'prepare_value', 'retain_prepared', 'release_prepared', 'reserve_work',
            'release_work', 'bind_source_state', 'read', 'read_page', 'checkpoint',
            'acceptance_records', 'resolve_fact')
        if any(not callable(getattr(journal, name, None)) for name in required_journal_ports):
            raise StratboxTypeError('evidence.provider_unsupported')
        if 'source_state' not in providers:
            from stratbox.core.storage.source_state import MemorySourceState
            bound_state = getattr(journal, 'bound_source_state', None)
            providers['source_state'] = bound_state if bound_state is not None else MemorySourceState()
        from stratbox.core.runtime.lifecycle import LifecycleProvider
        providers.setdefault('lifecycle', LifecycleProvider(journal, providers=providers, effect_lookup=lambda identity: coordinator.effects.lookup(identity)))
        from stratbox.core.runtime.products import ProductsProvider
        providers.setdefault('products', ProductsProvider(journal, lifecycle=providers['lifecycle'],
            effect_lookup=lambda identity: coordinator.effects.lookup(identity)))
        from stratbox.core.runtime.capabilities import available_provider
        journal.bind_source_state(available_provider(providers.get('source_state')))
        build = build_identity if build_identity is not None else implementation_identity()
        values = OwnedValues(max_bytes=settings.max_retained_bytes)
        staging = StagedValueStore(directory=settings.staging_directory,
            max_bytes=settings.max_staged_bytes, max_objects=settings.max_staged_objects,
            max_readers=settings.max_staged_readers)
        scheduler = dispatcher = None
        try:
            scheduler = Scheduling(settings)
            coordinator = Coordinator(providers=providers, settings=settings, journal=journal,
                values=values, staging=staging, scheduler=scheduler, build_identity=build,
                error_catalog=errors, catalog_identity=catalog_identity)
            condition = coordinator._condition
            coordinator.work = WorkValues(values=values, staging=staging,
                condition=condition, providers=providers)
            coordinator.effects = EffectOwner(lambda: providers.get('effect_state'),
                capacity=settings.effect_capacity)
            coordinator.admission = Admission(settings=settings, providers=providers, journal=journal,
                guard=admission_guard, error_catalog=errors, condition=condition,
                scheduler=scheduler, retain=coordinator._retain_diagnostic, record=coordinator._fact,
                effect_lookup=coordinator.effects.lookup)
            coordinator.acceptance_commit = partial(commit_acceptance, journal)
            coordinator.acceptance = Acceptance(values=values, condition=condition,
                worker_local=coordinator._worker_local, settings=settings, commit_group=coordinator._commit_acceptance,
                pinned=coordinator._pinned_accepted, authority=journal.authority,
                prepare_value=journal.prepare_value, retain_prepared=journal.retain_prepared,
                release_prepared=journal.release_prepared,
                qualification_reliance=journal.verify_qualification_reliance,
                stream_id=getattr(journal, 'stream_id', None))
            coordinator.scopes = ScopeAcceptance(values=values, records=coordinator.acceptance.records,
                commit_group=coordinator._commit_acceptance, diagnostic=coordinator._scope_diagnostic)
            coordinator.graph = GraphEngine(settings=settings, condition=condition, values=values,
                staging=staging, admission=coordinator.admission, scheduler=scheduler,
                scopes=coordinator.scopes, effects=coordinator.effects, record=coordinator._fact,
                diagnostic=coordinator._diagnostic, findings=coordinator._findings,
                failure=coordinator._record_failure, scope_diagnostic=coordinator._scope_diagnostic,
                failed=lambda: coordinator._state == 'failed',
                refresh_deadline=coordinator._refresh_deadline)
            coordinator.runner = Runner(values=values, settings=settings,
                worker_local=coordinator._worker_local, context=coordinator._context,
                diagnostic=coordinator._diagnostic, journal=journal, condition=condition)
            if observer is not None:
                dispatcher = ObserverDispatcher(observer, capacity=settings.observer_queue_capacity,
                    byte_capacity=settings.observer_queue_bytes,
                    diagnostic_capacity=settings.observer_diagnostic_capacity, error_catalog=errors)
            coordinator._observer_dispatcher = dispatcher
            coordinator.diagnostics = DiagnosticRegistry()
            coordinator.facts = FactPublisher(journal, dispatcher)
            self._coordinator = coordinator
            coordinator.start()
        except BaseException:
            if dispatcher is not None:
                dispatcher.close()
            if scheduler is not None:
                scheduler.pool.shutdown(wait=True)
            staging.close()
            raise

    def submit(self, plan, *, timeout=None, expected_catalog=None, catalog_snapshot=None):
        if catalog_snapshot is not None:
            declared=tuple(sorted(({'codec_id':spec.codec_id,'schema':spec.schema,'identity':spec.identity}
                for domain in catalog_snapshot.domains.domains.values() for spec in domain.payload_codecs),
                key=lambda item:item['codec_id']))
            if declared!=self.journal.payload_codecs.descriptors:
                from stratbox.shared.errors import StratboxValueError
                raise StratboxValueError('evidence.payload_codec_conflict')
        return self._coordinator.submit(plan, timeout=timeout, expected_catalog=expected_catalog, catalog_snapshot=catalog_snapshot)

    def run(self, plan, *, timeout=None, expected_catalog=None, catalog_snapshot=None):
        return self.submit(plan, timeout=timeout, expected_catalog=expected_catalog, catalog_snapshot=catalog_snapshot).result()

    def status(self, run_id): return self._coordinator.status(run_id)
    def cancel(self, run_id, scope_id=None): return self._coordinator.cancel(run_id, scope_id)
    def result(self, run_id, timeout=None): return self._coordinator.result(run_id, timeout)
    def wait_closed(self, timeout=None): return self._coordinator.wait_closed(timeout)
    def close(self, *, wait=True, cancel=False): self._coordinator.close(wait=wait, cancel=cancel)
    def admission_pause(self, *, timeout=None): return self._coordinator.admission_pause(timeout=timeout)
    def protected_accepted_uses(self, refs): return self._coordinator.protected_accepted_uses(refs)
    def invalidate_accepted_uses(self, refs): return self._coordinator.invalidate_accepted_uses(refs)
    def resolve_provider(self, role): return self._coordinator.admission.resolve_provider(role)
    def lookup_effect(self, effect_id): return self._coordinator.effects.lookup(effect_id)
    def reconcile_effect(self, effect_id, lookup): return self._coordinator.effects.reconcile(effect_id, lookup)

    @property
    def state(self): return self._coordinator.state
    @property
    def failure(self): return self._coordinator.failure
    @property
    def providers(self): return self._coordinator.providers
    @property
    def settings(self): return self._coordinator.settings
    @property
    def journal(self): return self._coordinator.journal
    @property
    def error_catalog(self): return self._coordinator.error_catalog
    @property
    def catalog_identity(self): return self._coordinator.catalog_identity
    @property
    def build_identity(self): return self._coordinator.build_identity
    @property
    def staging(self): return self._coordinator.staging
    @property
    def quiescent(self): return self._coordinator.quiescent
    @property
    def active_physical_count(self): return self._coordinator.active_physical_count
    def value_statistics(self): return self._coordinator.value_statistics()
    def observer_status(self): return self._coordinator.observer_status()

    def statistics(self): return self._coordinator.statistics()

    def __enter__(self): return self
    def __exit__(self, *_): self.close()
