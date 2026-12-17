"""One bound, versioned workspace for source operations and managed analytics."""
from __future__ import annotations

from contextlib import contextmanager
from pathlib import Path
from threading import RLock, Thread
from types import MappingProxyType
from uuid import uuid4

from stratbox.shared.errors import ErrorCategory, Severity, StratboxError
from stratbox.shared.errors.failures import ExecutionFailure
from stratbox.shared.identity import canonical_manifest_bytes
from ._space_access import SpaceAccess
from ._space_import import SpaceImports
from ._space_intake import issue_key
from ._space_results import SpacePlan, SpaceResult, logical, receipt, reopen
from .analytical._run_state import request_digest

_ACQUIRE = {'operation.series.acquire', 'operation.material.acquire',
            'operation.material.receive', 'operation.dbf.export_csv'}
_REFRESH = {'scenario.series.refresh', 'operation.series.extract_any'}
_PATHS = {'source', 'location', 'locator', 'index', 'input_dir', 'original_inputs', 'data_root',
          'source_inputs', 'file_locations', 'originals_dir', 'output_root', 'member_destination',
          'destination', 'named_destination', 'product_destination', 'space_form_files', 'space_form_conflicts'}


def _member_failure(catalog, code):
    """Only publisher availability and known data problems are local to a member."""
    from .analytical._publication_index import INDEX_FAILURES
    definition = catalog.get(code)
    if definition is None or definition.default_severity == Severity.CRITICAL:
        return False
    if code in INDEX_FAILURES or code in {
        'source.publication_missing', 'source.selection_empty', 'source.selection_incomplete',
        'source.charset_invalid', 'source.content_invalid', 'selection.period_unavailable',
    }:
        return True
    return definition.owner.startswith('stratbox.domains.') and definition.category in {
        ErrorCategory.INPUT, ErrorCategory.SOURCE, ErrorCategory.FORMAT, ErrorCategory.SCHEMA,
        ErrorCategory.SEMANTIC, ErrorCategory.VALIDATION, ErrorCategory.CALCULATION,
    }


