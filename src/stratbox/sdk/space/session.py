"""One managed request owns progress, child identities and borrowed source sessions."""
from __future__ import annotations
from threading import RLock
from stratbox.shared.identity import canonical_manifest_bytes
from stratbox.sdk._requests import request_digest

from contextlib import contextmanager, suppress
from contextvars import ContextVar
from dataclasses import dataclass, field
from datetime import datetime, timezone
from uuid import uuid4


from stratbox.sdk.analytical.execution.progress import TaskProgress

_CURRENT = ContextVar('stratbox_managed_run', default=None)


def new_progress(task):
    run_id = datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ') + '-' + uuid4().hex[:12]
    return TaskProgress(task, run_id)


def current_run(space):
    run = _CURRENT.get()
    return run if run is not None and run.space is space else None


@dataclass(frozen=True)
class ManagedRun:
    """The writer admits one root. A child borrows policy, never a different profile's box."""

    space: object
    plan: object
    progress: TaskProgress
    observe: object = None
    parent: ManagedRun | None = None
    ordinal: int | None = None
    witness: str = ''
    _actions: list = field(default_factory=list, compare=False, repr=False)

    _action_lock: object = field(default_factory=RLock, compare=False, repr=False)
    _borrowed: list = field(default_factory=list, compare=False, repr=False)

    @property
    def run_id(self):
        return self.progress.run_id

    def child(self, plan, ordinal):
        return ManagedRun(self.space, plan, new_progress(plan.task), self.observe, self, ordinal)

    @contextmanager
    def activate(self):
        token = _CURRENT.set(self)
        try:
            yield self
        finally:
            _CURRENT.reset(token)

    def check_cancelled(self):
        if self.parent is not None:
            self.parent.check_cancelled()
        self.progress.check()

    @contextmanager
    def open_box(self, observer=None, *, extra_providers=None):
        self.check_cancelled()
        if self._borrowed and not extra_providers and observer is None:
            yield self._borrowed[-1]
            return
        with self.space._new_box(observer=self.observe if observer is None else observer,
                                 extra_providers=extra_providers) as box:
            box._managed_run = self
            try:
                yield box
            finally:
                del box._managed_run

    @contextmanager
    def segment_session(self):
        """Share the scoped HTTP owner, command budgets and accepted value lifetime."""
        with self.open_box() as box:
            self._borrowed.append(box)
            try:
                yield box
            finally:
                self._borrowed.pop()

    def record_prepared(self, box, plan, stage, consume):
        """Reconcile the submitted handle even if progress or the consumer fails."""
        self.check_cancelled()
        stream = box.session.journal.checkpoint().stream_id
        handle = box.submit(plan)
        row = dict(action=plan.action_id, run_id=handle.run_id, stream_id=stream, stage=stage,
                   plan=plan.fingerprint, scope='root', retention='session', outcome='unknown')
        result = None
        try:
            try:
                with self._action_lock:
                    self._actions.append(row)
                self.progress.register(handle, plan.action_id, stage)
            except BaseException:
                with suppress(Exception):
                    handle.cancel()
                with suppress(Exception):
                    result = handle.result()
                    row['outcome'] = result.outcome
                raise
            result = handle.result()
            with self._action_lock:
                row['outcome'] = result.outcome
            result.require()
            try:
                value = consume(result)
                if hasattr(value, '__next__'):
                    raise TypeError('A result consumer cannot return a borrowed iterator.')
            except BaseException:
                with self._action_lock:
                    row['consumption'] = 'failed'
                raise
            with self._action_lock:
                row['consumption'] = 'succeeded'
            return value
        finally:
            try:
                self.progress.settle(handle, result)
            finally:
                if result is not None:
                    result.close()

    def record_action(self, box, action, inputs, target, parameters):
        self.check_cancelled()
        plan = box.prepare(action, target=target, inputs=inputs, parameters=parameters)
        stage = next((scope.action_stage for scope in plan.scopes
                      if scope.scope_id == 'root' and scope.action_stage), 'acquisition')
        return self.record_prepared(box, plan, stage, lambda result: {
            name: result.output(name) for name in result.outputs})

    def lineage(self, manifest):
        with self._action_lock:
            rows = [dict(row) for row in self._actions]
        transient = {row['run_id'] for row in rows}
        stream = manifest.get('journal', {}).get('stream_id')
        for run_id in sorted(self.progress.child_run_ids() - transient):
            rows.append(dict(run_id=run_id, stream_id=stream, retention='profile'))
        scope = dict(task=self.plan.task, parent_id=self.parent.run_id if self.parent else None,
                     ordinal=self.ordinal, action_count=len(rows))
        if self.parent or rows or self.plan.children:
            scope.update(run_id=self.run_id, request_digest=self.plan.digest)
        if not rows and manifest.get('space_members'):
            scope['basis'] = 'verified_selection'
        return scope, rows


