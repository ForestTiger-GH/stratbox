"""Verify a whole-file harness repair without discarding native failure evidence.

The original complete run and every replacement remain immutable inputs. Only
explicitly changed complete test files can be replaced, after their full current
node sets pass. Unchanged-file failures, removed tests, unrelated harness edits
and any product-source drift reject the aggregate.
"""
from __future__ import annotations

import argparse
from collections import Counter
from copy import deepcopy
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import xml.etree.ElementTree as ET

if __package__:
    from .qualification_inventory import source_digest
    from .qualification_wave_ii_traceability import junit_cases
else:
    from qualification_inventory import source_digest
    from qualification_wave_ii_traceability import junit_cases


def working_files(repository, folder):
    return {path.relative_to(repository).as_posix(): path.read_bytes()
        for path in sorted((repository / folder).rglob('*'))
        if path.is_file() and '__pycache__' not in path.parts}


def test_files(repository):
    return working_files(repository, 'tests')


def harness_digest(files):
    """The exact tests-only digest used by the native complete-run wrapper."""
    digest = sha256()
    for path, content in sorted(files.items()):
        digest.update(path.encode())
        digest.update(content)
    return digest.hexdigest()


def git_files(repository, commit, folder):
    if not isinstance(commit, str) or re.fullmatch(r'(?:[0-9a-f]{40}|[0-9a-f]{64})', commit) is None:
        raise ValueError('The baseline must be an exact Git commit identity.')
    command = ['git', 'ls-tree', '-r', '-z', '--full-tree', commit, '--', folder]
    entries = subprocess.check_output(command, cwd=repository).split(b'\0')
    selected = []
    for entry in entries:
        if not entry:
            continue
        metadata, raw_path = entry.split(b'\t', 1)
        mode, kind, identity = metadata.decode().split()
        path = raw_path.decode('utf-8')
        if '__pycache__' in Path(path).parts:
            continue
        if kind != 'blob' or mode not in {'100644', '100755'}:
            raise ValueError('The baseline contains an unsupported test-file carrier.')
        selected.append((path, identity))
    if not selected:
        return {}
    native = subprocess.check_output(['git', 'cat-file', '--batch'], cwd=repository,
        input=''.join(identity + '\n' for _, identity in selected).encode())
    files, offset = {}, 0
    for path, identity in selected:
        boundary = native.index(b'\n', offset)
        actual, kind, size = native[offset:boundary].decode().split()
        size = int(size)
        offset = boundary + 1
        if actual != identity or kind != 'blob' or native[offset + size:offset + size + 1] != b'\n':
            raise ValueError('Git did not return the exact complete baseline test carrier.')
        files[path] = native[offset:offset + size]
        offset += size + 1
    if offset != len(native):
        raise ValueError('Unexpected trailing baseline test-file bytes.')
    return files


def git_test_files(repository, commit):
    files = git_files(repository, commit, 'tests')
    if not files:
        raise ValueError('The baseline commit has no complete test harness.')
    return files


def _hashes(files):
    return {path: sha256(content).hexdigest() for path, content in sorted(files.items())}


def _file(node):
    return node.split('::', 1)[0]


def read_run(path, source):
    path = path.resolve()
    report = json.loads(path.read_text(encoding='utf-8'))
    if (report.get('source_before_sha256') != source or report.get('source_after_sha256') != source
            or report.get('source_unchanged') is not True):
        raise ValueError('A native test run belongs to another or changed product source.')
    junit = (path.parent / report['junit_path']).resolve()
    if not junit.is_relative_to(path.parent) or sha256(junit.read_bytes()).hexdigest() != report['junit_sha256']:
        raise ValueError('The original native JUnit report is unavailable or changed.')
    cases = junit_cases(junit)
    collected = report.get('collected_nodes', ())
    if len(set(collected)) != len(collected) or set(collected) != set(cases):
        raise ValueError('A native test run has incomplete or duplicate collected-node coverage.')
    elements = list(ET.parse(junit).getroot().iter('testcase'))
    bodies = {key: deepcopy(body) for key, body in zip(cases, elements, strict=True)}
    return report, cases, bodies, {'path': str(path), 'sha256': sha256(path.read_bytes()).hexdigest(),
        'junit_path': str(junit), 'junit_sha256': report['junit_sha256']}


def collect_current(repository, interpreter, output):
    """Independently collect all current nodes with source and harness guards."""
    before_source, before_harness = source_digest(repository), harness_digest(test_files(repository))
    before_examples = _hashes(working_files(repository, 'examples'))
    command = [str(interpreter), '-m', 'pytest', '--collect-only', '-q', '-p', 'no:cacheprovider']
    environment = dict(os.environ, PYTHONPATH=str(repository / 'src'), PYTEST_ADDOPTS='')
    with output.open('w', encoding='utf-8') as stream:
        process = subprocess.run(command, cwd=repository, env=environment,
            stdout=stream, stderr=subprocess.STDOUT)
    nodes = tuple(line.strip() for line in output.read_text(encoding='utf-8').splitlines()
        if line.startswith('tests/') and '::' in line)
    if (process.returncode or not nodes or len(set(nodes)) != len(nodes)
            or before_source != source_digest(repository)
            or before_harness != harness_digest(test_files(repository))
            or before_examples != _hashes(working_files(repository, 'examples'))):
        raise ValueError('Independent current collection failed, duplicated nodes or changed its source/harness.')
    return {'path': str(output), 'sha256': sha256(output.read_bytes()).hexdigest(),
        'command': command, 'nodes': nodes, 'source_sha256': before_source,
        'harness_sha256': before_harness, 'example_files_sha256': before_examples}


