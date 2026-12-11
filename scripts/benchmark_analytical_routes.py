"""Measure finite AnalyticalWorkspace cases on declared, byte-verified corpora.

Case JSON fields are task, options, inputs and optional mode, parallelism,
settings, limits, http and variants. Inputs map keys to paths relative to the
case file, or {"path": ..., "sha256": ...} for files with a pinned digest.
Use {"$input": "key"} wherever a route option names a local file or directory.
An optional HTTP map keys recorded responses by URL, with body as an input
reference, status and headers. Offline is the default mode. An offline variant
can replace a declared file with {"path": ..., "missing": true} to verify
retained-source access without a supplied file.

The built-in clean and same-input samples share one profile and use separate
processes. Variants named one-revision, one-option and offline override case
options or input bindings and each use a separately seeded persistent profile.
An altered revision or option additionally runs against a fresh profile with
those same inputs and options.
"""

from __future__ import annotations

import argparse
from collections import Counter
from contextlib import nullcontext
from datetime import datetime, timezone
from hashlib import sha256
from importlib.metadata import PackageNotFoundError, distribution
import json
from math import isfinite
import os
from pathlib import Path
import platform
from shutil import disk_usage
from statistics import median
import subprocess
import sys
from tempfile import SpooledTemporaryFile
from threading import Lock
from time import perf_counter, process_time
from urllib.parse import urlsplit
from zipfile import ZipFile

if __package__:
    from .benchmark_progress import atomic_json
    from .qualification_inventory import git, source_digest
else:
    from benchmark_progress import atomic_json
    from qualification_inventory import git, source_digest


ROOT = Path(__file__).resolve().parents[1]
VARIANTS = ('one-revision', 'one-option', 'offline')
DEPENDENCIES = ('stratbox', 'requests', 'urllib3', 'numpy', 'pandas', 'openpyxl', 'XlsxWriter',
                'xlrd', 'olefile', 'dbfread', 'rarfile')
ROUTE_REPORTS = {'collection_report.json', 'dbf_collection_report.json', 'escrow-report.json',
                 'industry-report.json', 'selection_report.json', 'FRG_maintenance_report.json',
                 '_manifest.json', 'forms.json'}
SUBJECT_METRICS = {
    'banking_forms': ('workbooks', 'index_error'),
    'cbr_originals': ('selected', 'collected', 'coverage'),
    'dbf_csv': ('encoding', 'selected_dbf_members', 'complete', 'publication_status'),
    'escrow_history': ('regions', 'periods', 'indicators', 'observations', 'sources',
                       'history_coverage', 'history_findings', 'indicators_not_observed'),
    'industry_apk': ('geography', 'series'),
    'kep2': ('issue', 'original_sha256', 'dataset_identity', 'observations', 'frequencies',
             'indicator_frequencies', 'value_statuses', 'qualification', 'findings'),
}


def _hash(stream):
    digest, size = sha256(), 0
    for chunk in iter(lambda: stream.read(1024 * 1024), b''):
        digest.update(chunk)
        size += len(chunk)
    return {'size': size, 'sha256': digest.hexdigest()}


def _path_info(path):
    with path.open('rb') as stream:
        return {'format': path.suffix.lower().lstrip('.') or None, **_hash(stream)}


def _corpus(case_file, bindings, *, allow_missing=False):
    inventory, paths = {}, {}
    for key, record in bindings.items():
        item = {'path': record} if isinstance(record, str) else record
        candidate = case_file.parent / item['path']
        if item.get('missing') is True:
            if not allow_missing or set(item) != {'path', 'missing'} or candidate.exists() or candidate.is_symlink():
                raise ValueError(f'Input {key} must name an absent offline source with no digest.')
            paths[key] = str(candidate.resolve())
            inventory[key] = {'missing': True}
            continue
        path = candidate.resolve(strict=True)
        paths[key] = str(path)
        if path.is_file():
            info = _path_info(path)
            if item.get('sha256', info['sha256']) != info['sha256']:
                raise ValueError(f'Input checksum mismatch for {key}.')
            inventory[key] = info
        elif path.is_dir() and 'sha256' not in item:
            inventory[key] = {file.relative_to(path).as_posix(): _path_info(file)
                              for file in sorted(path.rglob('*')) if file.is_file()}
        else:
            raise ValueError(f'Input {key} must name a regular file or a directory.')
    return paths, inventory