class DataSpace(SpaceAccess, SpaceImports):
    """Own a single writer lease. All children share its routing and network policy."""

    @classmethod
    def open(cls, root, *, create=True, mode='update', network='cbr', providers=None,
             parallelism=None, settings=None, limits=None, snapshot=None,
             original_naming='original', original_prefix=None, extracted_naming='original', reuse='missing'):
        return cls(root, create=create, mode=mode, network=network, providers=providers,
                   parallelism=parallelism, settings=settings, limits=limits, snapshot=snapshot,
                   original_naming=original_naming, original_prefix=original_prefix, extracted_naming=extracted_naming, reuse=reuse)

    @classmethod
    def initialize(cls, root, *, template='restricted-statistics', **options):
        if template != 'restricted-statistics':
            raise ValueError('Unknown initialization template.')
        with cls.open(root, create=True, **options) as space:
            return space.root

    def __init__(self, root, *, create=True, mode='update', network='cbr', providers=None,
                 parallelism=None, settings=None, limits=None, snapshot=None,
                 original_naming='original', original_prefix=None, extracted_naming='original', reuse='missing'):
        from stratbox.actions.catalog import catalog_snapshot
        from stratbox.core.storage.space import SpaceStore
        if mode not in {'offline', 'update', 'rebuild', 'refresh'} or network not in {'offline', 'cbr', 'registered'}:
            raise ValueError('Unsupported space mode or source policy.')
        from ._space_naming import OriginalNaming
        self._catalog = snapshot if snapshot is not None else catalog_snapshot()
        self.routes = self._catalog.routes
        self._naming = OriginalNaming.configure(self.routes, original_naming, original_prefix)
        if reuse not in ('missing', 'validate'):
            raise ValueError('Choose reuse="missing" or reuse="validate".')
        if extracted_naming not in ('original', 'dated'):
            raise ValueError('Choose extracted_naming="original" or extracted_naming="dated".')
        self.mode, self.network = mode, network
        self.reuse, self.extracted_naming = reuse, extracted_naming
        from ._space_indexes import IndexPool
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
            from .analytical._run_state import read_json
            latest = read_json(self.store.checked('_registry/routes/' + prior[-1].name))
            if latest == manifest:
                return
            # Reconstruct the prior catalog from *current* routes. Equality
            # includes the prior digest, layout, ordering and complete bindings.
            # Only adding series can pass, never changing a saved coordinate.
            from dataclasses import replace
            known = latest.get('entries') if isinstance(latest, dict) else None
            if (not isinstance(known, list) or not known
                    or replace(self.routes, entries=tuple(
                        route for route in self.routes.entries if route.descriptor() in known
                    )).manifest() != latest):
                raise ValueError('space.routes_changed: migrate the declared routes before opening this space.')
        version = int(prior[-1].stem.split('-')[1]) + 1 if prior else 1
        self.store.create_document(f'_registry/routes/routes-{version:04d}.json', canonical_manifest_bytes(manifest))

    @property
    def universe(self):
        from ._space_universe import Universe
        self._check()
        return Universe(self.root, self.store, box=self.box)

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
                self._index_pool.clear()
                self.store.close()
                self._closed = True

    def preview_regional_archive(self, folder, *, profile='ru-macro'):
        """Check candidate regional CSVs without changing the workspace."""
        from ._regional_archive import import_archive
        with self._gate:
            return import_archive(self, folder, profile=profile, preview=True)

    def import_regional_archive(self, folder, *, profile='ru-macro'):
        """Validate dated regional CSVs and retain them as records for offline builds."""
        from ._regional_archive import import_archive
        with self._gate:
            return import_archive(self, folder, profile=profile)

    def network_allowed(self, target):
        self._check()
        return (self.mode not in {'offline', 'rebuild'} and self.network != 'offline'
                and (self.network == 'registered' or target.startswith('cbr.')))

    def _providers(self):
        from ._space_network import SourceNetwork
        from stratbox.core.formats.archives.members import RarArchiveReader
        result = dict(self.providers)
        result['http'] = SourceNetwork(result.get('http'), self.mode, self.network, access=self._publisher_access)
        result.setdefault('archive_reader', RarArchiveReader())
        return result

    @contextmanager
    def box(self, *, observer=None):
        from .client import StrategyBox
        self._check()
        providers = self._providers()
        try:
            with StrategyBox(snapshot=self._catalog, providers=providers, settings=self._settings,
                             provider_discovery=False, observer=observer) as box:
                yield box
        finally:
            providers['http'].close()

    @property
    def _binding(self):
        return request_digest([self.space_id, self._generation, self.routes.digest, self._catalog.identity,
                               self.mode, self.network, self.reuse, self.extracted_naming, self._naming.descriptor()])

    def prepare(self, task, /, **options):
        """Freeze logical intent without listing files, contacting publishers or reserving editions."""
        from .analytical.workspace import _TASKS
        self._check()
        if task not in _TASKS and task not in _ACQUIRE | _REFRESH | {'cascade.sources.refresh', 'universe.integrate'}:
            raise ValueError(f'Unknown managed action: {task}')
        wrong = _PATHS.intersection(options)
        if wrong:
            raise ValueError(f'Managed actions compute these addresses: {sorted(wrong)}')
        if task in _ACQUIRE | _REFRESH:
            self.routes.resolve(options['target'], options.get('asset_id'))
        if task == 'dbf_csv' and ('default_text_encoding' in options or 'encoding_overrides' in options):
            from .analytical.dbf_exports import normalize_encoding
            normalize_encoding(options)
        if task == 'industry_apk':
            from datetime import date
            from .analytical.industry import validate_selection
            dates = validate_selection(**options)
            if options.get('issues') is not None:
                options['issues'] = dates
            for key in ('date_from', 'date_to'):
                if options.get(key) is not None:
                    options[key] = date.fromisoformat(str(options[key])).isoformat()
        if task == 'regional_mart' and options.get('archive_folder') is not None:
            options['archive_folder'] = str(Path(options['archive_folder']).absolute())
        if task == 'cascade.sources.refresh':
            members = options.get('members')
            if not isinstance(members, (list, tuple)) or not 1 <= len(members) <= 10000:
                raise ValueError('A bounded nonempty sequence of requests is required.')
            normalized = []
            for member in members:
                action, args = self._child(member)
                if action not in _ACQUIRE | _REFRESH | set(_TASKS):
                    raise ValueError('Expected source operations or analytical tasks.')
                child = self.prepare(action, **args)
                if action == 'regional_mart' and 'archive_folder' in args:
                    member = dict(member, archive_folder=child.arguments['archive_folder'])
                normalized.append(member)
            options['members'] = tuple(normalized)
        if task == 'universe.integrate':
            for key in ('refs', 'mappings', 'dictionaries'):
                if key in options:
                    options[key] = tuple(options[key])
        return SpacePlan(self._binding, task, MappingProxyType(options), request_digest(logical([task, options])))

    @staticmethod
    def _child(member):
        if isinstance(member, str):
            member = {'target': member}
        args = dict(member)
        args.pop('required', None)
        return args.pop('action_id', 'scenario.series.refresh'), args

    def _plan(self, task, options):
        if isinstance(task, SpacePlan):
            if options:
                raise ValueError('A prepared request cannot be amended.')
            plan = task
        else:
            plan = self.prepare(task, **options)
        self._check()
        if plan.binding != self._binding or plan.digest != request_digest(logical([plan.task, plan.arguments])):
            raise ValueError('space.binding_changed')
        return plan

    def preflight(self, task, /, *, discover=False, **options):
        """Inspect obligations without admitting, restoring or downloading publication bodies."""
        from ._space_preflight import review
        if type(discover) is not bool:
            raise ValueError('discover must be a boolean.')
        with self._gate:
            return review(self, self._plan(task, options), discover=discover)

    def run(self, task, /, *, observe=None, **options):
        plan = self._plan(task, options)
        with self._gate:
            return self._execute(plan, observe=observe)

    def acquire(self, target, issue=None, **options):
        return self.run('operation.series.acquire', target=target, issue=issue, **options)

    def _execute(self, plan, *, observe=None, progress=None):
        self._check()
        if plan.binding != self._binding or plan.digest != request_digest(logical([plan.task, plan.arguments])):
            raise ValueError('space.binding_changed')
        if not self._execution_depth:
            self._publisher_access = self._index_pool.begin(plan, preview=False)
        self._execution_depth += 1
        try:
            return self._dispatch(plan, observe, progress)
        finally:
            self._execution_depth -= 1
            if not self._execution_depth:
                self._publisher_access = None
                self._index_pool.clear()

    def _dispatch(self, plan, observe, progress):
        task, args = plan.task, dict(plan.arguments)
        if task == 'universe.integrate':
            return self.universe.integrate(**args)
        if task == 'cascade.sources.refresh':
            return self._cascade(args, observe)
        if task in _REFRESH | _ACQUIRE:
            return self._series(task, args)
        from ._space_tasks import run_analytical
        return run_analytical(self, task, args, observe, progress)

    def _cascade(self, args, observe):
        children, failures = [], []
        for i, member in enumerate(args['members']):
            action, options = self._child(member)
            required = isinstance(member, str) or member.get('required', True)
            try:
                child = self.run(action, observe=observe, **options)
            except StratboxError as exc:
                if (exc.outcome != 'failed' or not _member_failure(self._catalog.errors, exc.code)
                        or getattr(exc.diagnostic, 'severity', None) == Severity.CRITICAL):
                    raise
                failure = {'code': exc.code}
                if exc.diagnostic is not None:
                    failure['diagnostic_id'] = exc.diagnostic.diagnostic_id
                child = receipt(self, action, (), outcome='failed', request={
                    key: value for key, value in options.items() if key != 'archive_folder'
                }, manifest={'failure': failure, 'journal': {'diagnostic_counts': {exc.code: 1}}})
            except FileNotFoundError as exc:
                if exc.filename is not None:
                    raise
                failures.append({'ordinal': i, 'error': str(exc), 'required': required})
                continue
            children.append(child)
            if child.outcome != 'succeeded':
                failure = child.manifest.get('failure') or {}
                code = failure.get('code')
                if child.outcome in {'cancelled', 'unknown'} or (
                        code and not _member_failure(self._catalog.errors, code)):
                    raise ExecutionFailure(code or 'execution.result_unsuccessful', outcome=child.outcome)
                failures.append({'ordinal': i, 'error': code or child.outcome, 'required': required,
                                 'run_id': child.run_id, 'action': action})
        outcome = ('failed' if any(e['required'] for e in failures) else 'partial') if failures else 'succeeded'
        return receipt(self, 'cascade.sources.refresh', [r for c in children for r in c.selection],
                       children=children, outcome=outcome, request=dict(args, members=[
                           {k: v for k, v in m.items() if k != 'archive_folder'} if not isinstance(m, str) else m
                           for m in args['members']]),
                       manifest={'failures': failures, 'children': [c.run_id for c in children]})

    def _series(self, task, args):
        from . import _space_series
        target = args['target']
        day = issue_key(args.get('issue'))
        asset_id = args.get('asset_id')
        if task == 'operation.dbf.export_csv':
            args['representation'] = 'readables'
        route = self.routes.resolve(target, asset_id, purpose=args.get('representation'))
        if task in _REFRESH:
            route = _space_series.refresh_route(route, args.get('representation'))
        if target == 'cbr.service_network.bank_offices':
            from ._space_sources_tables import office_incoming
            office_incoming(self, args)
        if args.get('material') is None and self.mode != 'rebuild' and route.partition != 'capture':
            if route.entry_role == 'originals':
                refs = self.admit(target, issue=day, asset_id=asset_id)
                if refs and day is None:
                    args['issue'] = refs[-1].metadata['issue']
            else:
                for key, name, payload in self.candidates(target, issue=day, asset_id=asset_id):
                    args.update(issue=key, filename=name, material=payload)
        if task in _ACQUIRE:
            refs = _space_series.acquire(self, **args)
            return receipt(self, task, refs, request=args)
        result = _space_series.refresh(self, **args)
        refs = tuple(r for key, group in result.items() if key.endswith('_refs') for r in group)
        return receipt(self, task, refs, request=args, dataset=result['dataset'], assessment=result['assessment'])

    def submit(self, task, /, *, observe=None, **options):
        """Use the analytical progress protocol while serializing top-level profile writers."""
        from .analytical._progress import AnalyticalTaskHandle, TaskProgress
        from .analytical.workspace import _TASKS
        plan = self._plan(task, options)
        task = plan.task
        if task not in _TASKS:
            raise ValueError('Asynchronous submissions require an analytical task.')
        progress = TaskProgress(task, uuid4().hex)
        handle = AnalyticalTaskHandle(progress)

        def execute():
            try:
                with self._gate:
                    value = self._execute(plan, observe=observe, progress=progress)
                handle._future.set_result(value)
            except BaseException as exc:
                progress.finish({'execution': 'failed', 'coverage': 'unknown'})
                if not handle.done():
                    handle._future.set_exception(exc)
            finally:
                with self._lock:
                    self._active.discard(worker)

        worker = Thread(target=execute, name=f'stratbox-space-{task}')
        with self._lock:
            if self._closing:
                raise ValueError('The data space is closing.')
            self._active.add(worker)
            worker.start()
        return handle

    def open_result(self, task, run_id):
        self._check()
        return reopen(self, task, run_id)
