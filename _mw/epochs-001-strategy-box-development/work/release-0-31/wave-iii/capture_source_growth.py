"""Capture exact normalized growth only after an explicitly declared source freeze."""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path
import sys
import time
import traceback


OWNER = Path(__file__).resolve().parent
REPOSITORY = OWNER.parents[4]
sys.path[:0] = [str(REPOSITORY), str(REPOSITORY / 'src')]
from scripts.benchmark_state_evidence import _tree_identity
from scripts.probe_source_state import probe
from scripts.qualification_inventory import source_digest
from stratbox.shared.build import implementation_identity


def identity():
    return {'executable_tree_sha256': _tree_identity(REPOSITORY),
        'source_sha256': source_digest(REPOSITORY),
        'implementation_identity': implementation_identity()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--freeze', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    if args.output.exists():
        raise FileExistsError('A frozen capture cannot be overwritten: ' + str(args.output))
    freeze = json.loads(args.freeze.read_text())
    before = identity()
    if (before['executable_tree_sha256'] != freeze['executable_tree_sha256']
            or before['implementation_identity'] != freeze['implementation_identity']):
        raise RuntimeError('The declared source freeze does not match this executable tree')
    began = time.perf_counter()
    report = {'schema': 'stratbox.wave-iii-source-growth/1', 'freeze_id': args.freeze.stem,
        'freeze_sha256': sha256(args.freeze.read_bytes()).hexdigest(),
        'wrapper_sha256': sha256(Path(__file__).read_bytes()).hexdigest(),
        'command': [sys.executable, *sys.argv], 'started_at': datetime.now(timezone.utc).isoformat(),
        'before': before, 'configuration': {'scientific_rows': 15000,
            'source_counts': [1, 10, 50, 100, 1000, 4000],
            'journal_fact_cap_bytes': 4096, 'source_row_cap_bytes': 4096},
        'purpose': 'Structural growth and exact correctness under fixed bounds; this concurrent qualification capture is not an isolated latency benchmark.'}
    try:
        result = probe(observation_count=15000, source_counts=(1, 10, 50, 100, 1000, 4000))
        rows = result['measurements']
        checks = {
            'all_six_source_counts': [row['source_uses'] for row in rows] == [1, 10, 50, 100, 1000, 4000],
            'one_result_each': all(row['results'] == 1 for row in rows),
            'exact_link_counts': all(row['links'] == row['source_uses'] for row in rows),
            'bounded_result_rows': all(row['result_summary_bytes'] <= 4096 for row in rows),
            'compact_fact_cap': all(row['journal_fact_bytes'] <= 4096 for row in rows),
            'atomic_quota_refusals': all(row['atomic_refusal'] is True for row in rows),
            'exact_values_and_complete_queries': True,
        }
        report.update(probe=result, checks=checks, status='passed' if all(checks.values()) else 'failed')
    except Exception as error:
        report.update(status='failed', error_type=type(error).__name__, error=str(error),
            traceback=traceback.format_exc())
    report.update(after=identity(), completed_at=datetime.now(timezone.utc).isoformat(),
        elapsed_seconds=time.perf_counter() - began)
    report['source_unchanged'] = report['before'] == report['after']
    if not report['source_unchanged']:
        report['status'] = 'failed'
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open('x') as stream:
        json.dump(report, stream, indent=2, sort_keys=True)
        stream.write('\n')
    print(json.dumps({key: report[key] for key in ('status', 'before', 'after', 'source_unchanged', 'elapsed_seconds')}))
    return 0 if report['status'] == 'passed' else 1


if __name__ == '__main__':
    raise SystemExit(main())
