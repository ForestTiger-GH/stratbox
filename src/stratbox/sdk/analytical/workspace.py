"""Use the ordinary SDK, journal and storage owners for a finite analytical run."""
from __future__ import annotations

from collections import Counter
from collections.abc import Mapping
from dataclasses import dataclass
from datetime import date, datetime, timezone
from importlib import import_module
from math import isfinite
from pathlib import Path
import re
from threading import Thread
from time import monotonic
from zipfile import BadZipFile, ZipFile
from uuid import uuid4

from stratbox import __version__
from stratbox.core.execution.contracts import ExecutionSettings
from stratbox.core.formats.archives.members import RarArchiveReader
from stratbox.core.network.contracts import HttpFailure
from stratbox.core.storage.ownership_lock import held_anchor
from stratbox.core.storage.streams import scan_identity
from stratbox.shared.identity import ByteIdentity
from stratbox.sdk.formatting import format_diagnostic
from stratbox.sdk.profile import LocalProfile, PersistentLimits
from stratbox.shared.errors import StratboxError, diagnostic_view

from ._context import TaskContext
from ._measurements import execution_measurements, process_memory
from ._obligations import finalize
from ._progress import AnalyticalTaskHandle, TaskCancelled, TaskProgress
from ._run_state import RunState, output_path, proof_matches, read_json, request_digest, write_json

_TASKS = {
    'frank_rg': 'frank_directory',
    'cbr_originals': 'originals',
    'escrow_history': 'escrow',
    'industry_apk': 'industry',
    'kep2': 'kep2',
    'dbf_csv': 'dbf_exports',
    'banking_forms': 'banking_forms',
    'regional_mart': 'regional_mart',
}
_LOCAL_INPUTS = ('input_dir', 'source', 'originals_dir', 'index', 'data_root')
_SOURCE_TASKS = frozenset({'frank_rg', 'cbr_originals', 'dbf_csv'})
_MODES = frozenset({'update', 'rebuild', 'refresh', 'offline'})


def _original_locations(value):
    """Authorize only explicitly supplied original paths, including family maps."""
    if isinstance(value, (str, Path)):
        yield value
    elif isinstance(value, Mapping):
        for item in value.values():
            yield from _original_locations(item)
    elif isinstance(value, (tuple, list)):
        for item in value:
            yield from _original_locations(item)


def _index_locations(value):
    if isinstance(value, Mapping):
        for key, item in value.items():
            if key == 'index' and isinstance(item, (str, Path)):
                yield item
            elif isinstance(item, Mapping):
                yield from _index_locations(item)


class TaskSelectionError(RuntimeError):
    """Report a withheld product selection together with completed route metrics."""

    def __init__(self, message, metrics):
        super().__init__(message)
        self.metrics = metrics


class _OfflineHttp:
    def exchange(self, request, **options):
        return HttpFailure('capability_missing', 'admission')

    def exchange_into(self, request, sink, **options):
        return self.exchange(request, **options)


def _json_value(value):
    """Project route metadata while keeping material bodies out of the report."""
    if isinstance(value, Mapping):
        return {str(key): _json_value(item) for key, item in value.items()}
    if isinstance(value, (tuple, list)):
        return [_json_value(item) for item in value]
    if value is None or type(value) in (str, int, bool):
        return value
    if type(value) is float:
        return value if isfinite(value) else None
    if isinstance(value, Path):
        return str(value)
    if isinstance(value, date):
        return value.isoformat()
    identity = getattr(value, 'identity', None)
    result = {'type': type(value).__name__}
    if isinstance(identity, str):
        result['identity'] = identity
    elif hasattr(identity, 'sha256'):
        result.update(sha256=identity.sha256, size=identity.size)
    return result


def _exception(error, *, catalog):
    failure = {'type': type(error).__name__, 'message': str(error)[:2000]}
    if isinstance(error, StratboxError):
        failure.update(code=error.code, context=dict(error.context), cause_refs=error.cause_refs)
        if error.diagnostic is not None:
            failure['diagnostic'] = diagnostic_view(error.diagnostic)
            try:
                failure['message'] = format_diagnostic(error.diagnostic, catalog=catalog)
            except (KeyError, StratboxError):
                pass
    return failure