def _resolve(value, inputs):
    if isinstance(value, dict):
        if set(value) == {'$input'}:
            return inputs[value['$input']]
        return {key: _resolve(item, inputs) for key, item in value.items()}
    if isinstance(value, list):
        return [_resolve(item, inputs) for item in value]
    return value


def _profile_sizes(root):
    sizes = Counter()
    for path in root.rglob('*'):
        if not path.is_file():
            continue
        parts = path.relative_to(root).parts
        group = '/'.join(parts[:2]) if parts[0] == 'profile' else parts[0]
        sizes[group] += path.stat().st_size
    return dict(sizes)


def _harness_sources():
    root = Path(__file__).resolve().parent
    return {name: sha256((root / name).read_bytes()).hexdigest() for name in (
        'benchmark_analytical_routes.py', 'benchmark_progress.py', 'benchmark_state_evidence.py',
        'qualification_evidence.py', 'qualification_inventory.py')}


def _xlsx(stream):
    from openpyxl import load_workbook
    from openpyxl.worksheet.formula import ArrayFormula, DataTableFormula

    def cell_values(cell):
        value = cell.value
        if isinstance(value, (ArrayFormula, DataTableFormula)):
            value = {'kind': type(value).__name__, 'attributes': dict(value), 'text': getattr(value, 'text', None)}
        return value, cell.data_type, getattr(cell, 'number_format', None)

    result = {}
    for data_only, label in ((False, 'formulas_and_cells'), (True, 'cached_values')):
        stream.seek(0)
        book = load_workbook(stream, read_only=True, data_only=data_only)
        try:
            sheets = {}
            for sheet in book.worksheets:
                digest = sha256()
                for row in sheet.iter_rows():
                    values = [cell_values(cell) for cell in row]
                    digest.update(json.dumps(values, ensure_ascii=False, default=str).encode('utf-8') + b'\n')
                sheets[sheet.title] = digest.hexdigest()
            result.update(sheets=book.sheetnames)
            result[label] = sheets
        finally:
            book.close()
    return result


def _meaning(value):
    """Keep the subject and stable value identities from a route-owned report."""
    if isinstance(value, dict):
        if {'accepted_value_id', 'stream_id', 'value_identity'} <= value.keys():
            return {'value_identity': value['value_identity']}
        omitted = {'stream_id', 'run_id', 'action_run_id', 'acquisition_run_id', 'effect_id', 'delivery_id',
                   'diagnostic_id', 'publication_refs', 'decision_ids', 'next_cursor', 'entrance',
                   'reused', 'durable_reuse', 'elapsed_seconds', 'workbook_sha256', 'archive_sha256',
                   'member_inventory_reused', 'reused_member_inventories', 'reused_dbf_members', 'receipt_ids',
                   'attempt_id', 'physical_work_id', 'intent_id', 'cause_refs', 'evidence_ref'}
        if value.get('status') == 'processed':
            omitted.add('http_status')
        if 'included_issues' in value and 'origin' in value:
            omitted.add('sha256')  # Physical hash of the represented workbook is retained separately.
        normalized = {key: _meaning(item) for key, item in value.items() if key not in omitted}
        if 'cause_refs' in value:
            normalized['cause_count'] = len(value['cause_refs'] or ())
        if 'evidence_ref' in value:
            normalized['has_evidence'] = value['evidence_ref'] is not None
        return normalized
    if isinstance(value, list):
        return [_meaning(item) for item in value]
    return value


def _report_digest(stream):
    normalized = json.dumps(_meaning(json.load(stream)), sort_keys=True, ensure_ascii=False)
    return {'report_sha256': sha256(normalized.encode('utf-8')).hexdigest()}


