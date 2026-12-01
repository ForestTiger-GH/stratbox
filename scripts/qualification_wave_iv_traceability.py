"""Reconcile reviewed lifecycle requirements with exact executed evidence.

A test reference is not an execution result. Missing requirements, skipped
mandatory nodes, changed source, incomplete measurements and unreviewed claims
remain blocking. The report never infers scientific coverage from a file name.
"""
from __future__ import annotations

import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import sys

if __package__:
    from .qualification_inventory import source_digest
    from .qualification_wave_ii_traceability import junit_cases
else:
    from qualification_inventory import source_digest
    from qualification_wave_ii_traceability import junit_cases


REQUIREMENTS = {
    **{f'DL-Q{index:02d}': title for index, title in enumerate((
        'Orthogonal states', 'Exact identities', 'Portable contracts',
        'Model invariants', 'Catalog rule binding', 'Independent temporal axes',
        'Calendar transitions', 'Due semantics', 'Transport semantics',
        'Independent source expectation', 'Revision ordering', 'As-of history',
        'Form 102 calendar', 'Form 102 measurement period', 'Forms strictness',
        'Carrier equivalence', 'Physical and logical source-use separation',
        'Corrupt and unsupported material', 'Archive and document lineage',
        'DBF preservation', 'Complete and selected scopes',
        'Closed empty and unknown membership', 'Expected and actual phases',
        'Exact coverage', 'Large membership proof', 'Composite coverage',
        'Claim competence', 'Atomic claims', 'Forged authority refusal',
        'Actual operand applicability', 'Conditional use',
        'Comparable calculations', 'Scientific exceptions', 'SORS strictness',
        'Actual consumed basis manifest', 'Exact dependency graph',
        'Non-data basis index', 'New expected member impact',
        'Change classification', 'Bounded impact traversal',
        'Cut and cursor integrity', 'Currentness semantics',
        'Invalidation and retirement', 'Concurrent change', 'Selective reuse',
        'Qualified late entrance', 'Reprocessing decisions',
        'Presentation and destination changes', 'Unknown effect reconciliation',
        'Finite refresh', 'Compact canonical facts', 'Normalized state',
        'Failure and quota', 'Idempotence', 'Recovery', 'Retention',
        'Diagnostics', 'Observers and notifications', 'Bounded SDK pages',
        'Complete action adoption', 'Complete domain adoption',
        'Safe format cutover', 'Architecture and installed package',
        'Final regression and measured costs',
    ), 1)},
    **{f'DL-I{index:02d}': title for index, title in enumerate((
        'Pure immutable shared contracts', 'Competent domain rules',
        'One catalog snapshot and execution path', 'Neutral generic core',
        'Distinct physical, scientific and accepted identities',
        'No authority from stage or flags', 'Independent expected membership',
        'Independent temporal axes', 'No invented scientific facts',
        'Method applicability from actual operands',
        'Conditional assumptions remain visible', 'Atomic exact commitment',
        'Immutable historical accepted facts', 'Verified currentness horizon',
        'Bounded actual dependency impact', 'Independent effect certainty',
        'Reconcile unresolved effects before mutation', 'Compact normalized state',
        'Bounded lifecycle operations', 'Retention and writer fencing',
        'Optional observer isolation', 'Complete target contract adoption',
        'Retained scientific and SORS guarantees', 'Exact executed evidence',
    ), 1)},
    **{f'DL-P{index:02d}': title for index, title in enumerate((
        'Calendar enumeration through 10000 issues',
        '15000 observations with up to 4000 source uses',
        'Coverage through 100000 observations',
        'Million-row numerical carrier and explicit mapping disposition',
        'Basis use cardinality through 4000',
        'Impact fanout through 10000 and depth through 1000',
        '120 durable lifecycle cycles and cold restart',
        '10000-member Map Repeat Dispatch Collect',
        'Finite mixed multi-issue refresh', '15000-row KEP2-style product route',
        'Cold bounded indexed queries among unrelated records',
        'Lifecycle quota, recovery and lost acknowledgement',
    ), 1)},
    **{f'D{index:02d}': title for index, title in enumerate((
        'Baseline and scope', 'Canonical semantic contracts',
        'Publications and temporal rules', 'Intake and materials',
        'Expected membership and coverage', 'Qualifications and applicability',
        'Basis impact currentness invalidation', 'Selective processing',
        'Complete action adoption', 'Complete domain adoption',
        'SDK diagnostics facts notifications', 'Cleanup and format cutover',
        'Final qualification',
    ))},
}


