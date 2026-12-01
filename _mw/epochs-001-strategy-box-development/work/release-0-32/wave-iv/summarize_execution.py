"""Summarize one complete frozen regression without converting skips to passes."""
from __future__ import annotations

import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import shutil
import sys

ROOT = Path(__file__).resolve().parents[5]
WORK = Path(__file__).resolve().parent
sys.path[:0] = [str(ROOT / 'scripts'), str(WORK)]
from qualification_inventory import source_digest
from qualification_wave_ii_traceability import junit_cases
from reconcile_test_inventory import OPTIONAL_REAL, nodes
from verify_inputs import verify_frozen_inputs


def summarize(junit, collected, log):
    frozen = verify_frozen_inputs()
    cases = junit_cases(junit)
    expected = nodes(collected)
    counts = dict(Counter(case['outcome'] for case in cases.values()))
    skipped = sorted(node for node, case in cases.items() if case['outcome'] == 'skipped')
    problems = []
    if set(cases) != expected or not expected:
        problems.append('Collected and executed exact node IDs differ or collection is empty.')
    if counts.get('failed', 0) or counts.get('error', 0):
        problems.append('The executed suite contains a failure or error.')
    if set(skipped) != OPTIONAL_REAL:
        problems.append('The exact skipped set differs from the seven retained unavailable real SORS cases.')
    if source_digest(ROOT) != frozen['source_sha256']:
        problems.append('Source differs from the final freeze.')
    for path in (junit, log):
        target = WORK / 'evidence/final' / ('pytest.xml' if path == junit else 'pytest.log')
        if target.resolve() != path.resolve():
            shutil.copyfile(path, target)
    report = {'schema': 'stratbox.wave-iv-full-regression/1',
        'status': 'passed' if not problems else 'incomplete', 'source_sha256': frozen['source_sha256'],
        'source_before_sha256': frozen['source_sha256'], 'source_after_sha256': source_digest(ROOT),
        'source_commit_at_freeze': frozen['source_commit'], 'collected_nodes': len(expected),
        'executed_nodes': len(cases), 'outcomes': counts, 'skipped_real_scope': skipped,
        'problems': problems,
        'inputs_sha256': {str(path): sha256(path.read_bytes()).hexdigest() for path in (junit, collected, log)},
        'limits': ['Optional real SORS fixtures remain unexecuted; their skip outcomes are retained exactly.',
            'A full passing offline regression establishes implemented fixture scope, not unavailable historical publisher science or an operational notebook SLA.']}
    target = WORK / 'evidence/final/full-suite.json'
    target.write_text(json.dumps(report, indent=2, sort_keys=True) + '\n')
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--junit', type=Path, required=True)
    parser.add_argument('--collected', type=Path, required=True)
    parser.add_argument('--log', type=Path, required=True)
    args = parser.parse_args()
    result = summarize(args.junit, args.collected, args.log)
    print(json.dumps({key: result[key] for key in ('status', 'collected_nodes', 'executed_nodes', 'outcomes', 'problems')}))
    return result['status'] != 'passed'


if __name__ == '__main__':
    raise SystemExit(main())