def merge(repository, *, base_run, base_commit, replacements, collection, junit_output):
    """Verify provenance and create an explicitly derived JUnit aggregate."""
    repository, junit_output = repository.resolve(), junit_output.resolve()
    source = source_digest(repository)
    original, current = git_test_files(repository, base_commit), test_files(repository)
    old_hashes, new_hashes = _hashes(original), _hashes(current)
    old_examples = _hashes(git_files(repository, base_commit, 'examples'))
    new_examples = _hashes(working_files(repository, 'examples'))
    old_harness, new_harness = harness_digest(original), harness_digest(current)
    changed = {path for path in set(original) | set(current) if old_hashes.get(path) != new_hashes.get(path)}
    scopes = [path for item in replacements for path in item['files']]
    if not scopes or len(set(scopes)) != len(scopes) or not changed <= set(scopes):
        raise ValueError('Current test changes differ from the explicit complete replacement files.')
    if any(not path.startswith('tests/') or not path.endswith('.py') or path not in current for path in scopes):
        raise ValueError('A replacement must name an existing complete Python test file.')
    if (collection.get('source_sha256') != source or collection.get('harness_sha256') != new_harness
            or collection.get('example_files_sha256') != new_examples
            or sha256(Path(collection['path']).read_bytes()).hexdigest() != collection['sha256']):
        raise ValueError('Independent current collection is stale or changed.')
    current_nodes = tuple(collection['nodes'])
    raw_nodes = tuple(line.strip() for line in Path(collection['path']).read_text(encoding='utf-8').splitlines()
        if line.startswith('tests/') and '::' in line)
    if len(set(current_nodes)) != len(current_nodes) or raw_nodes != current_nodes:
        raise ValueError('Current collection repeats exact test nodes.')
    base, base_cases, base_bodies, base_native = read_run(Path(base_run), source)
    if (base.get('harness_before_sha256') != old_harness
            or base.get('harness_after_sha256') != old_harness or base.get('harness_unchanged') is not True):
        raise ValueError('The original full run does not match the exact committed baseline harness.')
    failures = any(case['outcome'] in {'failed', 'error'} for case in base_cases.values())
    if base.get('exit_code') not in {0, 1} or bool(base.get('exit_code')) != failures:
        raise ValueError('The original run has an unexplained non-test process failure.')
    if any(case['outcome'] in {'failed', 'error'} and _file(node) not in scopes
            for node, case in base_cases.items()):
        raise ValueError('An original failure outside the explicit whole-file rerun scopes remains unresolved.')
    cases = {node: case for node, case in base_cases.items() if _file(node) not in scopes}
    bodies = {node: body for node, body in base_bodies.items() if _file(node) not in scopes}
    native_runs = []
    for item in replacements:
        run, selected, raw, native = read_run(Path(item['run_path']), source)
        selected_files = set(item['files'])
        expected = {node for node in current_nodes if _file(node) in selected_files}
        if (set(selected) != expected or not expected
                or not {node for node in base_cases if _file(node) in selected_files} <= set(selected)):
            raise ValueError('A whole-file rerun omitted current nodes or removed original assertions.')
        if any(case['outcome'] != 'passed' and base_cases.get(node, {}).get('outcome') != 'skipped'
                for node, case in selected.items()):
            raise ValueError('An original positive/failure or new required assertion was replaced by a skip.')
        if (run.get('exit_code') != 0 or run.get('status') != 'passed'
                or any(case['outcome'] not in {'passed', 'skipped'} for case in selected.values())
                or run.get('harness_before_sha256') != new_harness
                or run.get('harness_after_sha256') != new_harness or run.get('harness_unchanged') is not True):
            raise ValueError('A replacement run failed or changed the final harness.')
        for name in ('test_files_before_sha256', 'test_files_after_sha256'):
            if run.get(name) != {path: new_hashes[path] for path in sorted(selected_files)}:
                raise ValueError('A replacement native receipt does not bind each exact current whole test file.')
        if (run.get('example_files_before_sha256') != new_examples
                or run.get('example_files_after_sha256') != new_examples):
            raise ValueError('A replacement run does not bind the unchanged current example programs.')
        cases.update(selected)
        bodies.update(raw)
        native_runs.append({**native, 'files': sorted(selected_files),
            'file_changes': [{'path': path, 'before_sha256': old_hashes.get(path),
                'after_sha256': new_hashes[path]} for path in sorted(selected_files)]})
    if set(cases) != set(current_nodes) or not set(base_cases) <= set(cases):
        raise ValueError('The derived suite does not cover every current and retained original node.')
    raw_inputs = {Path(base_native['path']), Path(base_native['junit_path']),
        *(Path(item[key]) for item in native_runs for key in ('path', 'junit_path'))}
    if junit_output in raw_inputs:
        raise ValueError('Derived output must never overwrite a raw native receipt.')
    if (source_digest(repository) != source or harness_digest(test_files(repository)) != new_harness
            or _hashes(working_files(repository, 'examples')) != new_examples):
        raise ValueError('Product source or test harness changed during verification.')
    counts = dict(Counter(case['outcome'] for case in cases.values()))
    suite = ET.Element('testsuite', name='wave-vi-verified-file-scope-aggregate',
        tests=str(len(cases)), failures=str(counts.get('failed', 0)),
        errors=str(counts.get('error', 0)), skipped=str(counts.get('skipped', 0)),
        time=str(sum(case['seconds'] for case in cases.values())))
    for node in sorted(bodies):
        suite.append(bodies[node])
    envelope = ET.Element('testsuites')
    envelope.append(suite)
    junit_output.parent.mkdir(parents=True, exist_ok=True)
    ET.ElementTree(envelope).write(junit_output, encoding='utf-8', xml_declaration=True)
    return {'schema': 'stratbox.wave-vi-file-scope-regression/1', 'status': 'passed',
        'source_before_sha256': source, 'source_after_sha256': source, 'source_unchanged': True,
        'harness_before_sha256': new_harness, 'harness_after_sha256': new_harness, 'harness_unchanged': True,
        'base_commit': base_commit, 'base_native': base_native, 'replacement_native': native_runs,
        'base_harness_sha256': old_harness, 'current_harness_sha256': new_harness,
        'base_test_files_sha256': old_hashes, 'current_test_files_sha256': new_hashes,
        'base_example_files_sha256': old_examples, 'current_example_files_sha256': new_examples,
        'explicit_complete_rerun_files': sorted(scopes),
        'changed_test_files': sorted(changed),
        'changed_example_files': sorted(path for path in set(old_examples) | set(new_examples)
            if old_examples.get(path) != new_examples.get(path)),
        'collection': collection, 'collected_nodes': sorted(cases), 'counts': counts,
        'junit_path': junit_output.name, 'junit_sha256': sha256(junit_output.read_bytes()).hexdigest(),
        'evidence_role': 'Derived aggregate; the raw failed full run and every complete-file rerun remain preserved.',
        'limitations': ['This verifies an explicit harness-only whole-file repair with unchanged product source.',
            'It does not erase the native failure or promote publisher and operational qualification.']}


