"""Measure finite AnalyticalWorkspace cases on declared, byte-verified corpora.

Case JSON fields are task, options, inputs and optional mode, parallelism,
settings, limits, http and variants. Inputs map keys to paths relative to the
case file, or {"path": ..., "sha256": ...} for files with a pinned digest.
Use {"$input": "key"} wherever a route option names a local file or directory.
An optional HTTP map keys recorded responses by URL, with body as an input
reference, status and headers. Offline is the default mode.

The built-in clean and same-input samples share one profile and use separate
processes. Variants named one-revision, one-option and offline override case
options or input bindings and each use a separately seeded persistent profile.
"""

from __future__ import annotations

import argparse
from collections import Counter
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
    from .qualification_inventory import git
else:
    from benchmark_progress import atomic_json
    from qualification_inventory import git


ROOT = Path(__file__).resolve().parents[1]
VARIANTS = ('one-revision', 'one-option', 'offline')
DEPENDENCIES = ('stratbox', 'requests', 'urllib3', 'numpy', 'pandas', 'openpyxl', 'XlsxWriter',
                'xlrd', 'olefile', 'dbfread', 'rarfile')


def _hash(stream):
    digest, size = sha256(), 0
    for chunk in iter(lambda: stream.read(1024 * 1024), b''):
        digest.update(chunk)
        size += len(chunk)
    return {'size': size, 'sha256': digest.hexdigest()}


def _path_info(path):
    with path.open('rb') as stream:
        return {'format': path.suffix.lower().lstrip('.') or None, **_hash(stream)}


def _corpus(case_file, bindings):
    inventory, paths = {}, {}
    for key, record in bindings.items():
        item = {'path': record} if isinstance(record, str) else record
        path = (case_file.parent / item['path']).resolve(strict=True)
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


def _xlsx(stream):
    from openpyxl import load_workbook

    book = load_workbook(stream, read_only=True, data_only=True)
    digest = sha256()
    try:
        for sheet in book:
            digest.update(json.dumps(sheet.title, ensure_ascii=False).encode('utf-8') + b'\n')
            for row in sheet.iter_rows():
                values = [(cell.value, cell.data_type, getattr(cell, 'number_format', None)) for cell in row]
                digest.update(json.dumps(values, ensure_ascii=False, default=str).encode('utf-8') + b'\n')
        return {'sheets': book.sheetnames, 'content_sha256': digest.hexdigest()}
    finally:
        book.close()


def _product(path, *, originals_only):
    entry = _path_info(path)
    if path.suffix.casefold() == '.xlsx':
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
                    if suffix not in {'.json', '.xlsx'} or item.filename.endswith('.preservation.json'):
                        members[item.filename] = physical[item.filename]
                    elif (suffix == '.xlsx' and not originals_only
                          and not item.filename.startswith(('sources/', '_original/'))):
                        with SpooledTemporaryFile(max_size=16 * 1024**2) as seekable:
                            raw.seek(0)
                            for chunk in iter(lambda: raw.read(1024 * 1024), b''):
                                seekable.write(chunk)
                            seekable.seek(0)
                            members[item.filename] = _xlsx(seekable)
                    elif suffix == '.xlsx':
                        members[item.filename] = physical[item.filename]
            entry.update(comparison={'names': list(physical), 'content': members}, member_bytes=physical,
                         report_members=[name for name in physical if name not in members])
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


def _environment(root):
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
    return {'python': sys.version, 'platform': platform.platform(), 'cpu': platform.processor(),
            'cpu_count': os.cpu_count(), 'ram_bytes': ram_bytes, 'disk_total_bytes': disk_usage(root).total,
            'packages': packages, 'checkout_revision': git(ROOT, 'rev-parse', 'HEAD'),
            'installed_source_revision': installed_revision}


def _worker(spec):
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
    before, base_cpu = _profile_sizes(profile_path), process_time()
    began = perf_counter()
    result = workspace.run(spec['task'], **options)
    seconds, cpu_seconds = perf_counter() - began, process_time() - base_cpu
    manifest = result.manifest
    originals_only = spec['task'] in {'frank_rg', 'cbr_originals'}
    artifacts = {str(path.relative_to(result.output_dir)): _product(path, originals_only=originals_only)
                 for path in result.downloads()}
    coverage, journal = manifest['coverage'], manifest['journal']
    return {'manifest': str(result.manifest_path), 'task': manifest['task'], 'outcome': manifest['outcome'],
            'seconds': seconds, 'cpu_seconds': cpu_seconds, 'diagnostic_counts': journal.get('diagnostic_counts'),
            'timing': manifest['timing'], 'parallelism': manifest['parallelism'], 'resources': manifest['resources'],
            'physical_work': manifest['physical_work'], 'coverage_groups': coverage['groups'],
            'coverage_units': {group: {key: value['status'] for key, value in units.items()}
                for group, units in coverage['units_by_group'].items()},
            'recorded_http': dict(http.counts) if http is not None else None,
            'disk': {'profile_before': before, 'profile_after': _profile_sizes(profile_path),
                     'output': _profile_sizes(result.output_dir)}, 'products': artifacts,
            'failure': manifest['failure']}


