"""Derive case-scoped evidence from unchanged native product benchmark reports.

This helper never executes benchmark work and never rewrites a native outcome.
A passed case requires every declared warmup and measured worker to complete.
Refused and timed-out cases remain incomplete, even when capture integrity holds.
"""
from __future__ import annotations

import argparse
from collections import Counter
from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path
import statistics


PARENT_FIELDS = frozenset({
    'exit_code', 'timeout_settlement_grace_seconds', 'sample_role', 'sample_index',
    'parent_elapsed_ms', 'command', 'sample_path', 'sample_sha256',
})
METRICS = (
    'end_to_end_ms', 'pipeline_ms', 'python_peak_bytes', 'rss_peak_bytes',
    'cpu_seconds', 'profile_physical_bytes', 'ledger_database_bytes',
    'ledger_wal_bytes', 'proof_object_bytes', 'file_stream_write_bytes',
    'verified_file_read_bytes',
)


def load(path):
    body = path.read_bytes()
    return json.loads(body), {'path': str(path), 'sha256': sha256(body).hexdigest(), 'bytes': len(body)}


def summary(values):
    return {'count': len(values), 'median': statistics.median(values),
            'min': min(values), 'max': max(values), 'values': values} if values else None


def parent_timeout_record(value, sample, case, variant, path):
    """Recognize the frozen controller's forced-timeout record, not a worker result."""
    if not (value.get('schema') is None and value.get('outcome') == 'timed_out'
            and value.get('exit_code') == sample.get('exit_code') == -9
            and value.get('timeout_settlement_grace_seconds') == 30
            and value.get('error', {}).get('timeout_seconds') == case['timeout']
            and type(value.get('parent_elapsed_ms')) in (int, float)
            and value['parent_elapsed_ms'] >= case['timeout'] * 1000):
        return False
    command = value.get('command')
    if not isinstance(command, list) or command != sample.get('command') or '--worker' not in command:
        return False
    try:
        return (json.loads(command[command.index('--fixture') + 1]) == case
                and command[command.index('--variant') + 1] == variant
                and Path(command[command.index('--output') + 1]).resolve() == path
                and value.get('sample_role') == sample['sample_role']
                and value.get('sample_index') == sample['sample_index'])
    except (ValueError, IndexError, TypeError):
        return False