def verify_merge_report(repository, report_path):
    """Rebuild the proof from native reports before adopting a derived JUnit."""
    from tempfile import TemporaryDirectory
    report_path = Path(report_path).resolve()
    report = json.loads(report_path.read_text(encoding='utf-8'))
    original = (report_path.parent / report['junit_path']).resolve()
    if (not original.is_relative_to(report_path.parent)
            or sha256(original.read_bytes()).hexdigest() != report['junit_sha256']):
        raise ValueError('The derived JUnit changed after verification.')
    replacements = [{'run_path': Path(item['path']), 'files': item['files']}
        for item in report['replacement_native']]
    with TemporaryDirectory(prefix='stratbox-verify-test-merge-') as name:
        rebuilt = merge(Path(repository), base_run=Path(report['base_native']['path']),
            base_commit=report['base_commit'], replacements=replacements,
            collection=report['collection'], junit_output=Path(name) / original.name)
    if rebuilt != report:
        raise ValueError('The derived suite does not match its independently rebuilt native proof.')
    return report


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repository', type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument('--base-run', type=Path, required=True)
    parser.add_argument('--base-commit', required=True)
    parser.add_argument('--replacement', action='append', required=True,
        help='Native run receipt path=complete test file[,complete test file].')
    parser.add_argument('--python', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--junit-output', type=Path, required=True)
    args = parser.parse_args(argv)
    replacements = []
    for item in args.replacement:
        path, files = item.split('=', 1)
        replacements.append({'run_path': Path(path), 'files': files.split(',')})
    native_paths = set()
    for path in (args.base_run, *(item['run_path'] for item in replacements)):
        path = path.resolve()
        native_paths.add(path)
        native_paths.add((path.parent / json.loads(path.read_text())['junit_path']).resolve())
    collection_path = args.output.with_name(args.output.stem + '.collection.txt').resolve()
    if {args.output.resolve(), args.junit_output.resolve(), collection_path} & native_paths:
        raise ValueError('Derived artifacts must never overwrite any raw native test receipt.')
    args.output.parent.mkdir(parents=True, exist_ok=True)
    collection = collect_current(args.repository.resolve(), args.python,
        collection_path)
    report = merge(args.repository, base_run=args.base_run, base_commit=args.base_commit,
        replacements=replacements, collection=collection, junit_output=args.junit_output)
    args.output.write_text(json.dumps(report, indent=2, sort_keys=True) + '\n', encoding='utf-8')
    print(json.dumps({key: report[key] for key in ('status', 'source_unchanged', 'counts')}))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