def _journal_report(box, checkpoint, *, run_ids):
    journal = box.session.journal
    end = journal.checkpoint().tail
    cursor = checkpoint.tail
    outcomes, diagnostic_counts = Counter(), Counter()
    diagnostics = []
    while cursor < end:
        page = journal.read_page(after=cursor, limit=min(1000, end - cursor))
        for fact in page.facts:
            if fact.run_id not in run_ids:
                continue
            if fact.kind == 'run.finished':
                outcomes[fact.data['outcome']] += 1
            elif fact.kind == 'diagnostic.emitted':
                code = fact.data['diagnostic_code']
                diagnostic_counts[code] += 1
                if len(diagnostics) < 200:
                    occurrence = box.evidence.fact(fact).data.get('diagnostic', {})
                    diagnostics.append({'sequence': fact.sequence, 'code': code,
                                        'run_id': fact.run_id, **dict(occurrence)})
        cursor = page.scanned_through
    return ({'stream_id': checkpoint.stream_id, 'after': checkpoint.tail, 'through': end,
             'action_outcomes': dict(outcomes), 'diagnostic_counts': dict(diagnostic_counts),
             'diagnostics_omitted': sum(diagnostic_counts.values()) - len(diagnostics)}, diagnostics)


def _freeze(value):
    """Snapshot the client's selection while preserving provider and material references."""
    if isinstance(value, Mapping):
        return {key: _freeze(item) for key, item in value.items()}
    if isinstance(value, list):
        return [_freeze(item) for item in value]
    if isinstance(value, tuple):
        return tuple(_freeze(item) for item in value)
    if isinstance(value, (set, frozenset)):
        return type(value)(_freeze(item) for item in value)
    return value


def _logical_request(key, value, *, local_tree=False):
    local_tree = local_tree or key in {'original_inputs', 'space_form_files'}
    if isinstance(value, Mapping):
        return {str(name): _logical_request(name, item, local_tree=local_tree) for name, item in value.items()
                if name not in {'parallelism'}}
    if isinstance(value, (tuple, list, set, frozenset)):
        values = [_logical_request(key, item, local_tree=local_tree) for item in value]
        return sorted(values, key=request_digest) if isinstance(value, (set, frozenset)) else values
    if isinstance(value, Path) or ((local_tree or key in _LOCAL_INPUTS) and isinstance(value, str)):
        return {'local': Path(value).name if key in {'source', 'index'} else True}
    return _json_value(value)


def _path_matches(path, item):
    try:
        if path.stat().st_size != item['size']:
            return False
        with path.open('rb') as stream:
            return scan_identity(stream, limit=item['size']) == ByteIdentity(item['sha256'], item['size'])
    except (OSError, ValueError):
        return False


def _storage_measurements(profile):
    try:
        usage = profile.usage()
        return {key: usage[key] for key in ('physical', 'source_state', 'effects',
                                            'ledger', 'projection_backlog')}
    except (OSError, StratboxError) as error:
        return {'measurement_error': getattr(error, 'code', type(error).__name__)}


@dataclass(frozen=True)
class AnalyticalResult:
    output_dir: Path
    manifest: Mapping[str, object]
    selection: tuple = ()

    @property
    def manifest_path(self):
        return self.output_dir / 'manifest.json'

    @property
    def outcome(self):
        return self.manifest['outcome']['execution']

    def _verified_files(self, role):
        for item in self.manifest['artifacts']:
            if item['delivery'] != 'confirmed' or role is not None and item['role'] != role:
                continue
            try:
                path = output_path(self.output_dir, item['name'])
            except ValueError:
                continue
            if _path_matches(path, item):
                yield item['role'], path

    def files(self, *, role='result'):
        """Return verified, currently available deliveries with the selected role."""
        return tuple(path for _, path in self._verified_files(role))

    def downloads(self):
        """Return the primary package or books available to the caller."""
        return self.files() or self.files(role='workbook')

    def presentation(self) -> tuple[tuple[Path, ...], tuple[Path, ...]]:
        """Return all available files and the primary downloads after one verification pass."""
        verified = tuple(self._verified_files(None))
        primary = tuple(path for role, path in verified if role == 'result')
        return (tuple(path for _, path in verified),
                primary or tuple(path for role, path in verified if role == 'workbook'))