def reconcile_requirements(mapping, cases, artifacts, *, source_sha256):
    """Require a reviewed scope and actual exact-node or artifact evidence."""
    unknown = sorted(set(mapping) - set(REQUIREMENTS))
    rows = []
    for identifier, title in REQUIREMENTS.items():
        record = mapping.get(identifier, {})
        reasons = []
        nodes = tuple(record.get('nodes', ()))
        names = tuple(record.get('artifacts', ()))
        if record.get('reviewed') is not True or not record.get('claim', '').strip():
            reasons.append('The substantive claim and evidence scope require review.')
        if not nodes and not names:
            reasons.append('No executed evidence is bound to this requirement.')
        if len(set(nodes)) != len(nodes) or len(set(names)) != len(names):
            reasons.append('Duplicate evidence references are not independent checks.')
        for node in nodes:
            actual = cases.get(node)
            if actual is None:
                reasons.append('Missing executed node: ' + node)
            elif actual['outcome'] != 'passed':
                reasons.append(actual['outcome'] + ' mandatory node: ' + node)
        for name in names:
            artifact = artifacts.get(name)
            if artifact is None:
                reasons.append('Missing artifact: ' + name)
            elif artifact.get('verified') is not True:
                reasons.append('Unverified artifact: ' + name)
            elif artifact.get('source_sha256') != source_sha256:
                reasons.append('Artifact belongs to a different source tree: ' + name)
            elif artifact.get('status') != 'passed':
                reasons.append('Incomplete or failed artifact: ' + name)
        # A performance gate needs measured evidence, even when its safety
        # assertions are also represented by unit or integration tests.
        if identifier.startswith('DL-P') and not any(
                artifacts.get(name, {}).get('measurement') is True for name in names):
            reasons.append('No measured workload artifact is bound to this scale gate.')
        if record.get('open_scopes'):
            reasons.extend('Open required scope: ' + str(item) for item in record['open_scopes'])
        rows.append({'id': identifier, 'title': title,
            'status': 'passed' if not reasons else 'incomplete',
            'claim': record.get('claim'), 'nodes': list(nodes),
            'artifacts': list(names), 'limitations': record.get('limitations', []),
            'reasons': reasons})
    return {'requirements': rows, 'unknown_requirement_ids': unknown,
        'counts': dict(Counter(row['status'] for row in rows)),
        'status': 'passed' if not unknown and all(
            row['status'] == 'passed' for row in rows) else 'incomplete'}


def verify_artifacts(definitions, root):
    artifacts = {}
    for name, row in definitions.items():
        item = dict(row)
        path = (root / row['path']).resolve()
        try:
            if not path.is_relative_to(root.resolve()) or not path.is_file():
                raise ValueError('Evidence path is unavailable or outside its manifest directory.')
            actual = sha256(path.read_bytes()).hexdigest()
            item['verified'] = actual == row.get('sha256')
            if not item['verified']:
                item['reason'] = 'Evidence content hash mismatch.'
            if item['verified'] and path.suffix == '.json':
                report = json.loads(path.read_text(encoding='utf-8'))
                if not isinstance(report, dict):
                    raise ValueError('A qualification report must be a JSON object.')
                reported_status = report.get('status', report.get('result'))
                if reported_status != row.get('status'):
                    raise ValueError('The artifact report does not establish its declared outcome.')
                reported_source = report
                for part in row.get('source_field', 'source_sha256').split('/'):
                    reported_source = reported_source[part]
                if reported_source != row.get('source_sha256'):
                    raise ValueError('The artifact report does not bind its declared source tree.')
        except (OSError, ValueError) as error:
            item.update(verified=False, reason=str(error))
        except (KeyError, TypeError):
            item.update(verified=False, reason='The artifact report has no declared exact source binding.')
        artifacts[name] = item
    return artifacts


def qualify(repository, manifest_path):
    manifest = json.loads(manifest_path.read_text(encoding='utf-8'))
    current_source = source_digest(repository)
    run = manifest.get('test_run', {})
    problems = []
    if run.get('source_before_sha256') != current_source or run.get('source_after_sha256') != current_source:
        problems.append('The test run is not tied to this unchanged exact source tree.')
    artifacts = verify_artifacts(manifest.get('artifacts', {}), manifest_path.parent)
    cases = {}
    junit = (manifest_path.parent / run.get('junit_path', '')).resolve()
    if not junit.is_relative_to(manifest_path.parent.resolve()) or not junit.is_file():
        problems.append('The exact JUnit execution report is missing.')
    elif sha256(junit.read_bytes()).hexdigest() != run.get('junit_sha256'):
        problems.append('The JUnit execution report has changed.')
    else:
        cases = junit_cases(junit)
        collected = set(run.get('collected_nodes', ()))
        if not collected or collected != set(cases):
            problems.append('Collected and executed exact node IDs do not reconcile.')
        if any(case['outcome'] in {'failed', 'error'} for case in cases.values()):
            problems.append('The executed test report contains failures or errors.')
    report = reconcile_requirements(manifest.get('requirements', {}), cases, artifacts,
        source_sha256=current_source)
    report.update(schema='stratbox.wave-iv-traceability/1', source_sha256=current_source,
        manifest_sha256=sha256(manifest_path.read_bytes()).hexdigest(),
        problems=problems, artifacts=artifacts, executed_counts=dict(Counter(
            case['outcome'] for case in cases.values())))
    if problems:
        report['status'] = 'incomplete'
    return report


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repository', type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument('--manifest', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args(argv)
    report = qualify(args.repository.resolve(), args.manifest.resolve())
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2, sort_keys=True) + '\n', encoding='utf-8')
    print(json.dumps({key: report[key] for key in ('status', 'counts', 'executed_counts', 'problems')}))
    return report['status'] != 'passed'


if __name__ == '__main__':
    raise SystemExit(main())