def _product(path, *, originals_only):
    entry = _path_info(path)
    if path.suffix.casefold() == '.xlsx' and not originals_only:
        with path.open('rb') as stream:
            entry['comparison'] = _xlsx(stream)
    elif path.suffix.casefold() == '.zip':
        with ZipFile(path) as archive:
            members, physical = {}, {}
            for item in archive.infolist():
                if item.is_dir():
                    continue
                with archive.open(item) as raw:
                    physical[item.filename] = _hash(raw)
                    suffix = Path(item.filename).suffix.casefold()
                    original = item.filename.startswith(('sources/', '_original/'))
                    if suffix == '.xlsx' and not originals_only and not original:
                        with SpooledTemporaryFile(max_size=16 * 1024**2) as seekable:
                            raw.seek(0)
                            for chunk in iter(lambda: raw.read(1024 * 1024), b''):
                                seekable.write(chunk)
                            members[item.filename] = _xlsx(seekable)
                    elif Path(item.filename).name in ROUTE_REPORTS and not original:
                        raw.seek(0)
                        members[item.filename] = _report_digest(raw)
                    else:
                        members[item.filename] = physical[item.filename]
            entry.update(comparison={'names': list(physical), 'content': members}, member_bytes=physical)
    elif path.name in ROUTE_REPORTS:
        with path.open('rb') as stream:
            entry['comparison'] = _report_digest(stream)
    else:
        entry['comparison'] = entry['sha256']
    return entry


class _RecordedHttp:
    def __init__(self, resources):
        self.resources = resources
        self.counts = Counter()
        self.lock = Lock()

    def _response(self, request, sink=None):
        from stratbox.core.network.contracts import HttpResponse, HttpStreamResponse
        from stratbox.shared.identity import ByteIdentity

        resource = self.resources[request.url]
        headers = resource.get('headers', {})
        validators = {key.lower(): value for key, value in request.headers.items()}
        expected = {key.lower(): value for key, value in headers.items()}
        etag = validators.get('if-none-match')
        modified = validators.get('if-modified-since')
        matched = etag == expected.get('etag') if etag else modified and modified == expected.get('last-modified')
        status = 304 if matched and resource.get('status', 200) == 200 else resource.get('status', 200)
        path = None if status == 304 or 'body' not in resource else Path(resource['body'])
        body = path.read_bytes() if path is not None and sink is None else b''
        identity = ByteIdentity.of(body)
        if sink is not None and path is not None:
            digest, size = sha256(), 0
            with path.open('rb') as stream:
                for chunk in iter(lambda: stream.read(1024 * 1024), b''):
                    sink.write(chunk)
                    size += len(chunk)
                    digest.update(chunk)
            identity = ByteIdentity(digest.hexdigest(), size)
        parsed = urlsplit(request.url)
        response = HttpResponse(status, body if sink is None else b'', headers, datetime.now(timezone.utc),
            f'{parsed.scheme}://{parsed.netloc}', target_sha256=sha256(request.url.encode()).hexdigest(),
            wire_size=identity.size)
        with self.lock:
            self.counts[str(status)] += 1
            self.counts['body_bytes'] += identity.size
            self.counts['requests_with_validators'] += int(bool({'if-none-match', 'if-modified-since'} & validators.keys()))
        if sink is None:
            return response
        return HttpStreamResponse(response, identity)

    def exchange(self, request, **options):
        return self._response(request)

    def exchange_into(self, request, sink, **options):
        return self._response(request, sink)


