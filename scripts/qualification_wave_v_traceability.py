"""Bind every product lifecycle claim to exact executed and measured evidence.

Functional implementation, measured costs and publisher qualification are
separate decisions. A passing controlled fixture cannot close a missing real
input, and a safety test cannot replace the requested scale measurement.
"""
from __future__ import annotations

import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path

if __package__:
    from .qualification_inventory import source_digest
    from .qualification_wave_ii_traceability import junit_cases
else:
    from qualification_inventory import source_digest
    from qualification_wave_ii_traceability import junit_cases


REQUIREMENTS = tuple(
    [f'PL-Q{index:02d}' for index in range(1, 73)]
    + [f'PL-I{index:02d}' for index in range(1, 31)]
    + [f'FI{index:02d}' for index in range(1, 29)]
    + [f'PL-B{index:02d}' for index in range(1, 16)]
    + [f'PL{index:02d}' for index in range(14)])


def _read_field(value, path):
    for key in path.split('/'):
        value = value[int(key)] if isinstance(value, list) else value[key]
    return value


def verify_artifacts(definitions, root, source_sha256, baseline_sha256):
    """Verify native report identity, source scope and the claimed outcome."""
    root = root.resolve()
    artifacts = {}
    for name, row in definitions.items():
        item = dict(row, verified=False)
        try:
            path = (root / row['path']).resolve()
            if not path.is_relative_to(root) or not path.is_file():
                raise ValueError('Evidence is missing or outside its manifest directory.')
            if sha256(path.read_bytes()).hexdigest() != row['sha256']:
                raise ValueError('Native evidence hash differs from the reviewed artifact.')
            report = json.loads(path.read_text(encoding='utf-8'))
            expected_source = baseline_sha256 if row.get('source_scope') == 'baseline' else source_sha256
            if not expected_source or _read_field(report, row.get('source_field', 'source_sha256')) != expected_source:
                raise ValueError('Native evidence belongs to another source tree.')
            if _read_field(report, row.get('status_field', 'status')) != row['status']:
                raise ValueError('Native evidence does not establish its declared outcome.')
            item['verified'] = True
        except (OSError, ValueError, KeyError, TypeError, IndexError) as error:
            item['reason'] = str(error)
        artifacts[name] = item
    return artifacts


def reconcile_requirements(mapping, cases, artifacts):
    rows = []
    for identifier in REQUIREMENTS:
        selected = mapping.get(identifier, {})
        nodes, reports = tuple(selected.get('nodes', ())), tuple(selected.get('artifacts', ()))
        reasons = []
        if selected.get('reviewed') is not True or not selected.get('claim', '').strip():
            reasons.append('The substantive claim and exact evidence scope require review.')
        if not nodes and not reports:
            reasons.append('No executed evidence is bound to this requirement.')
        if len(set(nodes)) != len(nodes) or len(set(reports)) != len(reports):
            reasons.append('Evidence references contain duplicates.')
        for node in nodes:
            actual = cases.get(node)
            if actual is None:
                reasons.append('Missing exact executed node: ' + node)
            elif actual['outcome'] != 'passed':
                reasons.append(actual['outcome'] + ' mandatory node: ' + node)
        for name in reports:
            artifact = artifacts.get(name)
            if artifact is None or artifact.get('verified') is not True:
                reasons.append('Unverified native artifact: ' + name)
            elif artifact.get('status') != 'passed':
                reasons.append('Native artifact remains incomplete or failed: ' + name)
            elif artifact.get('source_scope') == 'baseline' and identifier not in {'PL-Q01', 'PL-Q02', 'PL00'}:
                reasons.append('Historical evidence cannot close target behavior: ' + name)
        if identifier.startswith('PL-B') and not any(
                artifacts.get(name, {}).get('measurement') is True for name in reports):
            reasons.append('No actual measured workload is bound to this scale requirement.')
        reasons.extend('Open required scope: ' + str(value) for value in selected.get('open_scopes', ()))
        rows.append({'id': identifier, 'claim': selected.get('claim'),
            'status': 'incomplete' if reasons else 'passed', 'nodes': list(nodes), 'artifacts': list(reports),
            'limitations': selected.get('limitations', ()), 'reasons': reasons})
    unknown = sorted(set(mapping) - set(REQUIREMENTS))
    return {'requirements': rows, 'unknown_requirement_ids': unknown,
        'counts': dict(Counter(row['status'] for row in rows)),
        'status': 'passed' if not unknown and all(row['status'] == 'passed' for row in rows) else 'incomplete'}


def qualify(repository, manifest_path):
    manifest_path = manifest_path.resolve()
    manifest = json.loads(manifest_path.read_text(encoding='utf-8'))
    current_source = source_digest(repository)
    run = manifest.get('test_run', {})
    problems, cases = [], {}
    if run.get('source_before_sha256') != current_source or run.get('source_after_sha256') != current_source:
        problems.append('The regression is not tied to this unchanged source tree.')
    root = manifest_path.parent
    try:
        path = (root / run['junit_path']).resolve()
        if not path.is_relative_to(root) or sha256(path.read_bytes()).hexdigest() != run['junit_sha256']:
            raise ValueError('The exact JUnit report is unavailable or changed.')
        cases = junit_cases(path)
        if set(run.get('collected_nodes', ())) != set(cases) or not cases:
            problems.append('Collected and executed exact node IDs do not reconcile.')
        if any(case['outcome'] in {'failed', 'error'} for case in cases.values()):
            problems.append('The regression contains a failed or errored test.')
    except (OSError, ValueError, KeyError) as error:
        problems.append(str(error))
    artifacts = verify_artifacts(manifest.get('artifacts', {}), root,
        current_source, manifest.get('baseline_source_sha256'))
    report = reconcile_requirements(manifest.get('requirements', {}), cases, artifacts)
    report.update(schema='stratbox.wave-v-traceability/1', source_sha256=current_source,
        manifest_sha256=sha256(manifest_path.read_bytes()).hexdigest(), problems=problems,
        artifacts=artifacts, executed_counts=dict(Counter(case['outcome'] for case in cases.values())),
        skipped_nodes=[case for case in cases.values() if case['outcome'] == 'skipped'])
    if problems:
        report['status'] = 'incomplete'
    return report


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repository', type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument('--manifest', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args(argv)
    report = qualify(args.repository.resolve(), args.manifest)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2, sort_keys=True) + '\n', encoding='utf-8')
    print(json.dumps({key: report[key] for key in ('status', 'counts', 'executed_counts', 'problems')}))
    return report['status'] != 'passed'


if __name__ == '__main__':
    raise SystemExit(main())
