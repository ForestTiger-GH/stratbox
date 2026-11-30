"""Read immutable matrix samples and retain a transparent regression comparison."""
import argparse
from collections import Counter, defaultdict
from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path
import statistics


def percentile(values, q):
    values = sorted(values)
    position = (len(values) - 1) * q
    lower = int(position)
    return values[lower] + (values[min(lower + 1, len(values) - 1)] - values[lower]) * (position - lower)


def distribution(values):
    values = list(values)
    return {'p50': statistics.median(values), 'p95': percentile(values, .95),
        'minimum': min(values), 'maximum': max(values), 'samples': values,
        'sample_cv': statistics.stdev(values) / statistics.mean(values) if len(values) > 1 and statistics.mean(values) else None}


def summary(samples):
    phases = sorted(set().union(*(sample.get('phase_ms', {}) for sample in samples)))
    all_counts = [sample['instrumentation']['counts_by_phase'] for sample in samples]
    counters = {}
    for phase in sorted(set().union(*all_counts)):
        counters[phase] = {}
        for key in sorted(set().union(*(counts.get(phase, {}) for counts in all_counts))):
            values = [counts.get(phase, {}).get(key, 0) for counts in all_counts]
            counters[phase][key] = {'p50': statistics.median(values), 'minimum': min(values), 'maximum': max(values)}
    times = [sample['instrumentation']['cumulative_call_ms_by_phase'] for sample in samples]
    call_times = {}
    for phase in sorted(set().union(*times)):
        call_times[phase] = {key: statistics.median(value.get(phase, {}).get(key, 0) for value in times)
            for key in sorted(set().union(*(value.get(phase, {}) for value in times)))}
    metrics = {
        'core_pipeline_wall_ms': lambda value: value['core_pipeline_wall_ms'],
        'elapsed_wall_ms': lambda value: value['elapsed_wall_ms'],
        'cpu_total_ms': lambda value: sum(value['cpu_ms'].values()),
        'peak_python_allocation_bytes': lambda value: value['python_allocation']['peak_bytes'],
        'peak_rss_bytes': lambda value: value['peak_rss_bytes'],
        'tracer_memory_bytes': lambda value: value['python_allocation']['tracer_memory_bytes'],
        'whole_harness_cpu_to_wall_ratio': lambda value: sum(value['cpu_ms'].values()) / value['elapsed_wall_ms'],
        'total_physical_bytes': lambda value: value['storage_after']['total_physical_bytes'],
        'physical_growth_bytes': lambda value: value['storage_after']['total_physical_bytes'] - value['storage_before']['total_physical_bytes'],
    }
    return {'count': len(samples), 'outcomes': dict(Counter(value['outcome'] for value in samples)),
        'started_at_min': min(value['started_at'] for value in samples),
        'started_at_max': max(value['started_at'] for value in samples),
        'metrics': {key: distribution(function(value) for value in samples) for key, function in metrics.items()},
        'phase_ms': {phase: distribution(value['phase_ms'][phase] for value in samples if phase in value['phase_ms']) for phase in phases},
        'counters_by_phase': counters, 'counter_sets_identical_across_samples': all(counts == all_counts[0] for counts in all_counts),
        'cumulative_call_ms_by_phase_p50': call_times,
        'query_p50': {key: statistics.median(value['query'][key] for value in samples)
            for key in ('one_source_p50_ms', 'one_source_p95_ms', 'all_links_p50_ms')
            if all(key in value.get('query', {}) for value in samples)},
        'worker_p50': {key: statistics.median(value['worker'][key] for value in samples)
            for key in ('milliseconds', 'admission_to_worker_ms')
            if all(isinstance(value.get('worker', {}).get(key), (int, float)) for value in samples)},
        'io_p50': {key: statistics.median(value['io'][key] for value in samples) for key in samples[0]['io']},
        'configuration': samples[0]['configuration'],
        'journal_records': samples[0].get('journal_records'),
        'storage_after_first_sample': samples[0]['storage_after'],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--baseline', action='append', type=Path, required=True)
    parser.add_argument('--target-directory', type=Path, required=True)
    parser.add_argument('--paired-matrix', type=Path)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--stage', choices=('provisional', 'complete'), default='provisional')
    args = parser.parse_args()
    inputs, samples = [], []

    def read(path):
        raw = path.read_bytes()
        value = json.loads(raw)
        inputs.append({'path': str(path.resolve()), 'sha256': sha256(raw).hexdigest(), 'bytes': len(raw)})
        return value

    for path in args.baseline:
        report = read(path)
        samples.extend(report.get('samples', [report]))
    target_declaration = read(args.target_directory / 'matrix.json')
    selected_names = {fixture['name'] for fixture in target_declaration['fixtures']}
    paired = read(args.paired_matrix) if args.paired_matrix else None
    for path in sorted(args.target_directory.glob('*.json')):
        if path.name == 'matrix.json':
            continue
        try:
            report = read(path)
        except json.JSONDecodeError:
            if args.stage == 'complete':
                raise
            continue
        if report.get('schema') == 'stratbox.state-evidence-sample/1':
            samples.append(report)
    grouped, warmups = defaultdict(list), Counter()
    for sample in samples:
        key = sample['fixture']['name'], sample['variant']
        if sample['sample_role'] == 'measured':
            grouped[key].append(sample)
        elif sample['sample_role'] == 'warmup':
            warmups[key] += 1
    rows, historical = [], []
    for name in sorted({key[0] for key in grouped} - selected_names):
        historical.append({'case': name,
            'samples': [{key: sample.get(key) for key in ('variant', 'sample_role', 'outcome', 'error',
                'diagnostics', 'started_at', 'executable_tree_sha256', 'implementation_identity', 'value_identity')}
                for sample in samples if sample['fixture']['name'] == name],
            'comparison_exclusion': 'Retained original entrance outside the final declared fixture set; no speed comparison or replacement of the original record.'})
    for name in sorted(selected_names):
        baseline, target = grouped.get((name, 'baseline'), []), grouped.get((name, 'target'), [])
        row = {'case': name, 'baseline': summary(baseline) if baseline else None,
            'target': summary(target) if target else None,
            'warmups': {variant: warmups[(name, variant)] for variant in ('baseline', 'target')}}
        all_samples = baseline + target
        fixture_signatures = {
            (sample['fixture']['observations'], sample['fixture']['source_uses'], sample['fixture']['ports'],
             sample['fixture'].get('generated_output', False), sample['fixture'].get('carrier', 'source_dataset'))
            for sample in all_samples}
        keys = ('value_identity', 'source_use_sequence_identity')
        row['semantic_parity'] = {'fixture_parameters': len(fixture_signatures) == 1,
            **{key: len({sample.get(key) for sample in all_samples}) == 1 and all(sample.get(key) for sample in all_samples) for key in keys},
            'scientific_rows': len({json.dumps(sample.get('scientific_input'), sort_keys=True) for sample in all_samples}) == 1,
            'succeeded_outputs_match_their_fixture_identity': all(sample.get('scientific_output_identities')
                and all(identity == sample.get('value_identity') for identity in sample['scientific_output_identities'])
                for sample in all_samples if sample['outcome'] == 'passed')}
        row['outcome_parity'] = {
            'all_baseline_samples_passed': bool(baseline) and all(sample['outcome'] == 'passed' for sample in baseline),
            'all_target_samples_passed': bool(target) and all(sample['outcome'] == 'passed' for sample in target),
            'same_successful_outcome': bool(baseline and target) and all(sample['outcome'] == 'passed' for sample in all_samples),
        }
        enough = bool(baseline and target) and all(
            len(values) == values[0]['fixture']['repetitions']
            and warmups[(name, variant)] == values[0]['fixture']['warmups']
            for variant, values in (('baseline', baseline), ('target', target)))
        comparable = enough and all(row['semantic_parity'].values()) and all(sample['outcome'] == 'passed' for sample in all_samples)
        row['complete_required_repetitions'] = enough
        row['relative_timing_comparable'] = comparable
        if comparable:
            ratios = {}
            for key in row['baseline']['metrics']:
                left = row['baseline']['metrics'][key]['p50']
                right = row['target']['metrics'][key]['p50']
                ratios[key] = {'baseline_p50': left, 'target_p50': right,
                    'absolute_delta': right - left, 'target_to_baseline': right / left if left else None,
                    'change_percent': (right / left - 1) * 100 if left else None}
            row['comparisons'] = ratios
            row['investigate_over_15_percent'] = {
                'core_pipeline_wall_ms': ratios['core_pipeline_wall_ms']['target_to_baseline'] > 1.15,
                'peak_python_allocation_bytes': ratios['peak_python_allocation_bytes']['target_to_baseline'] > 1.15}
        else:
            row['comparison_exclusion'] = 'Missing repetitions, refused/failed outcome, or unequal scientific fixture; no speedup/regression ratio is assigned.'
        rows.append(row)

    if args.stage == 'complete':
        assert len(rows) == len(selected_names) == 12
        assert paired is not None and paired.get('status') == 'passed'
        assert all(row['complete_required_repetitions'] for row in rows)
        assert all(sample['outcome'] == 'passed' for sample in samples if sample['variant'] == 'target')
        assert all(all(row['semantic_parity'].values()) for row in rows if row['relative_timing_comparable'])
    capture_names = (
        'pytest-wave-iii-final-03.capture.json', 'pytest-wave-iii-final-04.capture.json',
        'release-check-final-03.capture.json', 'release-check-final-04.capture.json',
        'release-check-final-05.capture.json', 'profile-120-final-03.capture.json',
        'structures-map-final-03.capture.json', 'structures-repeat-final-03.capture.json',
        'structures-dispatch-final-03.capture.json', 'structures-collect-final-03.capture.json',
    )
    host_activity = []
    for name in capture_names:
        path = args.target_directory.parent / name
        if not path.exists():
            continue
        capture = read(path)
        host_activity.append({'artifact': name,
            'started_at': capture.get('started_at', capture.get('before', {}).get('timestamp_utc')),
            'finished_at': capture.get('finished_at', capture.get('after', {}).get('timestamp_utc')),
            'elapsed_wall_seconds': capture.get('elapsed_wall_seconds', capture.get('raw_time', {}).get('wall_seconds')),
            'cpu_affinity_count': capture.get('cpu_affinity_count'),
            'exit_code': capture.get('exit_code')})
    output = {'schema': 'stratbox.performance-regression-review/1', 'stage': args.stage,
        'created_at': datetime.now(timezone.utc).isoformat(), 'inputs': inputs, 'cases': rows,
        'historical_attempts': historical, 'recorded_shared_host_activity': host_activity,
        'paired_matrix': next(({'path': item['path'], 'sha256': item['sha256'], 'status': paired.get('status')}
            for item in inputs if args.paired_matrix and item['path'] == str(args.paired_matrix.resolve())), None),
        'method': {
            'warmup_excluded': True, 'percentile': 'Linear interpolation over the measured samples; no bootstrap confidence claim.',
            'core_pipeline': 'invocation + projection; excludes scientific verification, query and proof_and_value_read.',
            'cpu_scope': 'CPU counters cover the whole measured child harness; per-phase CPU was not captured.',
            'peak_scope': 'Python peak covers tracing interval; RSS is the fresh process high-water mark including tracing overhead.',
            'cumulative_timers': 'Nested function timers overlap and cannot be summed as an additive causal decomposition.',
            'hash_counter': 'SHA256 constructor calls are not full payload hash passes and exclude update byte counts.',
            'fsync_counter': 'Python fsync calls exclude SQLite C-level synchronizations.',
            'storage_scope': 'Open database, WAL, SHM and immutable files at the same pre-close measurement phase.',
            'threshold': '15% is an investigation threshold for median core time and peak Python allocation, not an automatic rejection/SLA.',
        }}
    with args.output.open('x', encoding='utf-8') as stream:
        json.dump(output, stream, indent=2, sort_keys=True)
        stream.write('\n')
    print(json.dumps({'path': str(args.output), 'stage': args.stage,
        'comparable_cases': [row['case'] for row in rows if row['relative_timing_comparable']],
        'time_threshold_cases': [row['case'] for row in rows if row.get('investigate_over_15_percent', {}).get('core_pipeline_wall_ms')],
        'allocation_threshold_cases': [row['case'] for row in rows if row.get('investigate_over_15_percent', {}).get('peak_python_allocation_bytes')]}))


if __name__ == '__main__':
    main()