class AnalyticalWorkspace:
    """Open a local profile per task and deliver each run into a new directory."""

    def __init__(self, directory, *, output_root, mode='update', limits=None, settings=None,
                 providers=None, parallelism=None, space=None):
        if mode not in _MODES:
            raise ValueError(f'Choose a run mode from {", ".join(sorted(_MODES))}.')
        self.directory = Path(directory).expanduser().resolve()
        self.output_root = Path(output_root).expanduser().resolve()
        self.mode = mode
        self.space = space
        self.settings = settings if settings is not None else ExecutionSettings(max_retained_bytes=2 * 1024**3)
        if parallelism is not None:
            self.settings = self.settings.with_parallelism(parallelism)
        self.parallelism = self.settings.max_workers
        self.limits = limits or PersistentLimits(journal={
            'capacity': 500_000, 'max_bytes': 512 * 1024**2, 'max_objects': 500_000,
            'max_objects_bytes': 4 * 1024**3, 'max_ledger_bytes': 4 * 1024**3,
            'max_accepted_uses': 500_000, 'max_acceptance_groups': 500_000,
        })
        self.providers = dict(providers or {})
        self.providers.setdefault('archive_reader', RarArchiveReader())
        if mode in {'offline', 'rebuild'}:
            self.providers['http'] = _OfflineHttp()

    def _prepare(self, task):
        if task not in _TASKS:
            raise ValueError(f'Unknown analytical task: {task}')
        run_id = datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ') + '-' + uuid4().hex[:12]
        return TaskProgress(task, run_id)

    def run(self, task, /, *, observe=None, file_locations=(), **options):
        """Execute the same analytical composition used by submit."""
        return self._execute(self._prepare(task), observe, tuple(file_locations), _freeze(options))

    def submit(self, task, /, *, observe=None, file_locations=(), **options):
        """Start a task in one composition thread backed by the execution service."""
        progress = self._prepare(task)
        handle = AnalyticalTaskHandle(progress)
        locations, options = tuple(file_locations), _freeze(options)

        def execute():
            try:
                result = self._execute(progress, observe, locations, options)
            except BaseException as error:
                handle._future.set_exception(error)
            else:
                handle._future.set_result(result)

        Thread(target=execute, name=f'stratbox-analytical-{task}').start()
        return handle

    def _profile(self, workspace, locations, observer=None):
        return LocalProfile(workspace / 'profile', artifact_root=workspace / 'retained',
                            file_locations=locations, providers=self.providers, observer=observer,
                            settings=self.settings, limits=self.limits)

    def _execute(self, progress, observe, file_locations, options):
        try:
            task, run_id = progress.task, progress.run_id
            if self.space is not None:
                # The space exports confirmed selections separately on demand.
                if task in {'banking_forms', 'industry_apk'}:
                    options['zip_output'] = False
                if task == 'escrow_history':
                    options['output_format'] = 'xlsx'
                if task == 'frank_rg' and options.get('cleanup_mode', 'archive_only') != 'archive_only':
                    raise ValueError('A managed selection cannot modify source deliveries.')
            workspace, output = self.directory / task, self.output_root / task / run_id
            request = {'mode': self.mode, 'parallelism': self.parallelism, 'parameters': options}
            run = {'name': task, 'stratbox_version': __version__, 'build_identity': None, 'run_id': run_id}
            normalized = _logical_request('options', options)
            request_hash = request_digest(normalized)
            state = RunState(workspace / 'runs' / run_id, {'task': run, 'request': _json_value(request),
                             'normalized_request': normalized, 'request_sha256': request_hash,
                             'output': str(output), 'status': 'starting'})
            state.directory.mkdir(parents=True, exist_ok=False)
            with held_anchor(state.directory / 'run.lock'):
                state.update()
                if self.space is not None and task in {'dbf_csv', 'banking_forms'}:
                    files = options.get('space_form_files')
                    if files is None and 'originals_dir' not in options:
                        if self.mode in {'offline', 'rebuild'} or not self.space.network_allowed(
                                'cbr.reporting_forms.publications'):
                            files = {}
                    if files is not None:
                        from ._reporting_forms_originals import stage_form_files
                        with stage_form_files(files, state.directory) as staged:
                            return self._run(progress, state, workspace, output, observe, file_locations,
                                             {**options, 'space_form_files': staged})
                return self._run(progress, state, workspace, output, observe, file_locations, options)
        except BaseException:
            progress.finish({'execution': 'failed', 'coverage': 'unknown'})
            raise

    def _run(self, progress, state, workspace, output, observe, file_locations, options):
        task = progress.task
        run, request, request_hash = (state.entry[key] for key in ('task', 'request', 'request_sha256'))
        failed = None
        failure = None
        context = None
        metrics, journal, diagnostics = {}, {}, []
        parallelism, worker_time, values, physical = {}, {}, {}, {}
        coverage = {'groups': {}, 'units': {}, 'units_by_group': {}}
        phases = {}
        storage_before = storage_after = {}
        initial_memory = process_memory()
        try:
            output.mkdir(parents=True, exist_ok=False)
            locations = (output, *file_locations, *(options[key] for key in _LOCAL_INPUTS
                if isinstance(options.get(key), (str, Path))),
                *_original_locations(options.get('original_inputs')),
                *_original_locations(options.get('space_form_files')),
                *_index_locations(options.get('source_inputs')))
            try:
                with self._profile(workspace, locations, observe) as profile:
                    box = profile.box
                    run['build_identity'] = box.build_identity
                    initial = profile.journal.checkpoint()
                    storage_before = _storage_measurements(profile)
                    state.update(status='running', task=run, journal_after=initial.tail,
                                 journal_stream_id=initial.stream_id)
                    context = TaskContext(profile, workspace, output, self.mode, run_state=state,
                                          progress=progress, space=self.space)
                    progress.attach(context)
                    try:
                        progress.check()
                        route = import_module(f'{__package__}.{_TASKS[task]}').run
                        metrics = route(context, **options) or {}
                    except TaskCancelled:
                        pass
                    except Exception as error:
                        if isinstance(error, TaskSelectionError):
                            metrics = error.metrics
                        failed = error.outcome if isinstance(error, StratboxError) else 'failed'
                        failure = _exception(error, catalog=box.snapshot.errors)
                    coverage = context.obligations.finish()
                    if context.fulfillment is not None:
                        coverage['fulfillment'] = context.fulfillment
                    if context.capture is not None:
                        state.update(space_members=[ref.key for ref in context.capture.selection])
                    state.update(status='finalizing', groups=coverage['groups'],
                                 allow_partial=context.allow_partial, route_failure=failed)
                    with context.phase('reporting'):
                        journal, diagnostics = _journal_report(box, initial, run_ids=progress.child_run_ids())
                    try:
                        with context.phase('state_update'):
                            applied = box.state.advance(max_pages=1000, page_limit=1000)
                        journal['source_state_applied_through'] = applied.applied_through
                    except (OSError, StratboxError) as error:
                        journal['source_state_failure'] = _exception(error, catalog=box.snapshot.errors)
                    parallelism, worker_time, values = execution_measurements(box.session, self.settings)
                    physical = box.session.physical_work_accounting().as_dict()
                    storage_after = _storage_measurements(profile)
            except Exception as error:
                failed = failed or 'failed'
                stage = 'profile_open' if context is None else 'finalization'
                failure = failure or {**_exception(error, catalog=None), 'stage': stage}

            products = list(context.products.values()) if context is not None else []
            artifacts = list(context.artifacts.values()) if context is not None else []
            cancelled = progress.close_admission() or failed == 'cancelled'
            if cancelled:
                state.update(cancelled=True)
            selection = context.capture.selection if context is not None and context.capture else ()
            outcome = finalize(coverage['groups'], products, failure=failed,
                               cancelled=cancelled, fulfillment=coverage.get('fulfillment'),
                               selected=bool(selection) and task in _SOURCE_TASKS,
                               allow_partial=context.allow_partial if context is not None else False)
            elapsed = round(monotonic() - progress.started, 6)
            timings = context.timings.snapshot() if context is not None else {}
            phases = context.timings.progress() if context is not None else {}
            if context is not None:
                phases['delivery']['products'] = context.product_counts()
            related = progress.related_obligations()
            if related:
                coverage['related_obligations'] = related
            manifest = _json_value({
                'schema_version': 3, 'task': run, 'request': request, 'request_sha256': request_hash,
                'normalized_request': state.entry['normalized_request'],
                'outcome': outcome, 'coverage': coverage, 'products': products, 'artifacts': artifacts,
                'metrics': {**metrics, 'elapsed_seconds': elapsed}, 'parallelism': parallelism,
                'timing': {**timings, 'total_seconds': elapsed, 'phase_intervals_may_overlap': True,
                           'worker_time': worker_time},
                'physical_work': {'service': physical, 'actions': progress.measurements()},
                'progress_work': progress.terminal_work(),
                'resources': {'values': values, 'process_memory_before': initial_memory,
                              'process_memory_after': process_memory(),
                              'storage_before': storage_before, 'storage_after': storage_after},
                'journal': journal, 'diagnostics': diagnostics, 'failure': failure,
            })
            if self.space is not None:
                manifest['space_members'] = [ref.key for ref in selection]
            write_json(output / 'manifest.json', manifest)
        except BaseException:
            outcome = {'execution': 'failed', 'coverage': 'unknown'}
            progress.finish(outcome, groups=coverage['groups'], phases=phases, confirmed=coverage.get('fulfillment'))
            raise
        progress.finish(outcome, groups=coverage['groups'], phases=phases, confirmed=coverage.get('fulfillment'))
        return AnalyticalResult(output, manifest, selection)

    def open_result(self, task, run_id):
        """Reopen a run after verifying each effect and its current postcondition."""
        if task not in _TASKS or not isinstance(run_id, str) or not re.fullmatch(
                r'[0-9]{8}T[0-9]{6}Z-[0-9a-f]{12}', run_id):
            raise ValueError('Invalid analytical run identity.')
        workspace, output = self.directory / task, self.output_root / task / run_id
        directory = workspace / 'runs' / run_id
        if directory.resolve() != directory or output.resolve() != output:
            raise ValueError('Run directory must be at its registered location.')
        if not (directory / 'run.json').is_file():
            raise FileNotFoundError(directory / 'run.json')
        with held_anchor(directory / 'run.lock'):
            return self._open_result(task, run_id, workspace, output, directory)

    def _open_result(self, task, run_id, workspace, output, directory):
        entry = read_json(directory / 'run.json')
        if (entry['task']['name'] != task or entry['task']['run_id'] != run_id
                or entry['output'] != str(output)):
            raise ValueError('Run state does not identify this analytical result.')
        state = RunState(directory, entry)
        path = output / 'manifest.json'
        if path.is_symlink():
            raise ValueError('Run manifest must be a regular file at its published path.')
        try:
            manifest = read_json(path)
        except FileNotFoundError:
            manifest = None
        if manifest is not None and (manifest['schema_version'] != 3
                or manifest['task']['run_id'] != run_id or manifest['task']['name'] != task
                or manifest['request_sha256'] != entry['request_sha256']):
            raise ValueError('Manifest does not identify this analytical run.')

        selection = ()
        if 'space_members' in entry:
            if self.space is None:
                raise ValueError('This analytical run belongs to a managed data space.')
            if manifest is not None and manifest.get('space_members') != entry['space_members']:
                raise ValueError('Managed selection does not match the run checkpoint.')
            selection = tuple(self.space.store.member(name) for name in entry['space_members'])
            for ref in selection:
                self.space.store.path(ref)
        products = state.products()
        if manifest is not None:
            def bindings(rows):
                return {product['product_key']: (product['name'], product.get('effect_id'),
                        product.get('sha256'), product.get('size'), product['role'], product['required'])
                        for product in rows}
            if bindings(manifest['products']) != bindings(products):
                raise ValueError('Manifest products do not match the run checkpoints.')
        sources = products if manifest is None else [*products, *manifest['products']]
        unresolved = any(p['delivery'] in {'initiated', 'unknown'} for p in sources)
        recovered = manifest is None or unresolved
        if products:
            with self._profile(workspace, (output,)) as profile:
                for index, product in enumerate(products):
                    verified = self._reopen_product(profile, output, product, reconcile=recovered)
                    products[index] = verified
                    if recovered and product['delivery'] in {'initiated', 'unknown'}:
                        state.product(verified)
        artifacts = [product for product in products if product['delivery'] == 'confirmed']
        if manifest is None:
            groups = entry.get('groups', {})
            for group in groups.values():
                group['not_attempted'] += group['pending']
                group['pending'] = 0
            outcome = finalize(groups, products,
                failure=entry.get('route_failure') if entry['status'] == 'finalizing' else 'failed',
                cancelled=entry.get('cancelled', False), allow_partial=entry.get('allow_partial', False),
                fulfillment=entry.get('fulfillment'), selected=bool(selection) and task in _SOURCE_TASKS)
            manifest = {'schema_version': 3, 'task': entry['task'], 'request': entry['request'],
                        'request_sha256': entry['request_sha256'],
                        'normalized_request': entry['normalized_request'], 'outcome': outcome,
                        'coverage': {'groups': groups, 'units': {}, 'units_by_group': {}}, 'metrics': {},
                        'journal': {'stream_id': entry.get('journal_stream_id'),
                                    'after': entry.get('journal_after')},
                        'diagnostics': [], 'failure': {'code': 'analytical.interrupted'}}
            if entry.get('fulfillment') is not None:
                manifest['coverage']['fulfillment'] = entry['fulfillment']
        elif manifest['outcome']['execution'] == 'unknown' and unresolved:
            manifest['outcome'] = finalize(manifest['coverage']['groups'], products,
                                           allow_partial=entry.get('allow_partial', False),
                                           fulfillment=manifest['coverage'].get('fulfillment'),
                                           selected=bool(selection) and task in _SOURCE_TASKS)
        if (manifest['outcome']['execution'] not in {'cancelled', 'unknown'} and
                any(p['required'] and p['delivery'] == 'invalid' for p in products)):
            manifest['outcome']['execution'] = 'failed'
        manifest.update(products=products, artifacts=artifacts)
        if recovered:
            if 'space_members' in entry:
                manifest['space_members'] = entry['space_members']
            write_json(path, manifest)
        return AnalyticalResult(output, manifest, selection)

    @staticmethod
    def _reopen_product(profile, output, item, *, reconcile):
        if item['delivery'] not in {'confirmed', 'initiated', 'unknown', 'failed'} or 'effect_id' not in item:
            return item
        store, box = profile.providers['filestore'], profile.box
        receipt = box.session.lookup_effect(item['effect_id'])
        if receipt is not None and receipt.status == 'unknown' and reconcile:
            with box.invoke('command.artifact.reconcile', inputs={'effect': receipt}) as result:
                if result.outcome != 'succeeded':
                    return {**item, 'delivery': 'unknown', 'diagnostic': list(result.diagnostic_codes)}
            receipt = box.session.lookup_effect(item['effect_id'])
        if receipt is not None and receipt.status == 'unknown':
            return {**item, 'delivery': 'unknown'}
        if item['delivery'] in {'initiated', 'unknown', 'failed'} and (receipt is None or receipt.status == 'rejected'):
            return {**item, 'delivery': 'failed', 'diagnostic': 'delivery.effect_not_confirmed'}
        try:
            path = output_path(output, item['name'])
            verified = proof_matches(receipt, path, item, store) and _path_matches(path, item)
            if verified and 'members' in item:
                with ZipFile(path) as archive:
                    names = archive.namelist()
                verified = len(names) == len(item['members']) and set(names) == set(item['members'])
                if verified:
                    item = {**item, 'members': names}
        except (OSError, ValueError, BadZipFile):
            verified = False
        return ({**item, 'delivery': 'confirmed'} if verified else
                {**item, 'delivery': 'invalid', 'diagnostic': 'delivery.postcondition_changed'})