def _environment(root, repository):
    packages = {}
    installed_revision = None
    for name in DEPENDENCIES:
        try:
            installed = distribution(name)
            packages[name] = installed.version
            if name == 'stratbox':
                provenance = json.loads(installed.read_text('direct_url.json') or '{}')
                installed_revision = provenance.get('vcs_info', {}).get('commit_id')
        except PackageNotFoundError:
            packages[name] = None
    ram_bytes = os.sysconf('SC_PHYS_PAGES') * os.sysconf('SC_PAGE_SIZE') if sys.platform == 'linux' else None
    cpu = platform.processor()
    if not cpu and Path('/proc/cpuinfo').is_file():
        cpu = next((line.split(':', 1)[1].strip() for line in Path('/proc/cpuinfo').read_text().splitlines()
                    if line.startswith('model name') and ':' in line), '')
    return {'python': sys.version, 'platform': platform.platform(), 'cpu': cpu or None,
            'cpu_count': os.cpu_count(), 'ram_bytes': ram_bytes, 'disk_total_bytes': disk_usage(root).total,
            'packages': packages, 'checkout_revision': git(repository, 'rev-parse', 'HEAD'),
            'source_sha256': source_digest(repository), 'installed_metadata_revision': installed_revision,
            'harness_sources': _harness_sources(),
            'number_threads': {key: os.getenv(key) for key in ('OPENBLAS_NUM_THREADS', 'OMP_NUM_THREADS')}}


def _instrumentation():
    from benchmark_state_evidence import Measurements
    from stratbox.core.execution.acceptance.engine import Acceptance
    from stratbox.core.execution.admission.reliance import InputRelianceAdmission
    from stratbox.core.execution.coordinator.engine import Coordinator
    from stratbox.core.execution.graph.engine import GraphEngine
    from stratbox.core.execution.runner.invocation import Runner
    from stratbox.core.execution.values.owned import OwnedValues
    from stratbox.core.storage.evidence.sqlite import SQLiteStateEvidence
    from stratbox.sdk import StrategyBox

    class RouteMeasurements(Measurements):
        def __enter__(self):
            super().__enter__()
            self.phase = 'route'
            for owner, methods in (
                (StrategyBox, ('prepare',)),
                (GraphEngine, ('ready',)),
                (Coordinator, ('_pending', '_available_work_claims')),
                (InputRelianceAdmission, ('prepare', 'recheck')),
                (OwnedValues, ('seal', 'descriptor', 'prepare_payload')),
                (Runner, ('prepare_inputs', 'invoke')),
                (Acceptance, ('prepare', 'publish')),
                (SQLiteStateEvidence, ('value', 'value_size', 'prepare_value', '_acceptance_transaction')),
            ):
                for method in methods:
                    self.wrap_method(owner, method, f'{owner.__name__}.{method}')
            return self

    return RouteMeasurements()


