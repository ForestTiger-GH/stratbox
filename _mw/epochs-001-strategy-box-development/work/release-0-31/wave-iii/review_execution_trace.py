"""Join final collection and JUnit to exact Wave III and baseline test nodes.

This review proves executed test coverage. It deliberately leaves independent
workload, packaging, performance and semantic-stage decisions to final-decision.
"""
from __future__ import annotations

import argparse
from collections import Counter
from datetime import datetime, timezone
import hashlib
import importlib.util
import json
from pathlib import Path
import re


OWNER = Path(__file__).resolve().parent
REPOSITORY = OWNER.parents[4]
_spec = importlib.util.spec_from_file_location('qualified_trace_helpers',
    REPOSITORY / 'scripts/qualification_wave_ii_traceability.py')
_helpers = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_helpers)


def read_json(path):
    return json.loads(path.read_text())


def evidence(path):
    raw = path.read_bytes()
    return {'name': path.name, 'sha256': hashlib.sha256(raw).hexdigest(), 'bytes': len(raw)}


def reviewed_equivalence(path, freeze):
    """Admit only the reviewed singleflight fixture handshake correction."""
    data = read_json(path)
    before, after = data.get('before', {}), data.get('after', {})
    groups = data.get('production_groups', {})
    changes = data.get('differences', [])
    expected_groups = {'src', 'scripts', 'examples', 'pyproject.toml'}
    if (data.get('schema') != 'stratbox.test-only-equivalence/1'
            or data.get('status') != 'verified'
            or after.get('executable_tree_sha256') != freeze['executable_tree_sha256']
            or before.get('executable_tree_sha256') != 'ceee14312b7b8222a832f6aa063519ab773db7cba67201cea145570e983865b9'
            or before.get('implementation_identity') != after.get('implementation_identity')
            or after.get('implementation_identity') != freeze['implementation_identity']
            or set(groups) != expected_groups
            or any(not isinstance(group, dict) or group.get('unchanged') is not True
                or group.get('before_sha256') != group.get('after_sha256')
                or not re.fullmatch(r'[0-9a-f]{64}', group.get('before_sha256', ''))
                for group in groups.values())
            or len(changes) != 1
            or changes[0].get('path') != 'tests/core_target/test_payload_preparation_reuse.py'
            or changes[0].get('before_sha256') != 'f970884f03abcc6f359395cb1183b7faee409fb6a5dde0de07e5cec59270c0d1'
            or changes[0].get('after_sha256') != 'eb73160f23e8acdeecee5f7314c9188eb0b209309d9a9d0c9426b12465d8eb18'
            or 'second_pinned' not in changes[0].get('unified_diff', '')):
        raise ValueError('The supplied equivalence is not the exact reviewed fixture-only correction')
    return data


def qualified_capture(path, freeze, *, equivalence=None):
    data = read_json(path)
    expected = freeze['executable_tree_sha256']
    allowed = {expected}
    if equivalence is not None:
        allowed.add(equivalence['before']['executable_tree_sha256'])
    before, after = data.get('before', {}), data.get('after', {})
    return (data.get('exit_code') == 0 and data.get('source_unchanged') is True
        and before.get('executable_tree_sha256') in allowed
        and before.get('executable_tree_sha256') == after.get('executable_tree_sha256')
        and before.get('implementation_identity') == after.get('implementation_identity') == freeze['implementation_identity']
        and before.get('examples_tree_sha256') == after.get('examples_tree_sha256') == freeze['examples_tree_sha256'])


