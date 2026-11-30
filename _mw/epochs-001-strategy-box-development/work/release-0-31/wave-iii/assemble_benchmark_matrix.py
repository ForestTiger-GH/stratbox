"""Assemble unchanged paired captures and identify measured review thresholds."""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from dataclasses import asdict
from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path
import statistics
import sys

ROOT = Path(__file__).resolve().parents[5]
sys.path.insert(0, str(ROOT))
from scripts.benchmark_state_evidence import Case, _percentile, _summary, cases


def distribution(values):
    return {'p50': statistics.median(values), 'p95': _percentile(values, .95),
        'minimum': min(values), 'maximum': max(values)}


def read(path):
    content = path.read_bytes()
    return json.loads(content), {'name': path.name, 'sha256': sha256(content).hexdigest(),
        'bytes': len(content)}


def assemble(baseline_path, array_path, target_path, attempts, output):
    if output.exists():
        raise FileExistsError(output)
    baseline, baseline_source = read(baseline_path)
    array, array_source = read(array_path)
    target, target_source = read(target_path)
    expected = {case.name: case for case in cases()}
    selected = [sample for sample in baseline['samples']
        if sample['fixture']['name'] in expected]
    assert len(selected) == 66, 'The ordinary baseline must contain eleven complete six-sample cases'
    assert len(array['samples']) == 1 and array['status'] == 'passed'
    assert array['variants']['baseline'] == baseline['variants']['baseline']
    assert target['status'] == 'passed' and len(target['samples']) == 67
    samples = selected + array['samples'] + target['samples']
    assert len(samples) == 134
    variants = {**baseline['variants'], **target['variants']}
    assert set(variants) == {'baseline', 'target'}
    assert all(report['source_trees_unchanged'] for report in (baseline, array, target))
    grouped = defaultdict(list)
    seen = set()
    for sample in samples:
        fixture = Case(**sample['fixture'])
        assert fixture == expected[fixture.name], fixture
        identity = (sample['variant'], fixture.name, sample['sample_role'], sample['sample_index'])
        assert identity not in seen, identity
        seen.add(identity)
        assert sample['executable_tree_sha256'] == variants[sample['variant']]['executable_tree_sha256']
        assert sample['outcome'] in ({'passed'} if sample['variant'] == 'target' else {'passed', 'refused'})
        assert sample['allocation_tracking'] is True
        config = sample['configuration']
        assert config['journal']['max_record_bytes'] == 16384
        assert config['source_state']['max_record_bytes'] == 4096
        assert config['execution'] == {
            'max_workers': 1, 'max_retained_bytes': 1073741824,
            'max_plan_bytes': 1073741824, 'max_admitted_plan_bytes': 1073741824}
        grouped[(fixture.name, sample['variant'])].append(sample)
    parity = []
    for name, fixture in expected.items():
        pair = []
        for variant in ('baseline', 'target'):
            values = grouped[(name, variant)]
            roles = Counter(sample['sample_role'] for sample in values)
            assert roles['warmup'] == fixture.warmups
            assert roles['measured'] == fixture.repetitions
            assert len(values) == fixture.warmups + fixture.repetitions
            pair.extend(values)
        for key in ('value_identity', 'source_use_sequence_identity', 'scientific_input'):
            representations = {json.dumps(sample[key], sort_keys=True) for sample in pair}
            assert len(representations) == 1, (name, key)
        parity.append({'case': name, 'exact_values_coverage_and_source_sequence_equal': True,
            'measured_samples_per_variant': fixture.repetitions,
            'warmups_per_variant': fixture.warmups})
    summary, comparisons = _summary(samples)
    indexed = {(row['case'], row['variant']): row for row in summary}
    for key, values in grouped.items():
        measured = [sample for sample in values if sample['sample_role'] == 'measured']
        row = indexed[key]
        row['peak_python_allocation_bytes'] = distribution(
            [sample['python_allocation']['peak_bytes'] for sample in measured])
        row['cpu_total_ms'] = distribution(
            [sum(sample['cpu_ms'].values()) for sample in measured])
        labels = {label for sample in measured for phase in ('invocation', 'projection')
            for label in sample['instrumentation']['counts_by_phase'].get(phase, {})}
        row['pipeline_call_counts'] = {label: distribution([
            sum(sample['instrumentation']['counts_by_phase'].get(phase, {}).get(label, 0)
                for phase in ('invocation', 'projection')) for sample in measured])
            for label in sorted(labels)}
    review = []
    for comparison in comparisons:
        name = comparison['case']
        baseline_row = indexed[(name, 'baseline')]
        target_row = indexed[(name, 'target')]
        comparison['repeated_timing_samples'] = min(baseline_row['samples'], target_row['samples']) >= 5
        if not comparison['relative_timing_comparable']:
            continue
        allocation_ratio = (target_row['peak_python_allocation_bytes']['p50'] /
            baseline_row['peak_python_allocation_bytes']['p50'])
        comparison['target_to_baseline_median_peak_allocation_ratio'] = allocation_ratio
        comparison['investigate_allocation_over_15_percent'] = allocation_ratio > 1.15
        comparison['absolute_median_core_pipeline_change_ms'] = (
            target_row['core_pipeline_wall_ms']['p50'] - baseline_row['core_pipeline_wall_ms']['p50'])
        comparison['absolute_median_peak_allocation_change_bytes'] = (
            target_row['peak_python_allocation_bytes']['p50'] - baseline_row['peak_python_allocation_bytes']['p50'])
        if comparison['investigate_over_15_percent'] or allocation_ratio > 1.15:
            review.append({'case': name, 'status': 'requires_explained_review',
                'timing_threshold_crossed': comparison['investigate_over_15_percent'],
                'allocation_threshold_crossed': allocation_ratio > 1.15,
                'single_sample_limit': not comparison['repeated_timing_samples']})
    refused_attempts = []
    for path in attempts:
        report, source = read(path)
        values = [sample for sample in report['samples']
            if sample['fixture']['observations'] == 1000000
            and Case(**sample['fixture']).carrier == 'source_dataset']
        assert values, path
        refused_attempts.append({'source': source, 'original_status': report['status'],
            'unchanged_original_samples': values,
            'interpretation': 'The million mapping-row carrier exceeded the unchanged finite plan or copy-object budget. This route remains a retained refusal, separate from the numeric-array route.'})
    report = {
        'schema': 'stratbox.state-evidence-matrix/1',
        'qualification': 'full_paired_matrix', 'status': 'passed',
        'created_at': datetime.now(timezone.utc).isoformat(),
        'variants': variants, 'source_trees_unchanged': True,
        'source_reports': [baseline_source, array_source, target_source],
        'fixtures': [asdict(case) for case in expected.values()],
        'sample_counts': dict(Counter(sample['sample_role'] for sample in samples)),
        'scientific_parity': parity, 'summary': summary, 'comparisons': comparisons,
        'regression_review_required': review,
        'retained_mapping_row_attempts': refused_attempts,
        'measurement_notes': [
            'Every ordinary case has one retained warmup and five measured fresh subprocesses per variant.',
            'The actual million-row numeric case has one measured subprocess per variant and is not a stable speedup claim.',
            'Allocation tracking, function counters and SQLite trace callbacks use the same harness for paired fixtures.',
            'The host also performed local qualification; raw timestamps and counters permit inspection of overlap. These are instrumented shared-host measurements, not an isolated production SLA.',
            'Only successful scientifically identical pairs receive speed and memory ratios. Baseline refusals never count as speedups.',
            'The target additionally persists and rereads canonical payloads and validates their full evidence closure; the proof/read phase is shown separately from invocation plus projection.',
            'The 15 percent time/allocation threshold requires explained review; it does not permit evidence loss or automatically disqualify an architectural durability cost.',
            'Original failed/refused mapping-row million-observation captures remain unchanged and separate; fixed numeric-array parity establishes only that admitted carrier route.',
        ],
        'samples': samples,
    }
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open('x') as stream:
        json.dump(report, stream, indent=2, sort_keys=True)
        stream.write('\n')
    print(json.dumps({'output': str(output), 'samples': len(samples),
        'comparisons': len(comparisons), 'review_required': review}))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--baseline', type=Path, required=True)
    parser.add_argument('--baseline-array', type=Path, required=True)
    parser.add_argument('--target', type=Path, required=True)
    parser.add_argument('--refused-attempt', type=Path, action='append', default=[])
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    assemble(args.baseline, args.baseline_array, args.target, args.refused_attempt, args.output)
