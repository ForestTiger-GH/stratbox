"""Reconcile the preserved baseline run without claiming a new execution.

The original native JUnit and command log are retained. The immutable comparison
checkout is verified against every file in its pre-implementation manifest and
the original inventory digest. This derived record is not a contemporaneous
before/after wrapper around the historical pytest process.
"""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[5]
WORK = Path(__file__).resolve().parent
BASELINE = Path('/workspace/scratch/1d0fc95812a6/stratbox')
sys.path.insert(0, str(ROOT))
from scripts.qualification_inventory import source_digest
from scripts.qualification_wave_ii_traceability import junit_cases


def main():
    folder = WORK / 'baseline'
    freeze = json.loads((folder / 'source-freeze.json').read_text())
    inventory = json.loads((folder / 'inventory.json').read_text())
    revision = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=BASELINE, text=True).strip()
    problems = []
    if revision != freeze['commit']:
        problems.append('The baseline checkout no longer matches the original frozen commit.')
    for row in freeze['files']:
        path = BASELINE / row['path']
        if not path.is_file() or sha256(path.read_bytes()).hexdigest() != row['sha256']:
            problems.append('Changed or missing baseline file: ' + row['path'])
    source = source_digest(BASELINE)
    if source != inventory['source']['source_after_sha256']:
        problems.append('The immutable baseline source differs from its original native inventory.')
    collected = {line.strip() for line in (folder / 'test-collection.txt').read_text().splitlines()
        if line.startswith('tests/') and '::' in line}
    cases = junit_cases(folder / 'pytest.xml')
    if not cases or set(cases) != collected:
        problems.append('Collected and executed exact baseline test nodes do not reconcile.')
    if any(value['outcome'] not in {'passed', 'skipped'} for value in cases.values()):
        problems.append('The preserved baseline regression contains unsuccessful cases.')
    suites = list(ET.parse(folder / 'pytest.xml').iter('testsuite'))
    report = dict(schema='stratbox.wave-v-baseline-regression-reconciliation/1',
        status='passed' if not problems else 'incomplete', source_sha256=source,
        source_commit=revision, reexecuted=False,
        source_binding='The immutable comparison checkout matches all pre-implementation manifest files and the original source inventory.',
        capture_limit='The original process had no separate contemporaneous source-before/source-after JSON wrapper. This later derived reconciliation preserves that distinction.',
        manifest_files_verified=len(freeze['files']),
        native_inputs={name: sha256((folder / name).read_bytes()).hexdigest()
            for name in ('source-freeze.json', 'inventory.json', 'test-collection.txt', 'pytest.xml', 'pytest-corrected.log')
            if (folder / name).exists()},
        native_suite_metadata=[dict(item.attrib) for item in suites],
        collected_nodes=sorted(collected), counts=dict(Counter(value['outcome'] for value in cases.values())),
        skipped_nodes=[value for value in cases.values() if value['outcome'] == 'skipped'],
        collected_executed_equal=set(cases) == collected, problems=problems)
    (folder / 'regression.json').write_text(json.dumps(report, indent=2, sort_keys=True) + '\n')
    print(json.dumps({key: report[key] for key in ('status', 'source_sha256', 'counts', 'manifest_files_verified', 'problems')}))
    return bool(problems)


if __name__ == '__main__':
    raise SystemExit(main())
