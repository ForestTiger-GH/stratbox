"""Use the ordinary SDK, journal and storage owners for a finite analytical run."""
from __future__ import annotations

from collections import Counter
from collections.abc import Mapping
from dataclasses import dataclass
from datetime import date, datetime, timezone
from importlib import import_module
import json
from math import isfinite
from pathlib import Path
from time import monotonic
from uuid import uuid4

from stratbox import __version__
from stratbox.core.execution.contracts import ExecutionSettings
from stratbox.core.formats.archives.members import RarArchiveReader
from stratbox.core.network.contracts import HttpFailure
from stratbox.sdk.formatting import format_diagnostic
from stratbox.sdk.profile import LocalProfile, PersistentLimits
from stratbox.shared.errors import StratboxError, diagnostic_view

from ._context import TaskContext
from ._measurements import execution_measurements, process_memory

_TASKS = {
    'frank_rg': 'frank_directory',
    'cbr_originals': 'originals',
    'escrow_history': 'escrow',
    'industry_apk': 'industry',
    'kep2': 'kep2',
    'dbf_csv': 'dbf_exports',
    'banking_forms': 'banking_forms',
}
_LOCAL_INPUTS = ('input_dir', 'source', 'originals_dir', 'index')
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
            failure['message'] = format_diagnostic(error.diagnostic, catalog=catalog)
    return failure


def _journal_report(box, checkpoint):
    journal = box.session.journal
    end = journal.checkpoint().tail
    cursor = checkpoint.tail
    outcomes, diagnostic_counts = Counter(), Counter()
    diagnostics = []
    while cursor < end:
        page = journal.read_page(after=cursor, limit=min(1000, end - cursor))
        for fact in page.facts:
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


@dataclass(frozen=True)
class AnalyticalResult:
    output_dir: Path
    manifest: Mapping[str, object]

    @property
    def manifest_path(self):
        return self.output_dir / 'manifest.json'

    @property
    def outcome(self):
        return self.manifest['outcome']['execution']

    def files(self, *, role='result'):
        """Find named delivered files for presentation in a client."""
        return tuple(self.output_dir / item['name'] for item in self.manifest['artifacts']
                     if role is None or item['role'] == role)


class AnalyticalWorkspace:
    """Open a local profile per task and deliver each run into a new directory."""

    def __init__(self, directory, *, output_root, mode='update', limits=None, settings=None,
                 providers=None, parallelism=None):
        if mode not in _MODES:
            raise ValueError(f'Choose a run mode from {", ".join(sorted(_MODES))}.')
        self.directory = Path(directory).expanduser().resolve()
        self.output_root = Path(output_root).expanduser().resolve()
        self.mode = mode
        self.settings = settings if settings is not None else ExecutionSettings(max_retained_bytes=2 * 1024**3)
        if parallelism is not None:
            self.settings = self.settings.with_parallelism(parallelism)
        self.parallelism = self.settings.max_workers
        self.limits = limits or PersistentLimits(journal={
            'capacity': 500_000, 'max_bytes': 512 * 1024**2, 'max_objects': 500_000,
            'max_objects_bytes': 4 * 1024**3, 'max_ledger_bytes': 4 * 1024**3,
            'max_accepted_uses': 500_000, 'max_acceptance_groups': 500_000,
        }, effects={'max_hot_bytes': max(64 * 1024**2, 2 * self.parallelism * 16 * 1024**2)})
        self.providers = dict(providers or {})
        self.providers.setdefault('archive_reader', RarArchiveReader())
        if mode in {'offline', 'rebuild'}:
            self.providers['http'] = _OfflineHttp()

    def run(self, task, /, *, observe=None, file_locations=(), **options):
        if task not in _TASKS:
            raise ValueError(f'Unknown analytical task: {task}')
        route = import_module(f'{__package__}.{_TASKS[task]}').run
        run_id = datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ') + '-' + uuid4().hex[:12]
        workspace = self.directory / task
        output = self.output_root / task / run_id
        output.mkdir(parents=True, exist_ok=False)
        started = monotonic()
        initial_memory = process_memory()
        metrics, failure, outcome = {}, None, 'succeeded'
        locations = (output, *file_locations, *(options[key] for key in _LOCAL_INPUTS
            if isinstance(options.get(key), (str, Path))),
            *_original_locations(options.get('original_inputs')),
            *_index_locations(options.get('source_inputs')))
        with LocalProfile(workspace / 'profile', artifact_root=workspace / 'retained',
                file_locations=locations, providers=self.providers, observer=observe,
                settings=self.settings, limits=self.limits) as profile:
            initial = profile.journal.checkpoint()
            context = TaskContext(profile, workspace, output, self.mode)
            try:
                metrics = route(context, **options) or {}
            except Exception as error:
                outcome = error.outcome if isinstance(error, StratboxError) else 'failed'
                failure = _exception(error, catalog=profile.box.snapshot.errors)
            build = profile.box.build_identity
            with context.phase('reporting'):
                journal, diagnostics = _journal_report(profile.box, initial)
            try:
                with context.phase('state_update'):
                    applied = profile.box.state.advance(max_pages=1000, page_limit=1000)
                journal['source_state_applied_through'] = applied.applied_through
            except (OSError, StratboxError) as error:
                journal['source_state_failure'] = _exception(error, catalog=profile.box.snapshot.errors)
            parallelism, worker_time, values = execution_measurements(profile.box, self.settings)
        counts = Counter(unit['status'] for unit in context.coverage.values())
        expected = len(context.coverage)
        processed = counts['processed']
        if outcome == 'succeeded' and expected > processed and not any(
                item['role'] == 'result' for item in context.artifacts.values()):
            outcome = 'partial' if any(item['role'] == 'workbook' for item in context.artifacts.values()) else 'failed'
        coverage = ('complete' if processed == expected and expected else 'partial' if processed
                    else 'none' if expected else 'unknown' if failure else 'not_applicable')
        elapsed = round(monotonic() - started, 6)
        manifest = _json_value({
            'schema_version': 2,
            'task': {'name': task, 'stratbox_version': __version__, 'build_identity': build, 'run_id': run_id},
            'request': {'mode': self.mode, 'parallelism': self.parallelism, 'parameters': options},
            'outcome': {'execution': outcome, 'coverage': coverage},
            'coverage': {'expected': expected, 'processed': processed, 'missing': counts['missing'],
                         'failed': counts['failed'], 'units': context.coverage},
            'artifacts': list(context.artifacts.values()),
            'metrics': {**metrics, 'elapsed_seconds': elapsed},
            'parallelism': parallelism,
            'timing': {**context.timings.snapshot(), 'total_seconds': elapsed,
                       'phase_intervals_may_overlap': True, 'worker_time': worker_time},
            'resources': {'values': values, 'process_memory_before': initial_memory,
                          'process_memory_after': process_memory()},
            'journal': journal, 'diagnostics': diagnostics, 'failure': failure,
        })
        temporary = output / '.manifest.tmp'
        temporary.write_text(json.dumps(manifest, ensure_ascii=False, indent=2, allow_nan=False) + '\n',
                             encoding='utf-8')
        manifest_path = output / 'manifest.json'
        temporary.replace(manifest_path)
        return AnalyticalResult(output, manifest)
