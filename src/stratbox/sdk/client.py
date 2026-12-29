"""One discovery, preparation and execution path for every callable kind."""
from __future__ import annotations
from stratbox.shared.errors import StratboxKeyError, StratboxRuntimeError, StratboxTypeError, StratboxValueError
from stratbox.shared.errors.context import reference_context

from collections.abc import Mapping
from dataclasses import dataclass, field
from threading import RLock
from time import monotonic_ns
from weakref import WeakValueDictionary, ref


@dataclass(frozen=True)
class CatalogPage:
    entries: tuple[object, ...]
    offset: int
    total: int
    next_offset: int | None
    truncated: bool = field(init=False)

    def __post_init__(self):
        object.__setattr__(self, 'truncated', self.next_offset is not None)


class SourceAPI:
    """Bounded discovery and caller-owned selection of declared publications."""
    def __init__(self, box):
        self._box = box

    def _domains(self, snapshot):
        return self._box.domains if snapshot is None else self._box._select_snapshot(snapshot).domains

    def source(self, series_id, *, snapshot=None):
        from stratbox.actions.catalog.selection import source_records
        try:
            return source_records(self._domains(snapshot))[series_id][1]
        except KeyError:
            raise StratboxKeyError('source.unknown_or_ambiguous', context=reference_context(subject=series_id)) from None

    def list(self, *, domain_id=None, query=None, offset=0, limit=200, include_feeds=False, snapshot=None):
        return self.page(domain_id=domain_id, query=query, offset=offset, limit=limit,
                         include_feeds=include_feeds, snapshot=snapshot).entries

    def page(self, *, domain_id=None, query=None, offset=0, limit=100, include_feeds=False, snapshot=None):
        from stratbox.actions.catalog.selection import source_records
        from stratbox.shared.data.selection import SourceQuery
        if type(offset) is not int or offset < 0 or type(limit) is not int or not 1 <= limit <= 200:
            raise StratboxValueError('sdk.page_invalid')
        records = source_records(self._domains(snapshot), domain_id=domain_id, include_feeds=include_feeds)
        if isinstance(query, (SourceQuery, Mapping)):
            selected = self.select(query, snapshot=snapshot).source_ids
            values = [records[key][1] for key in selected if key in records]
        elif query is None or isinstance(query, str):
            values = [record for key, (_, record) in sorted(records.items())
                      if query is None or query.casefold() in key.casefold()]
        else:
            raise StratboxTypeError('sdk.query_invalid')
        stop = min(offset + limit, len(values))
        return CatalogPage(tuple(values[offset:stop]), offset, len(values), stop if stop < len(values) else None)

    def select(self, query, *, snapshot=None):
        from stratbox.actions.catalog.selection import resolve_sources
        return resolve_sources(self._domains(snapshot), query)

    def descriptor(self, source_id, *, snapshot=None):
        from stratbox.actions.catalog.selection import source_records, publication_descriptor
        kind, record = source_records(self._domains(snapshot))[source_id]
        return publication_descriptor(record, kind=kind)

    def describe(self, series_id, *, snapshot=None, max_bytes=65536):
        from stratbox.sdk.machine import project
        record = self.source(series_id, snapshot=snapshot)
        semantics = getattr(record, 'semantics', None)
        names = ('grain', 'period_model', 'measure_kind', 'units', 'readiness',
                 'quantity_kind', 'time_axes', 'perimeter', 'limitations')
        public_semantics = {name: semantics[name] for name in names if name in semantics} if isinstance(semantics, Mapping) else {
            name: getattr(semantics, name) for name in names if hasattr(semantics, name)}
        lifecycle = getattr(record, 'lifecycle', None)
        return project({'id': record.id, 'descriptor': self.descriptor(series_id, snapshot=snapshot),
            'semantics': public_semantics, 'supported_actions': sorted(getattr(record, 'commands', {})),
            'lifecycle': None if lifecycle is None else {
                'status': lifecycle.status, 'measurement': lifecycle.measurement,
                'expected_scope': lifecycle.expected_scope, 'scientific_scope': lifecycle.scientific_scope,
                'applicability_mode': lifecycle.applicability_mode,
                'limitations': lifecycle.limitations,
                'calendar': lifecycle.calendar, 'revision': lifecycle.revision,
                'expected_members': lifecycle.expected_members,
                'quantity_kinds': lifecycle.quantity_kinds,
                'reference_dependencies': lifecycle.reference_dependencies,
                'retained_entrances': lifecycle.retained_entrances,
                'qualification_rules': tuple({'rule_id': rule.rule_id, 'identity': rule.identity}
                    for rule in lifecycle.qualification_rules)}},
            max_items=1000, max_bytes=max_bytes)

    def readiness(self, target_id, *, snapshot=None, limit=100, after=None,
                  source_digest=None, evidence=(), facts=None, resolve_methods=False, max_bytes=65536):
        """Page exact binding scopes without turning declarations into acceptance.

        Runtime provider availability belongs to ``box.preflight``. Engineering
        verification rows here remain scoped to their catalog, implementation
        digest, method binding and explicitly supplied finite material scope.
        """
        from stratbox.domains.readiness import readiness_page
        from stratbox.sdk.machine import project
        selected = self._box._select_snapshot(snapshot)
        selected.domains.get(target_id)
        page = readiness_page(selected, target_id=target_id, limit=limit, after=after,
            source_digest=source_digest, evidence=evidence, facts=facts, resolve_methods=resolve_methods)
        public = {**page, 'rows': tuple({name: value for name, value in row.items()
            if name != 'method'} for row in page['rows'])}
        return project(public, max_items=20000, max_bytes=max_bytes)

    def calendar(self, series_id, *, snapshot=None):
        """Return the immutable declared calendar, including explicit unknowns."""
        record = self.source(series_id, snapshot=snapshot)
        lifecycle = getattr(record, 'lifecycle', None)
        if lifecycle is None or lifecycle.calendar is None:
            raise StratboxValueError('domain.lifecycle_rules_required')
        return lifecycle.calendar

    def expectations(self, series_id, *, date_from, date_to, evaluated_at,
                     max_items=10000, snapshot=None):
        from stratbox.shared.time.calendars import enumerate_expectations
        return enumerate_expectations(self.calendar(series_id, snapshot=snapshot),
            date_from=date_from, date_to=date_to, evaluated_at=evaluated_at, max_items=max_items)

    def lifecycle(self, target_id, *, snapshot=None):
        """Expose the authored scientific scope without accessing any provider."""
        selected = self._box._select_snapshot(snapshot)
        record = selected.domains.get(target_id)
        return getattr(record, 'lifecycle', None)