def selected_cases(prefixes, executed):
    selected, missing = {}, []
    for prefix in prefixes:
        found = [item for node, item in executed.items() if _helpers.matches(node, prefix)]
        if not found:
            missing.append(prefix)
        for item in found:
            selected[item['nodeid']] = item
    return sorted(selected.values(), key=lambda item: item['nodeid']), missing


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--freeze', type=Path, required=True)
    parser.add_argument('--junit', type=Path, required=True)
    parser.add_argument('--junit-capture', type=Path, required=True)
    parser.add_argument('--collection', type=Path, required=True)
    parser.add_argument('--collection-capture', type=Path, required=True)
    parser.add_argument('--baseline-junit', type=Path, required=True)
    parser.add_argument('--equivalence', type=Path,
        help='Exact reviewed test-only bridge for the earlier collection; full JUnit must match the final freeze.')
    parser.add_argument('--trace', type=Path, default=OWNER / 'traceability.json')
    parser.add_argument('--dispositions', type=Path, default=OWNER / 'test-dispositions.json')
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    freeze, trace, dispositions = map(read_json, (args.freeze, args.trace, args.dispositions))
    equivalence = reviewed_equivalence(args.equivalence, freeze) if args.equivalence else None
    executed = _helpers.junit_cases(args.junit)
    baseline = _helpers.junit_cases(args.baseline_junit)
    collected = [line.strip() for line in args.collection.read_text().splitlines()
        if re.fullmatch(r'tests/[^\n]+\.py::[^\n]+', line.strip())]
    failures = []
    if not qualified_capture(args.junit_capture, freeze):
        failures.append({'kind': 'unqualified_full_suite_capture'})
    if not qualified_capture(args.collection_capture, freeze, equivalence=equivalence):
        failures.append({'kind': 'unqualified_collection_capture'})
    if not collected or len(collected) != len(set(collected)):
        failures.append({'kind': 'empty_or_duplicate_collection', 'count': len(collected)})
    missing = sorted(set(collected) - set(executed))
    unexpected = sorted(set(executed) - set(collected))
    if missing or unexpected:
        failures.append({'kind': 'collection_execution_mismatch', 'missing': missing, 'unexpected': unexpected})
    unsuccessful = [item for item in executed.values() if item['outcome'] in {'failed', 'error'}]
    if unsuccessful:
        failures.append({'kind': 'unsuccessful_executed_tests', 'items': unsuccessful})
    baseline_skips = {node for node, item in baseline.items() if item['outcome'] == 'skipped'}
    target_skips = [item for item in executed.values() if item['outcome'] == 'skipped']
    unexplained_skips = [item for item in target_skips if item['nodeid'] not in baseline_skips]
    if unexplained_skips:
        failures.append({'kind': 'new_unreviewed_skips', 'items': unexplained_skips})

    checks = []
    for check in trace['checks']:
        cases, absent = selected_cases(check['test_nodes'], executed)
        bad = [item for item in cases if item['outcome'] != 'passed']
        status = 'mapped_tests_passed' if not absent and not bad else 'mapped_tests_failed_or_incomplete'
        if absent or bad:
            failures.append({'kind': 'acceptance_test_incomplete', 'check': check['id'], 'missing': absent, 'not_passed': bad})
        checks.append({'id': check['id'], 'requirement': check['requirement'],
            'status': status, 'expected_functions': check['test_nodes'], 'executed_cases': cases,
            'supplementary_script_cases': check['script_cases'],
            'acceptance_decision': 'Requires review of the complete criterion and any supplementary captures in final-decision.json.'})

    reviewed_dispositions = []
    for item in dispositions['items']:
        cases, absent = selected_cases(item['target_nodes'], executed)
        bad = [case for case in cases if case['outcome'] in {'failed', 'error'}
            or case['outcome'] == 'skipped' and case['nodeid'] not in baseline_skips]
        if absent or bad:
            failures.append({'kind': 'baseline_disposition_incomplete', 'baseline_node': item['baseline_node'],
                'missing': absent, 'not_passed': bad})
        status = ('failed_or_incomplete' if absent or bad else
            'executed_with_explicit_optional_scope' if any(case['outcome'] == 'skipped' for case in cases) else 'executed_passed')
        reviewed_dispositions.append({**item, 'execution_status': status, 'executed_cases': cases})

    report = {'schema': 'stratbox.wave-iii-executed-test-review/1',
        'captured_at': datetime.now(timezone.utc).isoformat(),
        'status': 'passed_test_coverage_review' if not failures else 'failed_or_incomplete',
        'frozen_source': freeze,
        'reviewer': evidence(Path(__file__)),
        'exact_node_helper': evidence(Path(_helpers.__file__)),
        'collection_equivalence': equivalence,
        'inputs': [evidence(path) for path in (args.freeze, args.junit, args.junit_capture,
            args.collection, args.collection_capture, args.baseline_junit, args.trace, args.dispositions)]
            + ([evidence(args.equivalence)] if args.equivalence else []),
        'counts': {'collected': len(collected), 'executed': len(executed),
            **dict(Counter(item['outcome'] for item in executed.values())),
            'acceptance_checks': len(checks), 'baseline_functions': len(reviewed_dispositions),
            'disposition_status': dict(Counter(item['execution_status'] for item in reviewed_dispositions)),
            'failures': len(failures)},
        'collection_execution_exact': not missing and not unexpected and bool(collected),
        'optional_scope': {'baseline_skipped_nodes': sorted(baseline_skips), 'target_skips': target_skips,
            'meaning': 'These exact optional cases are recorded as skipped, not passed. The available offline fixtures qualify their own scientific scope.'},
        'checks': checks, 'baseline_test_dispositions': reviewed_dispositions,
        'failures': failures,
        'decision_boundary': 'This file does not close E08. Actual large workloads, byte/complexity measurements, complete semantic dispositions, recovery and installed artifacts require separate reviewed evidence.'}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2) + '\n')
    print(json.dumps({'status': report['status'], 'counts': report['counts'], 'output': str(args.output)}, indent=2))
    raise SystemExit(bool(failures))


if __name__ == '__main__':
    main()