def _input_files(inventory):
    files = {}
    for key, entry in inventory.items():
        if isinstance(entry.get('sha256'), str):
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
        paths, inventory = _corpus(case_file, bindings)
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
            changed = sum(before.get(key) != after.get(key) for key in before.keys() | after.keys())
            if differences or changed != 1:
                raise ValueError('A one-option variant must keep the corpus and change one route option.')
    return configured


def _sample(directory, spec, profile, timeout):
    directory.mkdir()
    request, response = directory / 'request.json', directory / 'sample.json'
    atomic_json(request, {**spec, 'profile': str(profile), 'outputs': str(directory / 'output')})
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
    return {'outcome': baseline['outcome'] == sample['outcome'],
            'coverage': baseline['coverage_units'] == sample['coverage_units'],
            'products': {name: entry['comparison'] for name, entry in baseline['products'].items()}
            == {name: entry['comparison'] for name, entry in sample['products'].items()}}


def _benchmark(case_file, output, *, samples, timeout, allow_live):
    source = case_file.read_bytes()
    case = json.loads(source)
    configurations = _variants(case_file, case, allow_live=allow_live)
    baseline, _ = configurations['clean']
    runs = output.with_name(output.name + '.runs')
    runs.mkdir(parents=True)
    report = {'schema': 'stratbox.analytical-benchmark/1', 'case_sha256': sha256(source).hexdigest(),
              'case': case, 'environment': _environment(runs), 'measurements': [], 'warmup': None,
              'input_inventories': {name: inventory for name, (_, inventory) in configurations.items()},
              'sample_policy': 'comparison' if samples >= 3 else 'scale_check', 'status': 'running'}
    atomic_json(output, report)
    for number in range(samples + 1):
        directory = runs / f'sample-{number:03}'
        directory.mkdir()
        profile = directory / 'profile'
        clean = _sample(directory / 'clean', baseline, profile, timeout)
        row = {'clean': clean}
        if 'manifest' in clean:
            repeated = _sample(directory / 'same-input', baseline, profile, timeout)
            repeated['matches_clean'] = _match(clean, repeated)
            row['same-input'] = repeated
        for name, (spec, _) in configurations.items():
            if name == 'clean':
                continue
            branch = directory / name
            branch.mkdir()
            seed = _sample(branch / 'seed', baseline, branch / 'profile', timeout)
            if 'manifest' not in seed:
                row[name] = {'seed_failure': seed}
                continue
            sample = _sample(branch / 'changed', spec, branch / 'profile', timeout)
            sample.update(matches_clean=_match(seed, sample), seed_manifest=seed['manifest'])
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
        times = [row['seconds'] for row in rows if row.get('outcome') == {
            'execution': 'succeeded', 'coverage': 'complete'}]
        report['summary'][name] = {'complete_samples': len(times), 'total_samples': samples,
            'median_seconds': median(times) if times else None, 'range_seconds': [min(times), max(times)] if times else None}
    comparable = all(all((row.get('matches_clean') or {}).values())
                     and row.get('matches_clean') is not None
                     for name in ('same-input', 'offline') for row in groups.get(name, ()))
    report['comparison_verified'] = comparable
    report['status'] = 'complete' if report['input_unchanged'] and comparable and all(
        item['complete_samples'] == samples for item in report['summary'].values()) else 'incomplete'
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
    parser.add_argument('--allow-live', action='store_true', help='Permit an explicit live publisher case.')
    args = parser.parse_args()
    if args.samples < 1 or not isfinite(args.timeout) or args.timeout <= 0:
        parser.error('Use at least one sample and a finite positive timeout.')
    if args.output.exists():
        parser.error('Choose an unused output path.')
    report = _benchmark(args.case.resolve(), args.output.resolve(), samples=args.samples,
                        timeout=args.timeout, allow_live=args.allow_live)
    print(json.dumps({'status': report['status'], 'output': str(args.output), 'summary': report['summary']}))
    return 0 if report['status'] == 'complete' else 1


if __name__ == '__main__':
    raise SystemExit(main())