def _worker(spec):
    sys.path.insert(0, str(Path(spec['repository']) / 'src'))
    from stratbox import __version__
    from stratbox.core.execution.contracts import ExecutionSettings
    from stratbox.sdk.analytical import AnalyticalWorkspace
    from stratbox.sdk.profile import PersistentLimits

    profile, outputs = Path(spec['profile']), Path(spec['outputs'])
    profile_path = profile / spec['task']
    mode, options = spec['mode'], spec['options']
    if options.get('cleanup_mode', 'archive_only') != 'archive_only':
        raise ValueError('Benchmark directory inputs are read-only. Use archive_only.')
    http = _RecordedHttp(spec['http']) if spec.get('http') else None
    workspace_options = {'mode': mode, 'output_root': outputs, 'parallelism': spec.get('parallelism')}
    if 'settings' in spec:
        workspace_options['settings'] = ExecutionSettings(**spec['settings'])
    if 'limits' in spec:
        workspace_options['limits'] = PersistentLimits(**spec['limits'])
    if http is not None:
        workspace_options['providers'] = {'http': http}
    workspace = AnalyticalWorkspace(profile, **workspace_options)
    before = _profile_sizes(profile_path)
    with _instrumentation() if spec['instrument'] else nullcontext() as measurements:
        began, base_cpu = perf_counter(), process_time()
        result = workspace.run(spec['task'], **options)
        seconds, cpu_seconds = perf_counter() - began, process_time() - base_cpu
    manifest = result.manifest
    originals_only = spec['task'] in {'frank_rg', 'cbr_originals'}
    files, downloads = result.presentation()
    artifacts = {str(path.relative_to(result.output_dir)): _product(path, originals_only=originals_only)
                 for path in files}
    effect_fields = ('name', 'role', 'required', 'product_key', 'delivery', 'expected_members', 'diagnostic')
    effects = [_meaning({key: item[key] for key in effect_fields if key in item})
               for item in manifest['products']]
    if any(item['delivery'] == 'confirmed' and item['name'] not in artifacts for item in effects):
        raise ValueError('A confirmed delivery failed identity verification.')
    coverage, journal = manifest['coverage'], manifest['journal']
    metrics = {key: _meaning(manifest['metrics'][key]) for key in SUBJECT_METRICS.get(spec['task'], ())
               if key in manifest['metrics']}
    journal_records = journal['through'] - journal['after'] if {'through', 'after'} <= journal.keys() else None
    return {'manifest': str(result.manifest_path), 'task': manifest['task'], 'outcome': manifest['outcome'],
            'stratbox': __version__, 'instrumentation': measurements.report() if measurements is not None else None,
            'seconds': seconds, 'cpu_seconds': cpu_seconds, 'diagnostic_counts': journal.get('diagnostic_counts'),
            'journal_records': journal_records, 'effects': effects,
            'downloads': [str(path.relative_to(result.output_dir)) for path in downloads],
            'timing': manifest['timing'], 'parallelism': manifest['parallelism'], 'resources': manifest['resources'],
            'physical_work': manifest['physical_work'], 'coverage_groups': coverage['groups'], 'subject_metrics': metrics,
            'coverage_units': _meaning(coverage['units_by_group']), 'fulfillment': _meaning(coverage.get('fulfillment')),
            'recorded_http': dict(http.counts) if http is not None else None,
            'disk': {'profile_before': before, 'profile_after': _profile_sizes(profile_path),
                     'output': _profile_sizes(result.output_dir)}, 'products': artifacts,
            'failure': _meaning(manifest['failure'])}


def _input_files(inventory):
    files = {}
    for key, entry in inventory.items():
        if isinstance(entry.get('sha256'), str) or entry.get('missing') is True:
            files[key, ''] = entry
        else:
            files.update({(key, relative): info for relative, info in entry.items()})
    return files


def _variants(case_file, case, *, allow_live):
    variants = case.get('variants', {})
    if set(variants) - set(VARIANTS):
        raise ValueError(f'Use variants from {VARIANTS}.')
    configured = {}
    for name, changes in [('clean', {}), *variants.items()]:
        keys = set(changes) - {'inputs', 'options', 'mode', 'http'}
        if keys:
            raise ValueError(f'Unsupported overrides for {name}: {sorted(keys)}.')
        bindings = {**case['inputs'], **changes.get('inputs', {})}
        paths, inventory = _corpus(case_file, bindings, allow_missing=name == 'offline')
        options = {**case.get('options', {}), **changes.get('options', {})}
        raw = {**case, **changes, 'options': options,
               'mode': 'offline' if name == 'offline' else changes.get('mode', case.get('mode', 'offline'))}
        if raw['mode'] in {'update', 'refresh'} and not raw.get('http') and not allow_live:
            raise ValueError('Publisher network access requires --allow-live. Prefer recorded responses for comparisons.')
        prepared = {key: _resolve(raw[key], paths) for key in (
            'task', 'mode', 'parallelism', 'settings', 'limits', 'options', 'http') if key in raw}
        configured[name] = (prepared, inventory)
    clean, baseline = configured['clean']
    baseline_files = _input_files(baseline)
    for name, (spec, inventory) in configured.items():
        files = _input_files(inventory)
        differences = sum(baseline_files.get(key) != files.get(key) for key in baseline_files.keys() | files.keys())
        if name == 'one-revision' and (differences != 1 or baseline_files.keys() != files.keys()):
            raise ValueError('A one-revision variant must replace exactly one declared file at the same coordinate.')
        if name == 'one-option':
            before, after = clean['options'], spec['options']
            missing = object()
            changed = sum(before.get(key, missing) != after.get(key, missing) for key in before.keys() | after.keys())
            if differences or changed != 1:
                raise ValueError('A one-option variant must keep the corpus and change one route option.')
        if name == 'offline' and any(baseline_files.get(key) != entry and not (
                entry.get('missing') and key in baseline_files) for key, entry in files.items()):
            raise ValueError('An offline variant can only remove an input from the declared corpus.')
    return configured