class StrategyBox:
    """Own one bounded multicall service with lazy providers and backend imports."""
    def __init__(self, *, settings=None, providers=None, catalog=None, domains=None,
                 observer=None, store=None, build_identity=None, admission_guard=None, errors=None, snapshot=None,
                 snapshot_limit=64, snapshot_owner_limit=4096, provider_discovery=None,
                 provider_policy=None, _profile=None):
        from stratbox.sdk.bootstrap import default_catalog
        if snapshot is not None:
            from stratbox.actions.catalog.assembly import CatalogSnapshot
            if not isinstance(snapshot, CatalogSnapshot):
                raise StratboxTypeError('sdk.snapshot_invalid')
            if any(value is not None for value in (catalog, domains, errors)):
                raise StratboxValueError('sdk.snapshot_arguments')
            self.catalog, domains, errors = snapshot.actions, snapshot.domains, snapshot.errors
        else:
            self.catalog = catalog if catalog is not None else default_catalog()
        self._domains = domains
        self._errors = errors
        if (type(snapshot_limit) is not int or snapshot_limit < 1
                or type(snapshot_owner_limit) is not int or snapshot_owner_limit < 1):
            raise StratboxValueError('sdk.snapshot_invalid')
        self._snapshot_limit = snapshot_limit
        self._snapshot_owner_limit = snapshot_owner_limit
        self._snapshots = WeakValueDictionary()
        self._snapshot_owners = {}
        self._base_snapshot = snapshot
        if snapshot is not None:
            self._snapshots[snapshot.identity] = snapshot
        self._profile = _profile
        if _profile is None:
            from stratbox.core.runtime.configuration import RuntimeConfiguration
            from stratbox.core.runtime.session import SessionAttachment
            self._configuration = RuntimeConfiguration(settings, providers, provider_discovery,
                                                       provider_policy=provider_policy)
            self._attachment = SessionAttachment(lambda: StratboxRuntimeError('sdk.closed'))
        else:
            self._configuration = _profile.configuration
            self._attachment = _profile
        self.observer = observer
        self._store = store
        self.admission_guard = admission_guard
        self._build_identity = build_identity
        self._build_lock = RLock()
        self._closed = False
        self._lock = RLock()
        self.sources = SourceAPI(self)
        from stratbox.sdk.publications import PublicationAPI
        self.publications = PublicationAPI(self)
        from stratbox.sdk.products import ProductAPI
        self.products = ProductAPI(self)
        from stratbox.sdk.state import EvidenceAPI, StateAPI
        self.evidence, self.state = EvidenceAPI(self), StateAPI(self)

    @classmethod
    def _from_profile(cls, profile, snapshot):
        return cls(snapshot=snapshot, _profile=profile)

    @property
    def settings(self):
        return self._configuration.settings

    @property
    def provider_policy(self):
        return self._configuration.provider_policy

    @property
    def providers(self):
        return self._profile.configured_providers if self._profile is not None else self._configuration.providers

    def _describe_role(self, role):
        if self._profile is not None:
            return self._profile.describe_role(role)
        session = self._attachment.session_if_started()
        if session is not None:
            return session.describe_role(role)
        return self._configuration.describe_role(role)

    def _provider_read_operations(self, role):
        if self._profile is not None:
            return self._profile.provider_read_operations(role)
        session = self._attachment.session_if_started()
        if session is not None:
            return session.provider_read_operations(role)
        return None

    @property
    def _session(self):
        return self._attachment.session_if_started()

    def _check_open(self):
        if self._closed:
            raise StratboxRuntimeError('sdk.closed')

    @property
    def domains(self):
        with self._lock:
            self._check_open()
            if self._domains is None:
                from stratbox.sdk.bootstrap import default_domains
                self._domains = default_domains()
            return self._domains

    @property
    def session(self):
        with self._lock:
            self._check_open()
        if self._profile is not None:
            session = self._profile.session()
        else:
            session = self._attachment.attach(self._create_service)
        with self._lock:
            self._check_open()
        return session

    def _create_service(self):
        from stratbox.core.execution.service import ExecutionService
        from stratbox.sdk.bootstrap import payload_codecs
        snapshot, build_identity = self.snapshot, self.build_identity
        return ExecutionService._open(self._configuration, store=self._store,
            observer=self.observer, admission_guard=self.admission_guard,
            build_identity=build_identity, error_catalog=snapshot.errors,
            catalog_identity=snapshot.identity, payload_codecs=payload_codecs(snapshot))

    @property
    def build_identity(self):
        with self._lock:
            self._check_open()
        if self._profile is not None:
            return self._profile.build_identity
        with self._build_lock:
            if self._build_identity is None:
                from stratbox.sdk.bootstrap import implementation_identity
                self._build_identity = implementation_identity()
            return self._build_identity

    @property
    def snapshot(self):
        with self._lock:
            self._check_open()
            if self._base_snapshot is None:
                from stratbox.actions.catalog.assembly import catalog_snapshot
                self._base_snapshot = catalog_snapshot(actions=self.catalog, domains=self.domains, errors=self._errors)
                self._snapshots[self._base_snapshot.identity] = self._base_snapshot
            return self._base_snapshot

    @property
    def metrics(self):
        from stratbox.sdk.metrics import Metrics
        return Metrics(self.snapshot)

    def _select_snapshot(self, snapshot=None):
        """Select an immutable catalog scope without retaining abandoned overlays."""
        from stratbox.actions.catalog.assembly import CatalogSnapshot
        with self._lock:
            self._check_open()
            base = self.snapshot
            if snapshot is None:
                return base
            if not isinstance(snapshot, CatalogSnapshot):
                raise StratboxTypeError('sdk.snapshot_invalid')
            existing = self._snapshots.get(snapshot.identity)
            if existing is not None:
                return existing
            if len(self._snapshots) >= self._snapshot_limit:
                raise StratboxValueError('sdk.snapshot_capacity_exhausted', context={
                    'dimension': 'snapshots', 'current': len(self._snapshots), 'limit': self._snapshot_limit})
            self._snapshots[snapshot.identity] = snapshot
            return snapshot

    def _retain_snapshot(self, owner, snapshot):
        """A weak owner lease keeps a live intent or plan's catalog resolvable.

        Owners are indexed by object identity: hashing a plan would traverse its
        scientific operands. The callback releases the snapshot when its last
        externally held artifact disappears. Live owners are never evicted.
        """
        with self._lock:
            if snapshot is self.snapshot:
                return owner
            key = id(owner)
            current = self._snapshot_owners.get(key)
            if current is not None and current[0]() is owner:
                return owner
            if len(self._snapshot_owners) >= self._snapshot_owner_limit:
                raise StratboxValueError('sdk.snapshot_capacity_exhausted', context={
                    'dimension': 'owners', 'current': len(self._snapshot_owners),
                    'limit': self._snapshot_owner_limit})
            box_ref = ref(self)
            def release(owner_ref):
                box = box_ref()
                if box is not None:
                    with box._lock:
                        record = box._snapshot_owners.get(key)
                        if record is not None and record[0] is owner_ref:
                            del box._snapshot_owners[key]
            self._snapshot_owners[key] = (ref(owner, release), snapshot)
            return owner

    def overlay(self, *actions, errors=(), domains=(), snapshot=None):
        """Build a jointly validated action/domain/error extension.

        The returned immutable handle owns its lifetime. Holding an intent,
        plan or running execution created from it also retains that selection;
        an abandoned temporary overlay releases itself automatically.
        """
        from stratbox.actions.catalog.assembly import catalog_snapshot
        from stratbox.actions.catalog.domains import DomainCatalog
        from stratbox.actions.model import DomainSpec
        with self._lock:
            base = self._select_snapshot(snapshot)
            values = dict(base.domains.domains)
            additions = domains.domains.values() if isinstance(domains, DomainCatalog) else domains
            for domain in additions:
                if not isinstance(domain, DomainSpec):
                    raise StratboxTypeError('sdk.snapshot_invalid')
                if domain.id in values and values[domain.id] != domain:
                    raise StratboxValueError('catalog.domain_identity')
                values[domain.id] = domain
            selected = catalog_snapshot(actions=base.actions.with_definitions(*actions),
                domains=DomainCatalog(values, base.domains.neutral_products, base.domains.neutral_calculations), errors=base.errors.with_definitions(errors))
            return self._select_snapshot(selected)

    def _intent_snapshot(self, intent):
        with self._lock:
            self.snapshot
            try:
                return self._snapshots[intent.catalog_identity]
            except KeyError:
                raise StratboxValueError('intent.catalog_mismatch') from None

    def _plan_snapshot(self, plan):
        from stratbox.actions.plan.models import PreparedPlan
        if not isinstance(plan, PreparedPlan):
            raise StratboxTypeError('plan.prepared_plan_required')
        with self._lock:
            self.snapshot
            try:
                return self._snapshots[plan.catalog_identity]
            except KeyError:
                raise StratboxValueError('plan.catalog_mismatch') from None

    def intent(self, action, *, inputs=None, parameters=None, target=None, outputs=None,
               constraints=None, anchor=None, snapshot=None):
        from stratbox.actions.preparation.requests import InvocationRequest
        from stratbox.actions.preparation.intent import ActionIntent, normalize_intent, request_from_intent
        from stratbox.actions.model.definitions import ActionDefinition
        from stratbox.actions.model.invocation import ExecutionConstraints
        with self._lock:
            self._check_open()
            arguments = (inputs, parameters, target, outputs, constraints, anchor)
            if isinstance(action, ActionIntent):
                if any(value is not None for value in arguments):
                    raise StratboxValueError('sdk.intent_arguments')
                selected = self._select_snapshot(snapshot) if snapshot is not None else self._intent_snapshot(action)
                request_from_intent(action, snapshot=selected)
                return self._retain_snapshot(action, selected)
            selected = self._select_snapshot(snapshot)
            if isinstance(action, ActionDefinition):
                if selected.actions.definitions.get(action.id) != action:
                    selected = self.overlay(action, snapshot=selected)
                identifier = action.id
            elif isinstance(action, InvocationRequest):
                if any(value is not None for value in arguments):
                    raise StratboxValueError('sdk.request_arguments')
                return self._retain_snapshot(normalize_intent(action, snapshot=selected), selected)
            elif isinstance(action, str):
                identifier = action
            else:
                raise StratboxTypeError('sdk.action_required')
            request = InvocationRequest(identifier,
                inputs if inputs is not None else {}, parameters if parameters is not None else {}, target, outputs,
                constraints if constraints is not None else ExecutionConstraints(), anchor)
            return self._retain_snapshot(normalize_intent(request, snapshot=selected), selected)

    def prepare(self, action, *, inputs=None, parameters=None, target=None, outputs=None,
                constraints=None, anchor=None, snapshot=None):
        from stratbox.actions.preparation import prepare
        intent = self.intent(action, inputs=inputs, parameters=parameters, target=target,
                             outputs=outputs, constraints=constraints, anchor=anchor, snapshot=snapshot)
        selected = self._intent_snapshot(intent)
        plan = prepare(intent, snapshot=selected, build_identity=self.build_identity)
        from stratbox.actions.preparation.intent import ActionIntent
        with self._lock:
            if not isinstance(action, ActionIntent):
                self._snapshot_owners.pop(id(intent), None)
            return self._retain_snapshot(plan, selected)

    def invoke(self, action, *, inputs=None, parameters=None, target=None, outputs=None,
               constraints=None, anchor=None, timeout=None, snapshot=None):
        return self._submit_action(action, inputs=inputs, parameters=parameters, target=target,
            outputs=outputs, constraints=constraints, anchor=anchor, timeout=timeout,
            snapshot=snapshot).result()

    def preflight(self, action, *, inputs=None, parameters=None, target=None, outputs=None,
                  constraints=None, anchor=None, resolve_methods=True, snapshot=None,
                  max_checks=2000, max_diagnostics=256, max_commands=1000, max_bytes=262144, max_text=2048):
        """Inspect a selected request without network access or external mutation."""
        self._check_open()
        from stratbox.sdk.readiness import preflight
        return preflight(self, action, inputs=inputs, parameters=parameters, target=target,
            outputs=outputs, constraints=constraints, anchor=anchor, resolve_methods=resolve_methods,
            snapshot=snapshot, max_checks=max_checks, max_diagnostics=max_diagnostics,
            max_commands=max_commands, max_bytes=max_bytes, max_text=max_text)

    def export_recovery(self, destination, *, timeout=60, limits=None, retained_references=()):
        self._check_open()
        if self._profile is not None:
            return self._profile.export_recovery(destination, timeout=timeout, limits=limits,
                                                  retained_references=retained_references)
        from stratbox.core.recovery import export_recovery_package
        return export_recovery_package(self.session, destination, timeout=timeout, limits=limits,
                                       retained_references=retained_references)

    def processing_basis(self, action, *, inputs=None, parameters=None, target=None):
        """Compare a direct command's desired work without executing it.

        Pass ``fingerprint(result)`` as a ProcessingRequirement basis identity.
        Operation inputs contain unresolved intermediate values, so they need
        the basis of their actual finite command stage instead.
        """
        from stratbox.actions.plan.models import CommandTask
        from stratbox.shared.data.processing import processing_basis
        plan = self.prepare(action, inputs=inputs, parameters=parameters, target=target)
        if (not plan.scopes or plan.scopes[0].kind != 'command' or len(plan.tasks) != 1
                or not isinstance(plan.tasks[0], CommandTask)):
            raise StratboxValueError('processing.direct_command_required')
        task = plan.tasks[0]
        command = task.command
        return processing_basis(task.inputs, action_id=command.id, method=command.method,
            settings=command.settings, parameters=command.parameters, build_identity=plan.build_identity)

    def assess_processing(self, goal, *, state, basis=None, policy=None, candidate=None,
                          evaluation_time, observation_cutoff=None, snapshot=None, max_bytes=4*1024**2):
        """Evaluate a finite state view, resolving exact canonical qualifications."""
        from stratbox.shared.data.processing import ProcessingBasis, ProcessingPolicy
        from stratbox.actions.route.processing import processing_routes
        selected = self._select_snapshot(snapshot)
        policy = policy if policy is not None else ProcessingPolicy()
        return self.invoke('command.processing.assess', inputs={
            'goal': goal, 'state': state, 'basis': basis if basis is not None else ProcessingBasis(),
            'policy': policy if policy is not None else ProcessingPolicy(),
            'evaluation_time': evaluation_time, 'routes': processing_routes(selected), 'max_bytes': max_bytes,
            **({'candidate': candidate} if candidate is not None else {}),
            **({'observation_cutoff': observation_cutoff} if observation_cutoff is not None else {}),
        }, snapshot=selected)

    def prepare_processing(self, assessment, requests, *, snapshot=None, constraints=None):
        """Compile selected decisions through the ordinary compiler, without effects."""
        from stratbox.sdk.processing import prepare_processing
        return prepare_processing(self, assessment, requests, snapshot=snapshot, constraints=constraints)

    def run(self, plan, *, timeout=None):
        return self._submit_prepared(plan, timeout=timeout).result()

    def _submit_prepared(self, plan, *, timeout, sdk_preparation=None):
        self._check_open()
        snapshot = self._plan_snapshot(plan)
        return self.session.submit(plan, timeout=timeout, catalog_snapshot=snapshot,
                                   _sdk_preparation=sdk_preparation)

    def _submit_action(self, action, *, timeout, **arguments):
        started_ns = monotonic_ns()
        plan = self.prepare(action, **arguments)
        return self._submit_prepared(plan, timeout=timeout,
                                     sdk_preparation=(started_ns, monotonic_ns()))

    def submit(self, action_or_plan, *, inputs=None, parameters=None, target=None, outputs=None,
               constraints=None, anchor=None, timeout=None, snapshot=None):
        from stratbox.actions.plan import PreparedPlan
        if isinstance(action_or_plan, PreparedPlan):
            if any(value is not None for value in (inputs, parameters, target, outputs, constraints, anchor)):
                raise StratboxValueError('sdk.prepared_plan_arguments')
            if snapshot is not None and self._select_snapshot(snapshot).identity != action_or_plan.catalog_identity:
                raise StratboxValueError('plan.catalog_mismatch')
            return self._submit_prepared(action_or_plan, timeout=timeout)
        return self._submit_action(action_or_plan, inputs=inputs, parameters=parameters,
            target=target, outputs=outputs, constraints=constraints, anchor=anchor,
            timeout=timeout, snapshot=snapshot)

    def advance_source_state(self, *, max_pages=10, page_limit=1000, consumer_id='source-state'):
        """Replay a bounded journal slice before requesting a fresh state view."""
        return self.session.advance_source_state(max_pages=max_pages, page_limit=page_limit, consumer_id=consumer_id)

    def describe(self, action_id, *, target=None, offset=0, limit=100, snapshot=None,
                 max_bytes=262144):
        from stratbox.sdk.machine import action_view
        selected = self._select_snapshot(snapshot)
        definition = selected.actions.get(action_id)
        return action_view(definition, snapshot=selected, target=target, offset=offset,
                           limit=limit, max_bytes=max_bytes)

    def describe_lifecycle(self, value, *, offset=0, limit=100, max_bytes=65536):
        from stratbox.sdk.machine_lifecycle import lifecycle_view
        return lifecycle_view(value, offset=offset, limit=limit, max_bytes=max_bytes)

    def describe_product(self, value, *, offset=0, limit=100, max_bytes=65536):
        self._check_open()
        from stratbox.sdk.machine_products import product_view
        return product_view(value, offset=offset, limit=limit, max_bytes=max_bytes)

    def describe_error(self, code, *, snapshot=None):
        return self._select_snapshot(snapshot).errors.describe(code)

    def discover_errors(self, *, query=None, category=None, offset=0, limit=100, snapshot=None):
        selected = self._select_snapshot(snapshot)
        if type(offset) is not int or offset < 0 or type(limit) is not int or not 1 <= limit <= 200:
            raise StratboxValueError('sdk.page_invalid')
        if query is not None and not isinstance(query, str):
            raise StratboxTypeError('sdk.query_invalid')
        definitions = [definition for definition in selected.errors.values()
            if (category is None or definition.category == category)
            and (query is None or query.casefold() in
                 (definition.code + ' ' + definition.title + ' ' + definition.description).casefold())]
        stop = min(offset + limit, len(definitions))
        return CatalogPage(tuple(selected.errors.describe(value.code) for value in definitions[offset:stop]),
                           offset, len(definitions), stop if stop < len(definitions) else None)

    def describe_plan(self, plan, *, offset=0, limit=100, detail_offset=0, detail_limit=25,
                      template_identity=None, max_bytes=262144):
        self._check_open()
        from stratbox.actions.plan.seal import verify_plan
        from stratbox.sdk.machine import plan_view, select_template
        snapshot = self._plan_snapshot(plan)
        verify_plan(plan, expected_build=self.build_identity, expected_catalog=snapshot.identity)
        selected = select_template(plan, template_identity) if template_identity is not None else plan
        return plan_view(selected, offset=offset, limit=limit, detail_offset=detail_offset,
            detail_limit=detail_limit, max_bytes=max_bytes,
            trust={'integrity': 'verified', 'catalog': 'selected', 'admission': 'pending',
                   'execution': 'not_observed'}, root_plan_identity=plan.fingerprint)

    def describe_diagnostic(self, result, diagnostic_id, *, max_bytes=32768):
        """Describe one retained result or preflight occurrence in its own catalog."""
        self._check_open()
        from stratbox.sdk.machine import diagnostic_view
        return diagnostic_view(result.diagnostic(diagnostic_id), catalog=result.error_catalog,
            outcome=getattr(result, 'outcome', getattr(result, 'status', None)),
            omitted_count=getattr(result, 'diagnostics_omitted_count', 0), max_bytes=max_bytes)

    def discover(self, *, kind=None, query=None, offset=0, limit=100, snapshot=None,
                 function=None, input_role=None, output_role=None, target=None, use=None,
                 availability='defined', method=None, max_bytes=None):
        """Filter whole alternatives; policy and inventory are outside the static catalog."""
        from stratbox.sdk.machine import action_view
        from collections import defaultdict
        import json
        selected_snapshot = self._select_snapshot(snapshot)
        if kind not in {None, 'command', 'operation', 'scenario', 'cascade'}:
            raise StratboxValueError('sdk.kind_invalid')
        if type(offset) is not int or offset < 0 or type(limit) is not int or not 1 <= limit <= 200:
            raise StratboxValueError('sdk.page_invalid')
        if query is not None and not isinstance(query, str):
            raise StratboxTypeError('sdk.query_invalid')
        if max_bytes is not None and (type(max_bytes) is not int or max_bytes < 512):
            raise StratboxValueError('machine.invalid_projection_limit')
        grouped = None
        if availability != 'defined' or any(value is not None for value in
                (function, input_role, output_role, target, use, method)):
            grouped = defaultdict(list)
            for variant in selected_snapshot.transitions.find(function=function, input_role=input_role,
                    output_role=output_role, target=target, use=use, availability=availability, method=method):
                grouped[variant.operation].append(variant)
        selected = [definition for _, definition in sorted(selected_snapshot.actions.definitions.items())
                    if (kind is None or definition.kind == kind)
                    and (grouped is None or definition.id in grouped)
                    and (query is None or query.casefold() in (definition.id + ' ' + definition.summary).casefold())]
        entries, remaining = [], max_bytes - 160 if max_bytes else None
        for item in selected[offset:offset + limit]:
            if remaining is not None and remaining < 352:
                break
            entry = action_view(item, snapshot=selected_snapshot, target=target,
                variants=grouped[item.id] if grouped is not None else None,
                max_bytes=remaining if remaining is not None else 262144)
            if remaining is not None:
                remaining -= len(json.dumps(entry, separators=(',', ':'), ensure_ascii=True).encode()) + 1
            entries.append(entry)
        stop = offset + len(entries)
        return CatalogPage(tuple(entries), offset, len(selected), stop if stop < len(selected) else None)

    def close(self, *, wait=True, cancel=False):
        with self._lock:
            self._closed = True
            self._snapshot_owners.clear()
            self._snapshots.clear()
        self._attachment.close(wait=wait, cancel=cancel)

    def __enter__(self):
        self._check_open()
        return self

    def __exit__(self, *exc):
        self.close()