def derive(matrix_path, freeze, freeze_artifact, baseline, baseline_artifact, output):
    matrix, matrix_artifact = load(matrix_path)
    if matrix.get('schema') != 'stratbox.product-benchmark/1':
        raise ValueError('The input is not a native product benchmark matrix.')
    if matrix.get('source_sha256') != freeze['source_sha256']:
        raise ValueError('The parent matrix does not match the selected source freeze.')
    keys = [(row['case']['name'], row['variant']) for row in matrix['cases']]
    if len(set(keys)) != len(keys):
        raise ValueError('The parent matrix repeats a case variant.')
    declared = set(keys)
    observed = {(row['case']['name'], row['variant']) for row in matrix['samples']}
    if observed != declared:
        raise ValueError('The parent case declarations and observed workers differ.')
    results = []
    for row in matrix['cases']:
        case, variant = row['case'], row['variant']
        samples = [sample for sample in matrix['samples']
                   if sample['case']['name'] == case['name'] and sample['variant'] == variant]
        issues, evidence_gaps, native_records, raw, worker_raw = [], [], [], [], []
        expected = ({('warmup', index) for index in range(case['warmups'])}
                    | {('measured', index) for index in range(case['samples'])})
        observed_indices = [(sample['sample_role'], sample['sample_index']) for sample in samples]
        if set(observed_indices) != expected or len(observed_indices) != len(expected):
            issues.append('The exact declared warmup/measured worker count or index set differs.')
        expected_source = matrix['variant_source_sha256'][variant]
        if variant == 'current' and expected_source != freeze['source_sha256']:
            issues.append('The declared current variant source differs from the selected freeze.')
        if variant == 'baseline' and not (
                baseline['source']['unchanged'] is True
                and baseline['source']['source_before_sha256']
                == baseline['source']['source_after_sha256'] == expected_source):
            issues.append('The declared baseline variant source differs from its independent captured inventory.')
        for sample in samples:
            path = (matrix_path.parent / sample['sample_path']).resolve()
            value, artifact = load(path)
            parent_timeout = parent_timeout_record(value, sample, case, variant, path)
            if artifact['sha256'] != sample['sample_sha256']:
                issues.append('Native sample hash mismatch: ' + str(path))
            if ({key: item for key, item in sample.items() if key not in PARENT_FIELDS}
                    != {key: item for key, item in value.items() if key not in PARENT_FIELDS}):
                issues.append('The parent and original native sample bodies differ: ' + str(path))
            if value.get('case') != case or value.get('variant') != variant:
                issues.append('The native case or variant differs: ' + str(path))
            if not parent_timeout and not (value.get('source_unchanged') is True
                    and value.get('source_before_sha256') == value.get('source_after_sha256') == expected_source):
                issues.append('The native executable source was not verified unchanged: ' + str(path))
            if not parent_timeout and value.get('harness_sources') != matrix['harness_sources']:
                issues.append('The native harness differs from the parent declaration: ' + str(path))
            if not parent_timeout and variant == 'current' and value.get('commit') != freeze['commit']:
                issues.append('The native target commit differs from the selected freeze: ' + str(path))
            if (not parent_timeout and variant == 'current' and freeze.get('build_identity') is not None
                    and value.get('build_identity') != freeze['build_identity']):
                issues.append('The native target build identity differs from the selected freeze: ' + str(path))
            if not parent_timeout and variant == 'baseline' and not (
                    value.get('commit') == baseline['source']['commit']
                    and value.get('build_identity') == baseline['source']['build']):
                issues.append('The native baseline commit/build differs from its independent captured inventory: ' + str(path))
            if value.get('outcome') == 'completed' and sample.get('exit_code') != 0:
                issues.append('A completed native sample has a nonzero worker exit code: ' + str(path))
            raw.append((sample, value))
            if parent_timeout:
                evidence_gaps.append({
                    'path': str(path), 'producer': 'parent_timeout_record',
                    'scope': 'Only controller source/harness guards, exact launch command, deadline, exit code and retained file hash are available.',
                    'unavailable': ['worker source-before/source-after/build confirmation',
                                    'phase timings', 'RSS and allocations', 'canonical state',
                                    'completed physical or scientific prefix'],
                })
            else:
                worker_raw.append((sample, value))
            native_records.append({**artifact, 'role': sample['sample_role'],
                'producer': 'parent_timeout_record' if parent_timeout else 'worker_report',
                'sample_index': sample['sample_index'], 'outcome': value.get('outcome'),
                'exit_code': sample.get('exit_code'), 'started_at': value.get('started_at'),
                'finished_at': value.get('finished_at'), 'build_identity': value.get('build_identity'),
                'source_before_sha256': value.get('source_before_sha256'),
                'source_after_sha256': value.get('source_after_sha256'),
                'refusal': value.get('refusal'), 'refusal_scope': value.get('refusal_scope'),
                'error': value.get('error'), 'guarantees': value.get('guarantees')})
        if matrix.get('source_unchanged') is not True:
            issues.append('The matrix source/harness changed during capture.')
        if matrix.get('sample_policy') == 'Development only':
            issues.append('The matrix is an explicitly development-only capture.')
        allocations = {native.get('allocation_tracking') for _, native in worker_raw}
        if worker_raw and len(allocations) != 1:
            issues.append('Allocation instrumentation differs within the case.')
        environments = {json.dumps(native.get('environment'), sort_keys=True) for _, native in worker_raw}
        builds = {native.get('build_identity') for _, native in worker_raw}
        if worker_raw and (len(environments) != 1 or len(builds) != 1):
            issues.append('The captured runtime environment or implementation build differs within the case.')
        for artifact in native_records:
            if sha256(Path(artifact['path']).read_bytes()).hexdigest() != artifact['sha256']:
                issues.append('A native sample changed during derivation: ' + artifact['path'])
        measured = [native for sample, native in raw if sample['sample_role'] == 'measured']
        complete = bool(raw) and all(native.get('outcome') == 'completed' for _, native in raw)
        interrupted = any(native.get('outcome') in {'timed_out', 'failed', 'not_started'} for _, native in raw)
        flags = [flag for flag in matrix['open_cost_flags'] if flag['case'] == case['name']]
        values_by_outcome = {}
        for outcome in sorted({native.get('outcome', 'missing') for native in measured}):
            selected = [native for native in measured if native.get('outcome') == outcome]
            values_by_outcome[outcome] = {
                metric: summary([native[metric] for native in selected
                    if type(native.get(metric)) in (int, float)]) for metric in METRICS}
        record = {
            'schema': 'stratbox.product-benchmark-case-evidence/1',
            'status': 'passed' if not issues and complete else 'incomplete',
            'capture_integrity_status': 'passed' if not issues else 'failed',
            'measurement_status': 'failed' if issues else 'incomplete' if evidence_gaps or interrupted else 'passed',
            'qualification_status': 'passed' if not issues and complete and not flags else 'incomplete',
            'derived_at': datetime.now(timezone.utc).isoformat(),
            'case': case, 'criterion': case['criterion'], 'variant': variant,
            'matrix_artifact': matrix_artifact, 'literal_matrix_status': matrix['status'],
            'freeze_artifact': freeze_artifact,
            'baseline_inventory_artifact': baseline_artifact if variant == 'baseline' else None,
            'source_sha256': expected_source, 'harness_sources': matrix['harness_sources'],
            'build_identity': next(iter(builds)) if len(builds) == 1 else None,
            'environment': json.loads(next(iter(environments))) if len(environments) == 1 else None,
            'actual_sample_counts': dict(Counter(sample['sample_role'] for sample in samples)),
            'native_outcomes_all_workers': dict(Counter(native.get('outcome') for _, native in raw)),
            'native_outcomes_measured': dict(Counter(native.get('outcome') for native in measured)),
            'native_samples': native_records, 'all_declared_workers_completed': complete,
            'allocation_tracking': next(iter(allocations)) if len(allocations) == 1 else None,
            'measured_metrics_by_literal_outcome': values_by_outcome,
            'open_cost_flags': flags, 'validation_issues': issues, 'evidence_gaps': evidence_gaps,
            'scope': [
                'Derived only from the referenced original native parent and worker reports.',
                'Native outcomes are retained literally; refusal and timeout are not positive completion.',
                'A parent-wide incomplete result does not replace a different case\'s observed result.',
                'Passing this case establishes only the workload and limits declared by this case.',
                'No release-owner cost decision, publisher certification or unmeasured scale is inferred.',
            ],
        }
        path = output / (matrix_path.stem + '.' + case['name'] + '.' + variant + '.json')
        with path.open('x') as stream:
            json.dump(record, stream, indent=2, sort_keys=True, allow_nan=False)
            stream.write('\n')
        results.append({'path': str(path), 'sha256': sha256(path.read_bytes()).hexdigest(),
            'case': case['name'], 'variant': variant, 'criterion': case['criterion'],
            'status': record['status'], 'measurement_status': record['measurement_status'],
            'capture_integrity_status': record['capture_integrity_status'],
            'native_outcomes': record['native_outcomes_measured']})
    if sha256(matrix_path.read_bytes()).hexdigest() != matrix_artifact['sha256']:
        raise ValueError('The native matrix changed during derivation.')
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--matrix', action='append', type=Path, required=True)
    parser.add_argument('--freeze', type=Path, required=True)
    parser.add_argument('--baseline-inventory', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--bindings', type=Path, required=True)
    args = parser.parse_args()
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=False)
    freeze, freeze_artifact = load(args.freeze.resolve())
    baseline, baseline_artifact = load(args.baseline_inventory.resolve())
    results, captures = [], []
    for matrix in args.matrix:
        matrix_path = matrix.resolve()
        derived = derive(matrix_path, freeze, freeze_artifact, baseline, baseline_artifact, output)
        results.extend(derived)
        parent, parent_artifact = load(matrix_path)
        case_documents = [load(Path(row['path']))[0] for row in derived]
        count = sum(sum(row['actual_sample_counts'].values()) for row in case_documents)
        expected_count = sum(row['case']['samples'] + row['case']['warmups'] for row in case_documents)
        valid = all(row['capture_integrity_status'] == 'passed' for row in derived) and count == expected_count
        qualification_complete = all(row['qualification_status'] == 'passed' for row in case_documents)
        capture = {
            'schema': 'stratbox.product-benchmark-capture-integrity/1',
            'status': 'passed' if valid else 'failed',
            'qualification_status': 'passed' if valid and qualification_complete else 'incomplete',
            'claim_scope': 'Native capture integrity only; no promotion of an attempted workload to completed.',
            'native_parent_artifact': parent_artifact,
            'literal_native_parent_status': parent['status'],
            'source_freeze_artifact': freeze_artifact,
            'source_sha256': parent['source_sha256'],
            'source_unchanged': parent['source_unchanged'],
            'harness_sources': parent['harness_sources'],
            'expected_workers': expected_count, 'observed_workers': count,
            'native_outcomes': dict(Counter(sample['outcome'] for sample in parent['samples'])),
            'case_evidence': derived,
            'all_original_native_hashes': [sample for row in case_documents for sample in row['native_samples']],
            'parent_timeout_evidence_gaps': [gap for row in case_documents for gap in row['evidence_gaps']],
            'native_open_cost_flags': parent['open_cost_flags'],
            'qualification_limits': [
                'Each original parent and worker outcome remains literal in its referenced native artifact.',
                'Passed integrity establishes the source/harness guards, exact requested count and original report hashes only.',
                'A parent timeout record provides no worker metrics, worker source-after confirmation or canonical-state proof.',
                'Refused, failed and timed-out scopes remain incomplete in their independent case evidence.',
                'External publisher inputs and unmeasured resource dimensions remain outside this capture.',
                'Open costs require separate release-owner decisions; no cost flag is waived here.',
            ],
        }
        capture_path = output / (matrix_path.stem + '.capture-integrity.json')
        with capture_path.open('x') as stream:
            json.dump(capture, stream, indent=2, sort_keys=True, allow_nan=False)
            stream.write('\n')
        captures.append({'proposed_role': matrix_path.stem,
            'path': str(capture_path), 'sha256': sha256(capture_path.read_bytes()).hexdigest(),
            'status': capture['status'], 'qualification_status': capture['qualification_status'],
            'claim_scope': capture['claim_scope']})
    index = {'schema': 'stratbox.product-benchmark-case-index/1',
        'status': 'passed' if all(row['status'] == 'passed' for row in results) else 'incomplete',
        'capture_integrity_status': 'passed' if all(row['capture_integrity_status'] == 'passed' for row in results) else 'failed',
        'measurement_status': ('failed' if any(row['measurement_status'] == 'failed' for row in results)
                               else 'incomplete' if any(row['measurement_status'] == 'incomplete' for row in results)
                               else 'passed'),
        'script_sha256': sha256(Path(__file__).read_bytes()).hexdigest(),
        'cases': results, 'capture_integrity': captures,
        'scope': 'Independent case reports preserve all native outcomes and their exact source and sample hashes.'}
    with (output/'index.json').open('x') as stream:
        json.dump(index, stream, indent=2, sort_keys=True)
        stream.write('\n')
    bindings = {
        'schema': 'stratbox.product-measurement-binding-proposals/1',
        'status': 'proposed',
        'source_freeze_artifact': freeze_artifact,
        'capture_integrity_role_proposals': captures,
        'case_scope_role_proposals': results,
        'scope': 'Proposed roles for the release coordinator to merge; no final traceability decision is edited.',
    }
    args.bindings.parent.mkdir(parents=True, exist_ok=True)
    with args.bindings.open('x') as stream:
        json.dump(bindings, stream, indent=2, sort_keys=True)
        stream.write('\n')
    print(json.dumps({key: value for key, value in index.items() if key != 'cases'}, sort_keys=True))
    return int(index['capture_integrity_status'] != 'passed')


if __name__ == '__main__':
    raise SystemExit(main())
