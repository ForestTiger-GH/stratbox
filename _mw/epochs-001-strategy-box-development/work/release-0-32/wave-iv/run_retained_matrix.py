"""Run the unchanged retained worker matrix in bounded independent processes.

Concurrency reduces engineering wall time. These scale timings remain explicitly
concurrent and cannot by themselves clear an isolated comparative timing gate.
"""
from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import asdict
from datetime import datetime, timezone
from hashlib import sha256
import json
import os
from pathlib import Path
import subprocess
import sys
from time import perf_counter

ROOT = Path(__file__).resolve().parents[5]
WORK = Path(__file__).resolve().parent
sys.path[:0] = [str(ROOT / 'src'), str(ROOT / 'scripts')]
from benchmark_state_evidence import _tree_identity, _summary, cases
from qualification_inventory import source_digest


def write(path, value):
    with path.open('x', encoding='utf-8') as stream:
        json.dump(value, stream, indent=2, sort_keys=True)
        stream.write('\n')


def run(output, jobs, case_names=()):
    frozen = json.loads((WORK / 'evidence/final/source-freeze.json').read_text())
    selected = tuple(case for case in cases() if not case_names or case.name in case_names)
    if not selected or (case_names and {case.name for case in selected} != set(case_names)):
        raise ValueError('Every selected case must belong to the unchanged retained matrix.')
    expected_samples = sum(case.warmups + case.repetitions for case in selected)
    if _tree_identity(ROOT) != frozen['executable_tree_sha256']:
        raise ValueError('Executable tree differs from the announced final freeze.')
    if output.exists():
        raise FileExistsError(output)
    raw = output.with_name(output.stem + '-samples')
    raw.mkdir(parents=True, exist_ok=False)
    script = ROOT / 'scripts/benchmark_state_evidence.py'
    harness_sha = sha256(script.read_bytes()).hexdigest()
    own_sha = sha256(Path(__file__).read_bytes()).hexdigest()
    started_at = datetime.now(timezone.utc).isoformat()
    manifest = {'schema': 'stratbox.wave-iv-retained-scale/1', 'status': 'running',
        'source_sha256': frozen['source_sha256'],
        'executable_tree_sha256': frozen['executable_tree_sha256'],
        'harness_sha256': harness_sha, 'dispatcher_sha256': own_sha,
        'maximum_concurrent_processes': jobs, 'allocation_tracking': True,
        'started_at': started_at, 'fixtures': [asdict(case) for case in selected]}
    write(raw / 'matrix.json', manifest)
    tasks = [(case, index, 'warmup' if index < case.warmups else 'measured')
        for case in selected for index in range(case.warmups + case.repetitions)]

    def one(case, index, role):
        path = raw / f'{case.name}-target-{role}-{index:02d}.json'
        log = path.with_suffix('.log')
        if source_digest(ROOT) != frozen['source_sha256']:
            item = {'fixture': asdict(case), 'variant': 'target', 'outcome': 'source_changed_before_launch'}
            write(path, item)
        else:
            command = [sys.executable, str(script), '--worker', '--repository', str(ROOT),
                '--variant', 'target', '--fixture', json.dumps(asdict(case)), '--output', str(path),
                '--sample-role', role, '--sample-index', str(index)]
            environment = dict(os.environ, PYTHONPATH=str(ROOT / 'src'))
            print(json.dumps({'case': case.name, 'role': role, 'sample': index, 'phase': 'starting'}), flush=True)
            before = perf_counter()
            with log.open('x', encoding='utf-8') as stream:
                completed = subprocess.run(command, cwd=ROOT, env=environment, stdout=stream, stderr=subprocess.STDOUT)
            if path.exists():
                item = json.loads(path.read_text())
            else:
                item = {'fixture': asdict(case), 'variant': 'target', 'outcome': 'process_failed',
                    'returncode': completed.returncode, 'elapsed_wall_ms': (perf_counter()-before)*1000,
                    'log_path': str(log)}
                write(path, item)
        item.update(sample_role=role, sample_index=index, raw_path=str(path),
            raw_sha256=sha256(path.read_bytes()).hexdigest())
        print(json.dumps({'case': case.name, 'role': role, 'sample': index,
            'outcome': item['outcome'], 'elapsed_wall_ms': item.get('elapsed_wall_ms')}), flush=True)
        return item

    with ThreadPoolExecutor(max_workers=jobs) as pool:
        samples = [future.result() for future in as_completed([pool.submit(one, *task) for task in tasks])]
    samples.sort(key=lambda item: (item['fixture']['name'], item['sample_index']))
    stable = (source_digest(ROOT) == frozen['source_sha256']
        and _tree_identity(ROOT) == frozen['executable_tree_sha256']
        and sha256(script.read_bytes()).hexdigest() == harness_sha
        and sha256(Path(__file__).read_bytes()).hexdigest() == own_sha)
    exact = len(samples) == expected_samples and all(item.get('executable_tree_sha256') == frozen['executable_tree_sha256']
        and item['outcome'] == 'passed' for item in samples)
    summary, _ = _summary(samples)
    result = {**manifest, 'status': 'passed' if stable and exact else 'failed',
        'source_unchanged': stable, 'completed_at': datetime.now(timezone.utc).isoformat(),
        'summary': summary, 'samples': samples, 'expected_samples': expected_samples,
        'qualification': 'full_matrix' if not case_names else 'explicit_selected_cases',
        'limits': ['Identical existing worker, fixture cardinalities and fixed 16KiB journal/4KiB source-row limits.',
            'Every sample has a fresh interpreter and fresh local durable owners; every selected ordinary case uses one warmup plus five measured runs, numerical1M uses one measured run.',
            'At most four independent processes share the host. Timing distributions include concurrent load and establish no isolated regression threshold.',
            'Exact numerical-array coverage and canonical identity do not establish support for million-row mapping inputs.',
            'Controlled synthetic scale supplies no acquired historical publisher or optional real SORS science.']}
    write(output, result)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--jobs', type=int, default=4, choices=range(1,5))
    parser.add_argument('--case', action='append', default=[])
    args = parser.parse_args()
    result = run(args.output.resolve(), args.jobs, args.case)
    print(json.dumps({'status': result['status'], 'samples': len(result['samples']),
        'source_unchanged': result['source_unchanged']}))
    return result['status'] != 'passed'


if __name__ == '__main__':
    raise SystemExit(main())