def _sample(directory, spec, profile, timeout, *, repository, instrument):
    directory.mkdir()
    request, response = directory / 'request.json', directory / 'sample.json'
    atomic_json(request, {**spec, 'profile': str(profile), 'outputs': str(directory / 'output'),
                          'repository': str(repository), 'instrument': instrument})
    with (directory / 'worker.log').open('w', encoding='utf-8') as log:
        try:
            process = subprocess.run([sys.executable, str(Path(__file__).resolve()), '--worker', str(request),
                str(response)], stdout=log, stderr=subprocess.STDOUT, cwd=directory, timeout=timeout)
        except subprocess.TimeoutExpired:
            return {'failure': {'code': 'benchmark.timeout', 'timeout_seconds': timeout}, 'log': str(log.name)}
    if process.returncode:
        return {'failure': {'code': 'benchmark.worker_failed', 'exit_code': process.returncode}, 'log': str(log.name)}
    return json.loads(response.read_text('utf-8'))


def _match(baseline, sample):
    if 'products' not in baseline or 'products' not in sample:
        return None
    return {**{field: baseline[field] == sample[field] for field in (
        'outcome', 'coverage_groups', 'coverage_units', 'fulfillment', 'effects', 'downloads', 'failure',
        'subject_metrics')},
        'products': {name: entry['comparison'] for name, entry in baseline['products'].items()}
        == {name: entry['comparison'] for name, entry in sample['products'].items()}}


def _diff(baseline, sample):
    if 'products' not in baseline or 'products' not in sample:
        return None
    before, after = baseline['products'], sample['products']
    work = 'invocations_started'
    invocations = [row['physical_work']['service'].get(work) for row in (baseline, sample)]
    journal = [row['journal_records'] for row in (baseline, sample)]
    return {'components': [key for key, equal in _match(baseline, sample).items() if not equal],
            'added': sorted(after.keys() - before.keys()), 'removed': sorted(before.keys() - after.keys()),
            'changed': sorted(key for key in before.keys() & after.keys()
                              if before[key]['comparison'] != after[key]['comparison']),
            'journal_records_delta': journal[1] - journal[0] if None not in journal else None,
            'physical_invocations_delta': invocations[1] - invocations[0] if None not in invocations else None}


