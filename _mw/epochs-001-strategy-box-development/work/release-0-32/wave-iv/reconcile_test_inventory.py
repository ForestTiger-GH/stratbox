"""Reconcile every pinned baseline test node to final execution or disposition."""
from __future__ import annotations

import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[5]
WORK = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / 'scripts'))
from qualification_inventory import source_digest
from qualification_wave_ii_traceability import junit_cases
from verify_inputs import verify_frozen_inputs

REPLACED = {
    'tests/unit/macrobanks/cbr_forms/test_semantic_boundaries.py::test_flow_interpretation_requires_explicit_interval': {
        'reason': 'Form102 now derives the independently qualified YTD interval for its supported first-day issue grid. The replacement verifies exact interval derivation and contradictory caller interval refusal; additional grid cases keep unknown issues refused.',
        'nodes': [
            'tests/unit/macrobanks/cbr_forms/test_semantic_boundaries.py::test_standard_form102_resolves_ytd_and_checks_explicit_interval',
            *('tests/unit/macrobanks/cbr_forms/test_semantic_boundaries.py::test_form102_unknown_grid_cannot_be_overridden_by_an_asserted_period[' + issue + ']' for issue in ('2024-02-01','2026-03-15','2023-10-01','2027-02-01')),
        ],
    },
}
OPTIONAL_REAL = {
    'tests/cbr_sors_restoration/test_real_20260701_multiscope.py::test_real_20260701_sme_constraints_restore_corporate_udmurtia_47_overdue_fx',
    'tests/integration/cbr_sors_restoration/test_real_snapshot.py::test_real_2026_06_snapshot',
    'tests/integration/cbr_sors_restoration/test_real_snapshot.py::test_real_2026_07_snapshot',
    'tests/performance/cbr_sors_restoration/test_real_performance.py::test_full_structural_pass_and_workbook',
    'tests/performance/cbr_sors_restoration/test_real_performance.py::test_strict_target_budget[100-1800]',
    'tests/performance/cbr_sors_restoration/test_real_performance.py::test_strict_target_budget[1000-10800]',
    'tests/performance/cbr_sors_restoration/test_real_performance.py::test_crosswalk_feasibility_gate',
}


def nodes(path):
    return {line.strip() for line in path.read_text().splitlines() if line.startswith('tests/') and '::' in line}


def reconcile(baseline, collected, junit):
    frozen = verify_frozen_inputs()
    old, current, executed = nodes(baseline), nodes(collected), junit_cases(junit)
    rows = []
    for node in sorted(old):
        if node in current:
            outcome = executed.get(node, {}).get('outcome', 'not_executed')
            optional = node in OPTIONAL_REAL and outcome == 'skipped'
            rows.append({'baseline': node, 'disposition': 'retained_optional_real_input_not_executed' if optional else 'retained_exact',
                'target_nodes': [node], 'outcomes': {node: outcome},
                'status': 'passed_with_unavailable_real_scope' if optional else 'passed' if outcome == 'passed' else 'incomplete'})
        elif node in REPLACED:
            targets = REPLACED[node]['nodes']
            outcomes = {target: executed.get(target, {}).get('outcome', 'not_executed') for target in targets}
            rows.append({'baseline': node, 'disposition': 'scientific_rule_adapted',
                'reason': REPLACED[node]['reason'], 'target_nodes': targets, 'outcomes': outcomes,
                'status': 'passed' if all(outcome == 'passed' for outcome in outcomes.values()) else 'incomplete'})
        else:
            rows.append({'baseline': node, 'disposition': 'unreviewed_removal', 'status': 'incomplete'})
    problems = []
    if len(old) != 2850:
        problems.append('The pinned baseline census differs from its reviewed 2850 nodes.')
    if set(executed) != current:
        problems.append('Final collected and executed nodes differ.')
    result = {'schema': 'stratbox.wave-iv-test-migration/1', 'source_sha256': frozen['source_sha256'],
        'status': 'passed' if not problems and all(row['status'] != 'incomplete' for row in rows) else 'incomplete',
        'baseline_nodes': len(old), 'target_nodes': len(current), 'added_nodes': sorted(current - old),
        'counts': dict(Counter(row['disposition'] for row in rows)), 'problems': problems, 'rows': rows,
        'inputs_sha256': {str(path): sha256(path.read_bytes()).hexdigest() for path in (baseline, collected, junit)},
        'limitations': ['The seven opt-in real SORS cases retain unavailable-input skips and supply no executed scientific claim.',
            'Exact test-node retention does not claim unchanged assertions; structural migration and substantive acceptance scopes are reviewed independently.']}
    target = WORK / 'evidence/final/test-migration.json'
    target.write_text(json.dumps(result, indent=2, sort_keys=True) + '\n')
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--baseline', type=Path, default=WORK / 'evidence/baseline/collected.log')
    parser.add_argument('--collected', type=Path, required=True)
    parser.add_argument('--junit', type=Path, required=True)
    args = parser.parse_args()
    result = reconcile(args.baseline, args.collected, args.junit)
    print(json.dumps({key: result[key] for key in ('status', 'baseline_nodes', 'target_nodes', 'counts', 'problems')}))
    return result['status'] != 'passed'


if __name__ == '__main__':
    raise SystemExit(main())
