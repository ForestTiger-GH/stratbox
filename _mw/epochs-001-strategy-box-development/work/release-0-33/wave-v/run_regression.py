"""Capture one bounded full regression against an unchanged source and harness.

Run with the intended interpreter. Every subprocess receives the exact checkout
source path, independently of any older editable installation in that interpreter.
The verbose native log preserves each completed node even if the run is stopped.
"""
from __future__ import annotations

import argparse
from collections import Counter
from datetime import datetime, timezone
from hashlib import sha256
import json
import os
from pathlib import Path
import signal
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[5]
sys.path.insert(0, str(ROOT))
from scripts.qualification_inventory import source_digest
from scripts.qualification_wave_ii_traceability import junit_cases


def harness_digest():
    paths = [ROOT / 'pyproject.toml', Path(__file__).resolve()]
    for folder in ('tests', 'scripts'):
        paths.extend(path for path in (ROOT / folder).rglob('*')
            if path.is_file() and '__pycache__' not in path.parts
            and path.suffix not in {'.pyc', '.pyo'})
    rows = [(str(path.relative_to(ROOT)), sha256(path.read_bytes()).hexdigest())
        for path in sorted(set(paths))]
    return sha256(json.dumps(rows, separators=(',', ':')).encode()).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--workers', type=int, default=4)
    parser.add_argument('--deadline-seconds', type=int, default=3600)
    args = parser.parse_args()
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=True)
    report_path = output / 'regression.json'
    collection_path, junit_path = output / 'test-collection.txt', output / 'pytest.xml'
    log_path = output / 'pytest.log'
    env = dict(os.environ, PYTHONPATH=str(ROOT / 'src'))
    command = [sys.executable, '-m', 'pytest', '-v', '--tb=short', '-n', str(args.workers),
        '--junitxml=' + str(junit_path), '-o', 'faulthandler_timeout=300']
    report = dict(schema='stratbox.wave-v-regression/1', status='running',
        source_before_sha256=source_digest(ROOT), harness_before_sha256=harness_digest(),
        commit=subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip(),
        started_at=datetime.now(timezone.utc).isoformat(), python=sys.version,
        pythonpath=env['PYTHONPATH'], command=command, deadline_seconds=args.deadline_seconds)
    report_path.write_text(json.dumps(report, indent=2) + '\n')
    with collection_path.open('w') as stream:
        collected = subprocess.run([sys.executable, '-m', 'pytest', '--collect-only', '-q'],
            cwd=ROOT, env=env, stdout=stream, stderr=subprocess.STDOUT, timeout=180)
    nodes = {line.strip() for line in collection_path.read_text().splitlines()
        if line.startswith('tests/') and '::' in line}
    started = time.monotonic()
    interrupted = False
    with log_path.open('w') as stream:
        if collected.returncode or not nodes:
            returncode = collected.returncode or 2
        else:
            process = subprocess.Popen(command, cwd=ROOT, env=env, stdout=stream,
                stderr=subprocess.STDOUT, start_new_session=True)
            try:
                returncode = process.wait(timeout=args.deadline_seconds)
            except subprocess.TimeoutExpired:
                interrupted = True
                os.killpg(process.pid, signal.SIGINT)
                try:
                    returncode = process.wait(timeout=60)
                except subprocess.TimeoutExpired:
                    os.killpg(process.pid, signal.SIGKILL)
                    returncode = process.wait()
    cases = junit_cases(junit_path) if junit_path.exists() else {}
    report.update(returncode=returncode, interrupted=interrupted,
        duration_seconds=time.monotonic() - started,
        finished_at=datetime.now(timezone.utc).isoformat(),
        source_after_sha256=source_digest(ROOT), harness_after_sha256=harness_digest(),
        collected_nodes=sorted(nodes), counts=dict(Counter(case['outcome'] for case in cases.values())),
        collected_executed_equal=set(cases) == nodes,
        artifacts={path.name: sha256(path.read_bytes()).hexdigest()
            for path in (collection_path, junit_path, log_path) if path.exists()})
    passed = (returncode == 0 and not interrupted and set(cases) == nodes
        and report['source_before_sha256'] == report['source_after_sha256']
        and report['harness_before_sha256'] == report['harness_after_sha256']
        and all(case['outcome'] in {'passed', 'skipped'} for case in cases.values()))
    report['status'] = 'passed' if passed else 'incomplete' if interrupted else 'failed'
    report_path.write_text(json.dumps(report, indent=2, sort_keys=True) + '\n')
    print(json.dumps({key: report[key] for key in ('status', 'counts', 'returncode',
        'duration_seconds', 'collected_executed_equal', 'source_after_sha256')}), flush=True)
    return not passed


if __name__ == '__main__':
    raise SystemExit(main())
