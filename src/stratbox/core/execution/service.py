"""Public composition and lifecycle facade for one bounded execution system."""
from __future__ import annotations
from contextlib import ExitStack
from functools import partial
from stratbox.core.execution.coordinator.engine import Coordinator
from stratbox.core.execution.state.snapshots import WorkloadSnapshot


class ExecutionService:
    """Compose one runtime around a volatile or caller-owned canonical store."""

    def __init__(self, *, providers=None, settings=None, store=None, observer=None, admission_guard=None,
                 build_identity=None, error_catalog=None, catalog_identity=None, payload_codecs=None):
        from stratbox.shared.errors import StratboxTypeError, standard_error_catalog
        from stratbox.shared.build import implementation_identity
        from stratbox.core.execution.contracts import ExecutionSettings
        from stratbox.core.notifications import MemoryNotificationState
        from stratbox.core.observability.observers import ObserverDispatcher
        from stratbox.core.observability.diagnostics.registry import DiagnosticRegistry
        from stratbox.core.observability.facts import FactPublisher
        from stratbox.core.storage.evidence.acceptance import commit_acceptance
        from stratbox.core.storage.evidence.store import StateEvidenceStore
        from stratbox.core.runtime.capabilities import available_provider
        from stratbox.core.runtime.lifecycle import LifecycleProvider
        from stratbox.core.runtime.products import ProductsProvider
        from stratbox.core.runtime.source_projection import advance_source_state, bind_source_state
        from stratbox.core.storage.source_state import MemorySourceState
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
        with ExitStack() as rollback:
            if store is None:
                store = StateEvidenceStore.memory(capacity=settings.event_capacity)
                rollback.callback(store.close)
            journal = getattr(store, 'journal', None)
            evidence = getattr(store, 'evidence', None)
            acceptance = getattr(store, 'acceptance', None)
            capacity = getattr(store, 'capacity', None)
            lifecycle = getattr(store, 'lifecycle', None)
            products = getattr(store, 'products', None)
            required_ports = (
                (store, ('bind_payload_codecs', 'bind_source_state')),
                (journal, ('append', 'read', 'read_page', 'checkpoint', 'refresh',
                    'register_consumer', 'acknowledge', 'unregister_consumer', 'archive', 'prune')),
                (evidence, ('accepted_record', 'accepted_summary', 'accepted_fact', 'value', 'value_size',
                    'read_object', 'proof', 'observation_proof', 'authority', 'dependencies', 'resolve_fact',
                    'acceptance_records', 'acceptance_page', 'retirement_records', 'verify_qualification_reliance',
                    'knowledge_cut', 'basis_uses', 'changes', 'currentness', 'impact', 'qualifications',
                    'supersession_candidate')),
                (acceptance, ('commit_acceptance', 'resolve_commit', 'pin', 'prepare_value',
                    'retain_prepared', 'release_prepared')),
                (capacity, ('reserve_work', 'release_work', 'reconcile_projection_capacity')),
                (lifecycle, ('observe_change', 'resolve_change')),
                (products, ('product_token', 'product_edition', 'product_edition_record',
                    'product_editions', 'product_history', 'product_transition_detail',
                    'commit_product_transition', 'resolve_product_transition', 'register_product_delivery',
                    'record_product_delivery', 'product_delivery', 'resolve_product_delivery',
                    'product_deliveries')),
            )
            if any(not callable(getattr(port, name, None)) for port, methods in required_ports for name in methods):
                raise StratboxTypeError('evidence.provider_unsupported')
            if (not isinstance(getattr(journal, 'stream_id', None), str)
                    or getattr(evidence, 'stream_id', None) != journal.stream_id
                    or not hasattr(store, 'bound_source_state')
                    or not hasattr(getattr(store, 'payload_codecs', None), 'descriptors')):
                raise StratboxTypeError('evidence.provider_unsupported')
            if payload_codecs is not None:
                store.bind_payload_codecs(payload_codecs)
            if 'source_state' not in providers:
                bound_state = store.bound_source_state
                providers['source_state'] = bound_state if bound_state is not None else MemorySourceState()
            source_state = available_provider(providers.get('source_state'))
            bind_source_state(store, source_state)
            advance_projection = partial(advance_source_state, journal=journal, evidence=evidence,
                reconcile_capacity=capacity.reconcile_projection_capacity)
            build = build_identity if build_identity is not None else implementation_identity()
            values = OwnedValues(max_bytes=settings.max_retained_bytes)
            staging = StagedValueStore(directory=settings.staging_directory,
                max_bytes=settings.max_staged_bytes, max_objects=settings.max_staged_objects,
                max_readers=settings.max_staged_readers)
            rollback.callback(staging.close)
            scheduler = Scheduling(settings)
            rollback.callback(scheduler.pool.shutdown, wait=True)
            coordinator = Coordinator(providers=providers, settings=settings, journal=journal, evidence=evidence,
                values=values, staging=staging, scheduler=scheduler, build_identity=build,
                error_catalog=errors, catalog_identity=catalog_identity)
            condition = coordinator._condition
            coordinator.effects = EffectOwner(lambda: providers.get('effect_state'),
                capacity=settings.effect_capacity)
            providers.setdefault('lifecycle', LifecycleProvider(evidence, providers=providers,
                observe_change=lifecycle.observe_change, resolve_change=lifecycle.resolve_change,
                advance_source_state=advance_projection, effect_lookup=coordinator.effects.lookup))
            providers.setdefault('products', ProductsProvider(evidence, products=products,
                lifecycle=providers['lifecycle'], effect_lookup=coordinator.effects.lookup))
            coordinator.work = WorkValues(values=values, staging=staging,
                condition=condition, providers=providers)
            coordinator.admission = Admission(settings=settings, providers=providers, journal=journal,
                capacity=capacity,
                guard=admission_guard, error_catalog=errors, condition=condition,
                scheduler=scheduler, retain=coordinator._retain_diagnostic, record=coordinator._fact,
                effect_lookup=coordinator.effects.lookup)
            coordinator.acceptance_commit = partial(commit_acceptance, acceptance)
            coordinator.acceptance = Acceptance(values=values, condition=condition,
                worker_local=coordinator._worker_local, settings=settings, commit_group=coordinator._commit_acceptance,
                pinned=coordinator._pinned_accepted, authority=evidence.authority,
                prepare_value=acceptance.prepare_value, retain_prepared=acceptance.retain_prepared,
                release_prepared=acceptance.release_prepared,
                qualification_reliance=evidence.verify_qualification_reliance,
                stream_id=journal.stream_id)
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
                diagnostic=coordinator._diagnostic, evidence=evidence, pin=acceptance.pin, condition=condition)
            dispatcher = None
            if observer is not None:
                dispatcher = ObserverDispatcher(observer, capacity=settings.observer_queue_capacity,
                    byte_capacity=settings.observer_queue_bytes,
                    diagnostic_capacity=settings.observer_diagnostic_capacity, error_catalog=errors)
                rollback.callback(dispatcher.close)
            coordinator._observer_dispatcher = dispatcher
            coordinator.diagnostics = DiagnosticRegistry()
            coordinator.facts = FactPublisher(append=journal.append, observer=dispatcher)
            self._coordinator, self._store = coordinator, store
            self._advance_projection = advance_projection
            coordinator.start()
            rollback.pop_all()

    def submit(self, plan, *, timeout=None, expected_catalog=None, catalog_snapshot=None):
        if catalog_snapshot is not None:
            declared=tuple(sorted(({'codec_id':spec.codec_id,'schema':spec.schema,'identity':spec.identity}
                for domain in catalog_snapshot.domains.domains.values() for spec in domain.payload_codecs),
                key=lambda item:item['codec_id']))
            if declared!=self._store.payload_codecs.descriptors:
                from stratbox.shared.errors import StratboxValueError
                raise StratboxValueError('evidence.payload_codec_conflict')
        return self._coordinator.submit(plan, timeout=timeout, expected_catalog=expected_catalog, catalog_snapshot=catalog_snapshot)

    def run(self, plan, *, timeout=None, expected_catalog=None, catalog_snapshot=None):
        return self.submit(plan, timeout=timeout, expected_catalog=expected_catalog, catalog_snapshot=catalog_snapshot).result()

    def status(self, run_id): return self._coordinator.status(run_id)

    def workload_snapshot(self, run_id: str) -> WorkloadSnapshot:
        """Read the workload of a live or retained run by ID."""
        return self._coordinator.workload_snapshot(run_id)

    def cancel(self, run_id, scope_id=None): return self._coordinator.cancel(run_id, scope_id)
    def result(self, run_id, timeout=None): return self._coordinator.result(run_id, timeout)
    def wait_closed(self, timeout=None): return self._coordinator.wait_closed(timeout)
    def close(self, *, wait=True, cancel=False): self._coordinator.close(wait=wait, cancel=cancel)
    def admission_pause(self, *, timeout=None): return self._coordinator.admission_pause(timeout=timeout)
    def protected_accepted_uses(self, refs): return self._coordinator.protected_accepted_uses(refs)
    def invalidate_accepted_uses(self, refs): return self._coordinator.invalidate_accepted_uses(refs)
    def resolve_provider(self, role): return self._coordinator.admission.resolve_provider(role)

    def advance_source_state(self, *, max_pages=10, page_limit=1000, consumer_id='source-state'):
        return self._advance_projection(self.resolve_provider('source_state'),
            max_pages=max_pages, page_limit=page_limit, consumer_id=consumer_id)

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
    def evidence(self): return self._coordinator.evidence
    @property
    def store(self):
        """Expose the canonical administrative owner for profile and recovery work."""
        return self._store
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
