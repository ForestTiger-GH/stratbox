"""Public composition and lifecycle facade for one bounded execution system."""
from __future__ import annotations
from contextlib import ExitStack, contextmanager, suppress
from functools import partial
from stratbox.core.execution.coordinator.engine import Coordinator
from stratbox.core.execution.activity import ActivitySnapshot
from stratbox.core.execution.estimation import RunEstimate
from stratbox.core.execution.progress import ObligationProgressSnapshot, ProgressSnapshot, ScopeProgressSnapshot
from stratbox.core.execution.state.snapshots import ProgressGroup, WorkloadSnapshot
from stratbox.core.execution.work_accounting import SessionWorkAccountingSnapshot, WorkAccountingSnapshot


@contextmanager
def _startup_resources():
    """Unwind provisional resources without replacing the startup failure."""
    rollback = ExitStack()
    try:
        yield rollback
    except BaseException:
        with suppress(BaseException):
            rollback.close()
        raise
    else:
        rollback.pop_all()


class ExecutionService:
    """Attach the execution owners to one activated working environment."""

    def __init__(self, *, providers=None, settings=None, store=None, observer=None, admission_guard=None,
                 build_identity=None, error_catalog=None, catalog_identity=None, payload_codecs=None,
                 provider_discovery=True):
        from stratbox.core.runtime.configuration import RuntimeConfiguration

        configuration = RuntimeConfiguration(settings=settings, providers=providers,
            provider_discovery=provider_discovery)
        self._open_activation(configuration, store, observer=observer,
            admission_guard=admission_guard, build_identity=build_identity, error_catalog=error_catalog,
            catalog_identity=catalog_identity, payload_codecs=payload_codecs)

    @classmethod
    def _open(cls, configuration, *, store=None, **options):
        service = cls.__new__(cls)
        service._open_activation(configuration, store, **options)
        return service

    def _open_activation(self, configuration, store, **options):
        from stratbox.core.runtime.activation import RuntimeActivation
        from stratbox.core.storage.evidence.store import StateEvidenceStore

        resources = ExitStack()
        activation = None
        kind = 'external_store'
        try:
            if store is None:
                kind = 'memory'
                store = StateEvidenceStore.memory(capacity=configuration.settings.event_capacity)
                resources.callback(store.close)
            activation = RuntimeActivation(configuration, store=store, kind=kind, resources=resources)
            self._attach_activation(activation, **options)
        except BaseException:
            with suppress(BaseException):
                if activation is not None:
                    activation.close()
                else:
                    resources.close()
            raise

    @classmethod
    def _attach(cls, activation, **options):
        service = cls.__new__(cls)
        service._attach_activation(activation, **options)
        return service

    def _attach_activation(self, activation, *, observer=None, admission_guard=None,
                           build_identity=None, error_catalog=None, catalog_identity=None,
                           payload_codecs=None, cleanup=None, _clock_ns=None, timing_history=None):
        from time import monotonic_ns
        from stratbox.shared.errors import StratboxTypeError, standard_error_catalog
        from stratbox.shared.build import implementation_identity
        from stratbox.core.notifications import MemoryNotificationState
        from stratbox.core.observability.observers import ObserverDispatcher
        from stratbox.core.observability.diagnostics.registry import DiagnosticRegistry
        from stratbox.core.observability.facts import FactPublisher
        from stratbox.core.storage.evidence.acceptance import commit_acceptance
        from stratbox.core.runtime.lifecycle import LifecycleProvider
        from stratbox.core.runtime.products import ProductsProvider
        from stratbox.core.runtime.source_projection import advance_source_state, bind_source_state
        from stratbox.core.storage.source_state import MemorySourceState
        from stratbox.core.storage.staged_values import StagedValueStore
        from stratbox.core.execution.values.owned import OwnedValues
        from stratbox.core.execution.scheduling import Scheduling
        from stratbox.core.execution.work.owner import WorkOwner
        from stratbox.core.effects.execution import EffectOwner
        from stratbox.core.execution.admission.owner import Admission
        from stratbox.core.execution.admission.reliance import InputRelianceAdmission
        from stratbox.core.execution.acceptance.engine import Acceptance
        from stratbox.core.execution.acceptance.scopes import ScopeAcceptance
        from stratbox.core.execution.graph.control import GraphControl
        from stratbox.core.execution.graph.engine import GraphEngine
        from stratbox.core.execution.runner.backends.local import LocalPythonBackend
        from stratbox.core.execution.runner.invocation import Runner

        if observer is not None and not callable(observer):
            raise StratboxTypeError('observation.callback_required')
        if admission_guard is not None and not callable(admission_guard):
            raise StratboxTypeError('admission.guard_callable_required')
        settings, store = activation.configuration.settings, activation.store
        errors = error_catalog if error_catalog is not None else standard_error_catalog()
        activation.claim_service()
        with _startup_resources() as rollback:
            rollback.callback(activation.release_service)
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
            providers = activation.providers
            bound_state = store.bound_source_state
            ensure_state = getattr(store, 'ensure_default_source_state', None)
            if 'source_state' not in providers and bound_state is None and not callable(ensure_state):
                raise StratboxTypeError('evidence.provider_unsupported')
            if payload_codecs is not None:
                store.bind_payload_codecs(payload_codecs)

            def selected_adapter(role):
                selected = activation.peek(role)
                return selected.adapter if selected is not None else None

            if 'source_state' in providers:
                bind_source_state(store, selected_adapter('source_state'))
            else:
                source_state = (bound_state if bound_state is not None else
                    ensure_state(MemorySourceState, bind_source_state))
                activation.register('source_state', source_state)
                rollback.callback(activation.unregister, 'source_state')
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
            effects = EffectOwner(lambda: activation.configured_value('effect_state'),
                capacity=settings.effect_capacity)
            if 'notification_state' not in providers:
                activation.register('notification_state', MemoryNotificationState())
                rollback.callback(activation.unregister, 'notification_state')
            if 'lifecycle' not in providers:
                activation.register('lifecycle', LifecycleProvider(evidence,
                    providers=selected_adapter, publications=lifecycle, observe_change=lifecycle.observe_change,
                    resolve_change=lifecycle.resolve_change, advance_source_state=advance_projection,
                    effect_lookup=effects.lookup))
                rollback.callback(activation.unregister, 'lifecycle')
            if 'products' not in providers:
                activation.register('products', ProductsProvider(evidence, products=products,
                    lifecycle=selected_adapter('lifecycle'),
                    effect_lookup=effects.lookup))
                rollback.callback(activation.unregister, 'products')
            input_reliance_admission = InputRelianceAdmission(values=values, evidence=evidence)
            coordinator = Coordinator(settings=settings, journal=journal, evidence=evidence, values=values,
                input_reliance_admission=input_reliance_admission,
                staging=staging, scheduler=scheduler, build_identity=build, error_catalog=errors,
                catalog_identity=catalog_identity, cleanup=cleanup if cleanup is not None else activation.close,
                clock_ns=monotonic_ns if _clock_ns is None else _clock_ns, timing_history=timing_history)
            condition = coordinator._condition
            coordinator.effects = effects
            coordinator.work = WorkOwner(values=values, staging=staging, condition=condition,
                scheduler=scheduler, runtime=activation, max_retained_bytes=settings.max_retained_bytes,
                clock_ns=coordinator.clock_ns)
            coordinator.admission = Admission(settings=settings, runtime=activation, journal=journal,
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
                input_reliance_admission=input_reliance_admission,
                stream_id=journal.stream_id)
            coordinator.scopes = ScopeAcceptance(values=values, records=coordinator.acceptance.records,
                commit_group=coordinator._commit_acceptance, diagnostic=coordinator._scope_diagnostic)
            control = GraphControl(values=values, records=coordinator.acceptance.records,
                scopes=coordinator.scopes, evidence=evidence, reliance=input_reliance_admission,
                pin=acceptance.pin, condition=condition, max_bytes=settings.max_retained_bytes,
                current=coordinator._control_current, publish=coordinator._publish_control)
            coordinator.scopes.control = control
            coordinator.graph = GraphEngine(settings=settings, condition=condition, values=values,
                staging=staging, admission=coordinator.admission, scheduler=scheduler,
                scopes=coordinator.scopes, effects=coordinator.effects, record=coordinator._fact,
                diagnostic=coordinator._diagnostic, findings=coordinator._findings,
                failure=coordinator._record_failure, scope_diagnostic=coordinator._scope_diagnostic,
                failed=lambda: coordinator._state == 'failed',
                refresh_deadline=coordinator._refresh_deadline, control=control)
            coordinator.runner = Runner(backend=LocalPythonBackend(), values=values, settings=settings,
                worker_local=coordinator._worker_local, context=coordinator._context,
                diagnostic=coordinator._diagnostic, evidence=evidence, pin=acceptance.pin, condition=condition,
                input_reliance_admission=input_reliance_admission,
                measure_invocation=coordinator.work.measure_invocation, clock_ns=coordinator.clock_ns)
            dispatcher = None
            if observer is not None:
                dispatcher = ObserverDispatcher(observer, capacity=settings.observer_queue_capacity,
                    byte_capacity=settings.observer_queue_bytes,
                    diagnostic_capacity=settings.observer_diagnostic_capacity, error_catalog=errors)
                rollback.callback(dispatcher.close)
            coordinator._observer_dispatcher = dispatcher
            coordinator.diagnostics = DiagnosticRegistry()
            coordinator.facts = FactPublisher(append=journal.append, observer=dispatcher)
            self._coordinator, self._activation, self._store = coordinator, activation, store
            self._advance_projection = advance_projection
            coordinator.start()

    def submit(self, plan, *, timeout=None, expected_catalog=None, catalog_snapshot=None,
               _sdk_preparation: tuple[int, int] | None = None):
        submitted_ns = self._coordinator.clock_ns()
        service_admission_ns = 0
        if catalog_snapshot is not None:
            declared=tuple(sorted(({'codec_id':spec.codec_id,'schema':spec.schema,'identity':spec.identity}
                for domain in catalog_snapshot.domains.domains.values() for spec in domain.payload_codecs),
                key=lambda item:item['codec_id']))
            if declared!=self._store.payload_codecs.descriptors:
                from stratbox.shared.errors import StratboxValueError
                raise StratboxValueError('evidence.payload_codec_conflict')
            service_admission_ns = self._coordinator.clock_ns() - submitted_ns
        return self._coordinator.submit(plan, timeout=timeout, expected_catalog=expected_catalog,
            catalog_snapshot=catalog_snapshot, submitted_ns=submitted_ns, sdk_preparation=_sdk_preparation,
            service_admission_ns=service_admission_ns)

    def run(self, plan, *, timeout=None, expected_catalog=None, catalog_snapshot=None):
        return self.submit(plan, timeout=timeout, expected_catalog=expected_catalog, catalog_snapshot=catalog_snapshot).result()

    def status(self, run_id): return self._coordinator.status(run_id)

    def workload_snapshot(self, run_id: str) -> WorkloadSnapshot:
        """Read the workload of a live or retained run by ID."""
        return self._coordinator.workload_snapshot(run_id)

    def progress(
        self, run_id: str, *, group_by: ProgressGroup | None = 'stage', key: str | None = None,
        offset: int = 0, limit: int = 100,
    ) -> ProgressSnapshot:
        """Read progress of a live or retained run by ID."""
        return self._coordinator.progress(run_id, group_by=group_by, key=key, offset=offset, limit=limit)

    def estimate(self, run_id: str) -> RunEstimate | None:
        """Read the completion estimate, if the live run supports one."""
        return self._coordinator.estimate(run_id)

    def scope_progress(self, run_id: str, parent_id: str | None = None, *,
                       offset: int = 0, limit: int = 50) -> ScopeProgressSnapshot:
        """Read one branch of the live or retained run's hierarchy."""
        return self._coordinator.scope_progress(run_id, parent_id, offset=offset, limit=limit)

    def obligation_progress(self, run_id: str, scope_id: str | None = None, *,
                            offset: int = 0, limit: int = 50) -> ObligationProgressSnapshot:
        """Read bounded operational obligations and their publication states."""
        return self._coordinator.obligation_progress(run_id, scope_id, offset=offset, limit=limit)

    def work_accounting(
        self, run_id: str, *, group_by: ProgressGroup | None = 'stage', key: str | None = None,
        offset: int = 0, limit: int = 100,
    ) -> WorkAccountingSnapshot:
        """Read work counts and timing for a live or retained run by ID."""
        return self._coordinator.work_accounting(run_id, group_by=group_by, key=key,
                                                 offset=offset, limit=limit)

    def physical_work_accounting(self) -> SessionWorkAccountingSnapshot:
        """Read unique physical work dispatched through this execution service."""
        return self._coordinator.physical_work_accounting()

    def activity(self, run_id: str, *, offset: int = 0, limit: int = 50) -> ActivitySnapshot:
        """Read a bounded page of active physical stages for a retained run."""
        return self._coordinator.activity(run_id, offset=offset, limit=limit)

    def cancel(self, run_id, scope_id=None): return self._coordinator.cancel(run_id, scope_id)
    def result(self, run_id, timeout=None): return self._coordinator.result(run_id, timeout)
    def wait_closed(self, timeout=None): return self._coordinator.wait_closed(timeout)
    def close(self, *, wait=True, cancel=False): self._coordinator.close(wait=wait, cancel=cancel)
    def admission_pause(self, *, timeout=None): return self._coordinator.admission_pause(timeout=timeout)
    def protected_accepted_uses(self, refs): return self._coordinator.protected_accepted_uses(refs)
    def invalidate_accepted_uses(self, refs): return self._coordinator.invalidate_accepted_uses(refs)

    def describe_role(self, role):
        return self._activation.describe_role(role)

    def provider_read_operations(self, role):
        """Return the immutable operation names of an already selected adapter."""
        return self._activation.provider_read_operations(role)

    def resolve_provider(self, role):
        with self._coordinator.resource_access():
            return self._activation.resolve(role).adapter

    def advance_source_state(self, *, max_pages=10, page_limit=1000, consumer_id='source-state'):
        with self._coordinator.resource_access():
            return self._advance_projection(self._activation.resolve('source_state').adapter,
                max_pages=max_pages, page_limit=page_limit, consumer_id=consumer_id)

    def lookup_effect(self, effect_id):
        with self._coordinator.resource_access(require_running=False) as running:
            effects = self._coordinator.effects
            return effects.lookup(effect_id) if running else effects.cached(effect_id)

    def reconcile_effect(self, effect_id, lookup):
        with self._coordinator.resource_access():
            return self._coordinator.effects.reconcile(effect_id, lookup)

    @property
    def state(self): return self._coordinator.state
    @property
    def failure(self): return self._coordinator.failure
    @property
    def providers(self): return self._activation.providers
    @property
    def runtime_basis(self): return self._activation.basis
    @property
    def cleanup_failures(self): return self._coordinator.cleanup_failures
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
