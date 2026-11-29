"""One discovery, preparation and execution path for every callable kind."""
from __future__ import annotations
from stratbox.shared.errors import StratboxKeyError, StratboxRuntimeError, StratboxTypeError, StratboxValueError

from collections.abc import Mapping
from dataclasses import dataclass, field
from threading import RLock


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

    def source(self, series_id):
        from stratbox.actions.catalog.selection import source_records
        try:
            return source_records(self._box.domains)[series_id][1]
        except KeyError:
            raise StratboxKeyError('source.unknown_or_ambiguous', context={"subject": str(series_id)}) from None

    def list(self, *, domain_id=None, query=None, offset=0, limit=200, include_feeds=False):
        return self.page(domain_id=domain_id, query=query, offset=offset, limit=limit,
                         include_feeds=include_feeds).entries

    def page(self, *, domain_id=None, query=None, offset=0, limit=100, include_feeds=False):
        from stratbox.actions.catalog.selection import source_records
        from stratbox.shared.data.selection import SourceQuery
        if type(offset) is not int or offset < 0 or type(limit) is not int or not 1 <= limit <= 200:
            raise StratboxValueError('sdk.page_invalid')
        records = source_records(self._box.domains, domain_id=domain_id, include_feeds=include_feeds)
        if isinstance(query, (SourceQuery, Mapping)):
            selected = self.select(query).source_ids
            values = [records[key][1] for key in selected if key in records]
        elif query is None or isinstance(query, str):
            values = [record for key, (_, record) in sorted(records.items())
                      if query is None or query.casefold() in key.casefold()]
        else:
            raise StratboxTypeError('sdk.query_invalid')
        stop = min(offset + limit, len(values))
        return CatalogPage(tuple(values[offset:stop]), offset, len(values), stop if stop < len(values) else None)

    def select(self, query):
        from stratbox.actions.catalog.selection import resolve_sources
        return resolve_sources(self._box.domains, query)

    def descriptor(self, source_id):
        from stratbox.actions.catalog.selection import source_records, publication_descriptor
        kind, record = source_records(self._box.domains)[source_id]
        return publication_descriptor(record, kind=kind)

    def describe(self, series_id):
        from .machine import project
        record = self.source(series_id)
        return {'id': record.id, 'descriptor': project(self.descriptor(series_id), max_items=1000),
                'semantics': project(getattr(record, 'semantics', None), max_items=1000),
                'supported_actions': sorted(getattr(record, 'commands', {}))}


