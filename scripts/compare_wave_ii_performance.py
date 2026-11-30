"""Compare executed fixed workloads and retain every review-triggering increase.

Latency and Python allocation are separate measurements. A threshold finding
requires an explicit evidence-backed review, while failed or absent workloads
always remain blocking. Full observations and sample ranges remain visible.
"""
from __future__ import annotations

import argparse
from hashlib import sha256
import json
from pathlib import Path


def captures(paths):
    cases, reports = {}, []
    for path in paths:
        report = json.loads(path.read_text())
        if not report.get('source_unchanged'):
            raise ValueError('Performance source changed during capture: ' + str(path))
        duplicate = set(cases) & set(report['cases'])
        if duplicate:
            raise ValueError('Duplicate measured case: ' + ', '.join(sorted(duplicate)))
        cases.update(report['cases'])
        reports.append({'path': path.name, 'sha256': sha256(path.read_bytes()).hexdigest(),
            'source': report['source_before'], 'environment': report.get('environment'),
            'parameters': report.get('parameters', report.get('methodology')), 'limits': report.get('limits', [])})
    return cases, reports


def compare(before, after, review, *, threshold=.15):
    rows, unresolved = [], []
    required = {f'PERF{number:02d}' for number in range(1, 11)}
    observed = {name.split('_', 1)[0] for name in after}
    for family in sorted(required - observed):
        unresolved.append({'case': family, 'metric': 'coverage', 'reason': 'Missing required workload family'})
    dispositions = review.get('dispositions', {})
    exceptions = review.get('measurement_exceptions', {})
    for name in sorted(set(before) | set(after)):
        old, new = before.get(name), after.get(name)
        row = {'case': name, 'baseline': old, 'target': new, 'metrics': {}, 'review': []}
        if not old or not new or old.get('status') != 'measured' or new.get('status') != 'measured':
            unresolved.append({'case': name, 'metric': 'execution', 'reason': 'Both actual workloads must complete'})
            rows.append(row)
            continue
        if min(old.get('sample_count', 0), new.get('sample_count', 0)) < 5:
            exception = exceptions.get(name)
            if not exception or not exception.get('reason') or not exception.get('evidence'):
                unresolved.append({'case': name, 'metric': 'samples', 'reason': 'Fewer than five timing samples without an explicit reviewed limitation'})
            else:
                row['measurement_exception'] = exception
        for metric in ('median_seconds', 'tracemalloc_peak_bytes'):
            left, right = old.get(metric), new.get(metric)
            if left is None and right is None:
                row['metrics'][metric] = {'status': 'not_measured'}
                continue
            if left is None or right is None or left <= 0:
                unresolved.append({'case': name, 'metric': metric, 'reason': 'Incomparable measurements'})
                continue
            change = (right - left) / left
            result = {'baseline': left, 'target': right, 'absolute_change': right - left,
                'fractional_change': change, 'review_required': change > threshold}
            if change > threshold:
                identifier = name + '/' + metric
                disposition = dispositions.get(identifier)
                if not disposition or not disposition.get('reason') or not disposition.get('evidence'):
                    unresolved.append({'case': name, 'metric': metric, 'reason': 'Threshold increase lacks an evidence-backed disposition', **result})
                else:
                    result['disposition'] = disposition
                    row['review'].append(identifier)
            row['metrics'][metric] = result
        for key in ('physical_calls', 'provider_calls', 'provider_opens', 'owned_identity_passes'):
            left = (old.get('observation') or {}).get(key)
            right = (new.get('observation') or {}).get(key)
            if left is not None and (right is None or right > left):
                unresolved.append({'case': name, 'metric': key, 'reason': 'Unexpected extra physical operation or owned identity traversal', 'baseline': left, 'target': right})
        for phase in ('value_statistics_held', 'value_statistics'):
            left = ((old.get('observation') or {}).get(phase) or {}).get('exact_identity_passes')
            right = ((new.get('observation') or {}).get(phase) or {}).get('exact_identity_passes')
            if left is not None and (right is None or right > left):
                unresolved.append({'case': name, 'metric': phase + '/exact_identity_passes',
                    'reason': 'Unexpected extra exact identity traversal', 'baseline': left, 'target': right})
        for key in ('sha256', 'input_sha256', 'output_sha256', 'members',
                'member_names', 'deleted_record_ordinals', 'physical_command_calls',
                'outcome', 'logical_results', 'logical_sources'):
            left = (old.get('observation') or {}).get(key)
            right = (new.get('observation') or {}).get(key)
            if left is not None and left != right:
                unresolved.append({'case': name, 'metric': key, 'reason': 'Exact fixture bytes changed', 'baseline': left, 'target': right})
        for label, measured in (('baseline', old), ('target', new)):
            released = (measured.get('observation') or {}).get('value_statistics_released')
            if released is not None and any(released.get(key) != 0
                    for key in ('owners', 'live_values', 'resident_bytes', 'working_bytes')):
                unresolved.append({'case': name, 'metric': label + '/released_value_state',
                    'reason': 'Closed results retain live owned values or resident/working bytes', 'state': released})
        if name in {'dataset_identity_3000', 'processing_identity_3000', 'material_identity_4mib', 'dataframe_identity_3000'}:
            if (old.get('observation') or {}).get('identity') != (new.get('observation') or {}).get('identity'):
                unresolved.append({'case': name, 'metric': 'scientific_identity', 'reason': 'Exact scientific fixture identity changed'})
        rows.append(row)
    return {'schema': 'stratbox.functional-core-performance-comparison/1',
        'review_threshold': threshold, 'cases': rows, 'unexplained_regressions': unresolved,
        'status': 'passed' if not unresolved else 'incomplete',
        'limits': ['Review threshold is an investigation trigger, not a universal latency guarantee.',
            'Absolute differences and sample ranges remain available for every workload.',
            'Tracemalloc excludes native allocations; cumulative process RSS is a separate observation.',
            'An explicit sample-count exception narrows the strength of the evidence and is not five-sample qualification.']}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--baseline', type=Path, action='append', required=True)
    parser.add_argument('--current', type=Path, action='append', required=True)
    parser.add_argument('--review', type=Path)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args(argv)
    before, before_reports = captures(args.baseline)
    after, after_reports = captures(args.current)
    review = json.loads(args.review.read_text()) if args.review else {}
    report = compare(before, after, review)
    report.update(baseline_reports=before_reports, current_reports=after_reports, review_record=review)
    environments = {(item['environment'].get('executable'), item['environment'].get('python_runtime', item['environment'].get('python')),
        item['environment'].get('platform'), item['environment'].get('machine'))
        for item in (*before_reports, *after_reports) if item['environment']}
    if len(environments) != 1:
        report['unexplained_regressions'].append({'case': 'environment', 'metric': 'comparability',
            'reason': 'Timing reports do not share one interpreter/platform'})
        report['status'] = 'incomplete'
    report['environment_note'] = 'Exact per-run interpreter/platform and separate dependency capture are retained; process RSS varies by completed workloads.'
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2, sort_keys=True) + '\n')
    print(json.dumps({'output': str(args.output), 'status': report['status'],
        'cases': len(report['cases']), 'unexplained': len(report['unexplained_regressions'])}))
    return int(bool(report['unexplained_regressions']))


if __name__ == '__main__':
    raise SystemExit(main())