class SpaceSession:
    def __init__(self, root, *, create=True, mode='update', network='cbr', providers=None,
                 parallelism=None, settings=None, limits=None, snapshot=None,
                 original_naming='original', original_prefix=None, extracted_naming='original', reuse='missing'):
        from stratbox.actions.catalog import catalog_snapshot
        from stratbox.core.storage.space import SpaceStore
        if mode not in {'offline', 'update', 'rebuild', 'refresh'} or network not in {'offline', 'cbr', 'registered'}:
            raise ValueError('Unsupported space mode or source policy.')
        from stratbox.sdk.space.layout.naming import OriginalNaming
        self._catalog = snapshot if snapshot is not None else catalog_snapshot()
        self.routes = self._catalog.routes
        self._naming = OriginalNaming.configure(self.routes, original_naming, original_prefix)
        if reuse not in ('missing', 'validate'):
            raise ValueError('Choose reuse="missing" or reuse="validate".')
        if extracted_naming not in ('original', 'dated'):
            raise ValueError('Choose extracted_naming="original" or extracted_naming="dated".')
        self.mode, self.network = mode, network
        self.reuse, self.extracted_naming = reuse, extracted_naming
        from stratbox.sdk.space.acquisition.indexes import IndexPool
        self._index_pool = IndexPool()
        self._execution_depth = 0
        self._publisher_access = None
        self.providers = dict(providers or {})
        self._settings, self._limits, self.parallelism = settings, limits, parallelism
        self._lock = RLock()
        self._active = set()
        self._closing = self._closed = False
        self._gate = RLock()
        self.store = SpaceStore(root, create=create, input_directories=('originals', 'regional-archive'))
        try:
            self.root = self.store.root
            self.space_id = self.store.space_id
            self._generation = uuid4().hex
            self._install_routes()
        except BaseException:
            self.store.close()
            raise

    def _install_routes(self):
        manifest = self.routes.manifest()
        path = self.store.directory('_registry/routes')
        prior = sorted(path.glob('routes-*.json'))
        if prior:
            from stratbox.sdk.analytical.execution.run_state import read_json
            latest = read_json(self.store.checked('_registry/routes/' + prior[-1].name))
            if latest == manifest:
                return
            # Reconstruct the prior catalog from *current* routes. Equality
            # includes the prior digest, layout, ordering and complete bindings.
            # Preserve every saved coordinate, including numbered selectors.
            from dataclasses import replace
            known = latest.get('entries') if isinstance(latest, dict) else None
            def prior_route(route):
                # The reviewed annual bulletin also ships as two kinds of archive.
                if (route.publication_id == 'rosstat.population_municipalities.publications'
                        and route.formats == ('rar', 'xlsx', 'zip')):
                    old = replace(route, formats=('xlsx',))
                    previous = latest.get('numbered') if route.digits and isinstance(latest, dict) else known
                    if isinstance(previous, list) and old.descriptor() in previous:
                        return old
                return route

            old_entries = tuple(map(prior_route, self.routes.entries))
            old_numbered = tuple(map(prior_route, self.routes.numbered))
            # Only additive product placements may extend an existing layout.
            products = latest.get('products', {}) if isinstance(latest, dict) else {}
            if (not isinstance(known, list) or not known or not isinstance(products, dict)
                    or any(self.routes.products.get(k) != v for k, v in products.items())
                    or replace(self.routes, products=products, entries=tuple(
                        route for route in old_entries if route.descriptor() in known
                    ), numbered=old_numbered).manifest() != latest):
                raise ValueError('space.routes_changed: migrate the declared routes before opening this space.')
        version = int(prior[-1].stem.split('-')[1]) + 1 if prior else 1
        self.store.create_document(f'_registry/routes/routes-{version:04d}.json', canonical_manifest_bytes(manifest))

    def _check(self):
        if self._closed:
            raise ValueError('The data space is closed.')

    def __enter__(self):
        self._check()
        return self

    def __exit__(self, *exc):
        self.close()

    def close(self):
        with self._lock:
            if self._closed:
                return
            self._closing = True
            tasks = tuple(self._active)
        for task in tasks:
            task.join()
        with self._gate:
            if not self._closed:
                self._index_pool.close()
                self.store.close()
                self._closed = True

    def network_allowed(self, target):
        self._check()
        return (self.mode not in {'offline', 'rebuild'} and self.network != 'offline'
                and (self.network == 'registered' or target.startswith('cbr.')))

    def _providers(self):
        from stratbox.sdk.space.acquisition.network import SourceNetwork
        from stratbox.core.formats.archives.members import RarArchiveReader
        result = dict(self.providers)
        result['http'] = SourceNetwork(result.get('http'), self.mode, self.network, access=self._publisher_access)
        result.setdefault('archive_reader', RarArchiveReader())
        return result

    def box(self, *, observer=None):
        run = current_run(self)
        if run is not None:
            return run.open_box(observer)
        return self._new_box(observer=observer)

    @contextmanager
    def _new_box(self, observer=None, *, extra_providers=None):
        from stratbox.sdk.client import StrategyBox
        self._check()
        providers = self._providers()
        try:
            if extra_providers:
                if 'http' in extra_providers:
                    raise ValueError('A managed provider cannot override source policy.')
                providers.update(extra_providers)
            with StrategyBox(snapshot=self._catalog, providers=providers, settings=self._settings,
                             provider_discovery=False, observer=observer) as box:
                yield box
        finally:
            providers['http'].close()

    @property
    def _binding(self):
        return request_digest([self.space_id, self._generation, self.routes.digest, self._catalog.identity,
                               self.mode, self.network, self.reuse, self.extracted_naming, self._naming.descriptor()])