def _benchmark(case_file, output, *, samples, timeout, allow_live, repository=ROOT, instrument=False):
    source = case_file.read_bytes()
    case = json.loads(source)
    configurations = _variants(case_file, case, allow_live=allow_live)
    baseline, _ = configurations['clean']
    runs = output.with_name(output.name + '.runs')
    runs.mkdir(parents=True)
    report = {'schema': 'stratbox.analytical-benchmark/2', 'case_sha256': sha256(source).hexdigest(),
              'case': case, 'environment': _environment(runs, repository), 'measurements': [], 'warmup': None,
              'instrumented': instrument,
              'input_inventories': {name: inventory for name, (_, inventory) in configurations.items()},
              'sample_policy': 'comparison' if samples >= 3 else 'scale_check', 'status': 'running'}
    atomic_json(output, report)
    for number in range(samples + 1):
        directory = runs / f'sample-{number:03}'
        directory.mkdir()
        profile = directory / 'profile'
        sample_options = {'timeout': timeout, 'repository': repository, 'instrument': instrument}
        clean = _sample(directory / 'clean', baseline, profile, **sample_options)
        row = {'clean': clean}
        if 'manifest' in clean:
            repeated = _sample(directory / 'same-input', baseline, profile, **sample_options)
            repeated.update(matches_clean=_match(clean, repeated), difference=_diff(clean, repeated))
            row['same-input'] = repeated
        for name, (spec, _) in configurations.items():
            if name == 'clean':
                continue
            branch = directory / name
            branch.mkdir()
            seed = _sample(branch / 'seed', baseline, branch / 'profile', **sample_options)
            if 'manifest' not in seed:
                row[name] = {'seed_failure': seed}
                continue
            sample = _sample(branch / 'changed', spec, branch / 'profile', **sample_options)
            reference = (seed if name == 'offline' else
                         _sample(branch / 'changed-clean', spec, branch / 'changed-profile', **sample_options))
            if name != 'offline':
                sample['changed_clean'] = reference
            sample.update(matches_clean=_match(reference, sample), difference=_diff(reference, sample),
                          seed_manifest=seed['manifest'], changes_from_seed=_diff(seed, sample))
            row[name] = sample
        if number == 0:
            report['warmup'] = row
        else:
            report['measurements'].append(row)
        atomic_json(output, report)
    try:
        report['input_unchanged'] = (case_file.read_bytes() == source
            and _variants(case_file, case, allow_live=allow_live) == configurations)
    except (OSError, ValueError):
        report['input_unchanged'] = False
    groups = {name: [row.get(name, {}) for row in report['measurements']]
              for name in ('clean', 'same-input', *case.get('variants', {}))}
    report['summary'] = {}
    for name, rows in groups.items():
        outcomes = Counter()
        times = []
        for row in rows:
            sequence = row.get('outcome')
            if sequence is None:
                outcomes[row.get('failure', {}).get('code', 'benchmark.sample_unavailable')] += 1
                continue
            outcomes[f"{sequence['execution']}/{sequence['coverage']}"] += 1
            if sequence == {'execution': 'succeeded', 'coverage': 'complete'}:
                times.append(row['seconds'])
        report['summary'][name] = {'complete_samples': len(times), 'total_samples': samples, 'outcomes': dict(outcomes),
            'median_seconds': median(times) if times else None, 'range_seconds': [min(times), max(times)] if times else None}
    comparable = all(all((row.get('matches_clean') or {}).values())
                     and row.get('matches_clean') is not None
                     for name, rows in groups.items() if name != 'clean' for row in rows)
    report['source_unchanged'] = source_digest(repository) == report['environment']['source_sha256']
    report['harness_unchanged'] = _harness_sources() == report['environment']['harness_sources']
    report['comparison_verified'] = comparable
    reproducible = report['input_unchanged'] and report['source_unchanged'] and report['harness_unchanged']
    complete_coverage = all(item['complete_samples'] == samples for item in report['summary'].values())
    report['status'] = 'complete' if reproducible and comparable and complete_coverage else 'incomplete'
    atomic_json(output, report)
    return report


def main():
    if len(sys.argv) == 4 and sys.argv[1] == '--worker':
        atomic_json(Path(sys.argv[3]), _worker(json.loads(Path(sys.argv[2]).read_text('utf-8'))))
        return 0
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('case', type=Path)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--samples', type=int, default=3)
    parser.add_argument('--timeout', type=float, default=3600)
    parser.add_argument('--repository', type=Path, default=ROOT)
    parser.add_argument('--instrument', action='store_true', help='Measure internal calls in a separate series.')
    parser.add_argument('--allow-live', action='store_true', help='Permit an explicit live publisher case.')
    args = parser.parse_args()
    if args.samples < 1 or not isfinite(args.timeout) or args.timeout <= 0:
        parser.error('Use at least one sample and a finite positive timeout.')
    if args.output.exists():
        parser.error('Choose an unused output path.')
    repository = args.repository.resolve(strict=True)
    if not (repository / 'src' / 'stratbox').is_dir():
        parser.error('The repository must contain src/stratbox.')
    report = _benchmark(args.case.resolve(), args.output.resolve(), samples=args.samples,
                        timeout=args.timeout, allow_live=args.allow_live, repository=repository,
                        instrument=args.instrument)
    print(json.dumps({'status': report['status'], 'output': str(args.output), 'summary': report['summary']}))
    return 0 if report['status'] == 'complete' else 1


if __name__ == '__main__':
    raise SystemExit(main())