class StrategyBox:
    """Own one bounded multicall service with lazy providers and backend imports."""
    def __init__(self, *, settings=None, providers=None, catalog=None, domains=None,
                 observer=None, journal=None, build_identity=None, admission_guard=None, errors=None, snapshot=None):
        from .bootstrap import default_catalog
        self.catalog = catalog if catalog is not None else default_catalog()
        if snapshot is not None:
            if any(value is not None for value in (catalog, domains, errors)):
                raise StratboxValueError('sdk.snapshot_arguments')
            self.catalog, domains, errors = snapshot.actions, snapshot.domains, snapshot.errors
        self._domains = domains
        self._errors = errors
        self._snapshots = {}
        self._base_snapshot = snapshot
        if snapshot is not None:
            self._snapshots[snapshot.identity] = snapshot
        self.settings = settings
        self.providers = dict(providers or {})
        self.observer = observer
        self.journal = journal
        self.admission_guard = admission_guard
        self._build_identity = build_identity
        self._session = None
        self._closed = False
        self._lock = RLock()
        self.sources = SourceAPI(self)

    def _check_open(self):
        if self._closed:
            raise StratboxRuntimeError('sdk.closed')

    @property
    def domains(self):
        with self._lock:
            self._check_open()
            if self._domains is None:
                from .bootstrap import default_domains
                self._domains = default_domains()
            return self._domains

    @property
    def session(self):
        with self._lock:
            self._check_open()
            if self._session is None:
                from stratbox.core.execution.service import ExecutionService
                self._session = ExecutionService(providers=self.providers, settings=self.settings,
                                                 observer=self.observer, journal=self.journal,
                                                 admission_guard=self.admission_guard,
                                                 build_identity=self.build_identity, error_catalog=self.snapshot.errors,
                                                 catalog_identity=self.snapshot.identity)
            return self._session

    @property
    def build_identity(self):
        with self._lock:
            self._check_open()
            if self._build_identity is None:
                from .bootstrap import implementation_identity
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

    def _intent_snapshot(self, intent):
        self.snapshot
        try:
            return self._snapshots[intent.catalog_identity]
        except KeyError:
            raise StratboxValueError('intent.catalog_mismatch') from None

    def _plan_snapshot(self, plan):
        from stratbox.actions.plan.models import PreparedPlan
        if not isinstance(plan, PreparedPlan):
            raise StratboxTypeError('plan.prepared_plan_required')
        self.snapshot
        try:
            return self._snapshots[plan.catalog_identity]
        except KeyError:
            raise StratboxValueError('plan.catalog_mismatch') from None

    def intent(self, action, *, inputs=None, parameters=None, target=None, outputs=None,
               constraints=None, anchor=None):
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
                request_from_intent(action, snapshot=self._intent_snapshot(action))
                return action
            snapshot = self.snapshot
            if isinstance(action, ActionDefinition):
                from stratbox.actions.catalog.assembly import catalog_snapshot
                snapshot = catalog_snapshot(actions=self.catalog.with_definitions(action),
                    domains=self.domains, errors=self.snapshot.errors)
                self._snapshots[snapshot.identity] = snapshot
                identifier = action.id
            elif isinstance(action, InvocationRequest):
                if any(value is not None for value in arguments):
                    raise StratboxValueError('sdk.request_arguments')
                return normalize_intent(action, snapshot=snapshot)
            elif isinstance(action, str):
                identifier = action
            else:
                raise StratboxTypeError('sdk.action_required')
            request = InvocationRequest(identifier,
                inputs if inputs is not None else {}, parameters if parameters is not None else {}, target, outputs,
                constraints if constraints is not None else ExecutionConstraints(), anchor)
            return normalize_intent(request, snapshot=snapshot)

    def prepare(self, action, *, inputs=None, parameters=None, target=None, outputs=None,
                constraints=None, anchor=None):
        from stratbox.actions.preparation import prepare
        intent = self.intent(action, inputs=inputs, parameters=parameters, target=target,
                             outputs=outputs, constraints=constraints, anchor=anchor)
        return prepare(intent, snapshot=self._intent_snapshot(intent), build_identity=self.build_identity)

    def invoke(self, action, *, inputs=None, parameters=None, target=None, outputs=None,
               constraints=None, anchor=None, timeout=None):
        plan = self.prepare(action, inputs=inputs, parameters=parameters, target=target, outputs=outputs,
                            constraints=constraints, anchor=anchor)
        return self.run(plan, timeout=timeout)

    def preflight(self, action, *, inputs=None, parameters=None, target=None, outputs=None,
                  constraints=None, anchor=None, resolve_methods=True):
        """Inspect a selected request without network access or external mutation."""
        self._check_open()
        from .readiness import preflight
        return preflight(self, action, inputs=inputs, parameters=parameters, target=target,
                         outputs=outputs, constraints=constraints, anchor=anchor, resolve_methods=resolve_methods)

    def export_recovery(self, destination, *, timeout=60, limits=None, retained_references=()):
        self._check_open()
        from stratbox.core.recovery import export_recovery_package
        return export_recovery_package(self, destination, timeout=timeout, limits=limits,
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

    def run(self, plan, *, timeout=None):
        self._check_open()
        snapshot = self._plan_snapshot(plan)
        return self.session.run(plan, timeout=timeout, expected_catalog=snapshot.identity)

    def submit(self, action_or_plan, *, inputs=None, parameters=None, target=None, outputs=None,
               constraints=None, anchor=None, timeout=None):
        from stratbox.actions.plan import PreparedPlan
        if isinstance(action_or_plan, PreparedPlan):
            if any(value is not None for value in (inputs, parameters, target, outputs, constraints, anchor)):
                raise StratboxValueError('sdk.prepared_plan_arguments')
            plan = action_or_plan
        else:
            plan = self.prepare(action_or_plan, inputs=inputs, parameters=parameters, target=target, outputs=outputs,
                                constraints=constraints, anchor=anchor)
        snapshot = self._plan_snapshot(plan)
        return self.session.submit(plan, timeout=timeout, expected_catalog=snapshot.identity)

    def advance_source_state(self, *, max_pages=10, page_limit=1000, consumer_id='source-state'):
        """Replay a bounded journal slice before requesting a fresh state view."""
        from stratbox.core.observability.projections import SourceStateIndex
        session = self.session
        store = session.resolve_provider('source_state')
        return SourceStateIndex(store,consumer_id=consumer_id).advance(
            session.journal,max_pages=max_pages,page_limit=page_limit)

    def describe(self, action_id, *, offset=0, limit=100):
        self._check_open()
        from .machine import action_view
        definition = self.catalog.get(action_id)
        return action_view(definition, snapshot=self.snapshot, offset=offset, limit=limit)

    def describe_error(self, code):
        self._check_open()
        return self.snapshot.errors.describe(code)

    def discover_errors(self, *, query=None, category=None, offset=0, limit=100):
        self._check_open()
        if type(offset) is not int or offset < 0 or type(limit) is not int or not 1 <= limit <= 200:
            raise StratboxValueError('sdk.page_invalid')
        if query is not None and not isinstance(query, str):
            raise StratboxTypeError('sdk.query_invalid')
        definitions = [definition for definition in self.snapshot.errors.values()
            if (category is None or definition.category == category)
            and (query is None or query.casefold() in
                 (definition.code + ' ' + definition.title + ' ' + definition.description).casefold())]
        stop = min(offset + limit, len(definitions))
        return CatalogPage(tuple(self.describe_error(value.code) for value in definitions[offset:stop]),
                           offset, len(definitions), stop if stop < len(definitions) else None)

    def describe_plan(self, plan, *, offset=0, limit=100):
        self._check_open()
        from .machine import plan_view
        return plan_view(plan, offset=offset, limit=limit)

    def discover(self, *, kind=None, query=None, offset=0, limit=100):
        self._check_open()
        if kind not in {None, 'command', 'operation', 'scenario', 'cascade'}:
            raise StratboxValueError('sdk.kind_invalid')
        if type(offset) is not int or offset < 0 or type(limit) is not int or not 1 <= limit <= 200:
            raise StratboxValueError('sdk.page_invalid')
        if query is not None and not isinstance(query, str):
            raise StratboxTypeError('sdk.query_invalid')
        selected = [definition for _, definition in sorted(self.catalog.definitions.items())
                    if (kind is None or definition.kind == kind)
                    and (query is None or query.casefold() in (definition.id + ' ' + definition.summary).casefold())]
        stop = min(offset + limit, len(selected))
        return CatalogPage(tuple(self.describe(value.id) for value in selected[offset:stop]),
                           offset, len(selected), stop if stop < len(selected) else None)

    def close(self, *, wait=True, cancel=False):
        with self._lock:
            self._closed = True
            service = self._session
        if service is not None:
            service.close(wait=wait, cancel=cancel)

    def __enter__(self):
        self._check_open()
        return self

    def __exit__(self, *exc):
        self.close()
