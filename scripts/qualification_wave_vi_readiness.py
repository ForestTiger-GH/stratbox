"""Publish segmented, source-bound readiness without creating a runtime registry."""
from __future__ import annotations

import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import sys

if __package__:
    from .qualification_inventory import source_digest, structural
    from .qualification_wave_ii_traceability import junit_cases
else:
    from qualification_inventory import source_digest, structural
    from qualification_wave_ii_traceability import junit_cases


def controlled_evidence(repository, manifest_path):
    """Admit only exact JUnit assertions for explicitly reviewed binding scopes.

This input route deliberately cannot label controlled fixtures as publisher,
historical or measured operational evidence.
    """
    from stratbox.actions.catalog.assembly import catalog_snapshot
    from stratbox.actions.model.immutable import fingerprint
    from stratbox.domains.readiness import BindingVerification
    manifest_path = manifest_path.resolve()
    manifest = json.loads(manifest_path.read_text(encoding='utf-8'))
    snapshot, digest = catalog_snapshot(), source_digest(repository)
    if (manifest.get('source_before_sha256') != digest or manifest.get('source_after_sha256') != digest
            or manifest.get('catalog_identity') != snapshot.identity):
        raise ValueError('Controlled readiness evidence belongs to another source or catalog.')
    path = (manifest_path.parent / manifest['junit_path']).resolve()
    if not path.is_relative_to(manifest_path.parent) or sha256(path.read_bytes()).hexdigest() != manifest['junit_sha256']:
        raise ValueError('Controlled readiness evidence has a missing or changed exact JUnit artifact.')
    cases, result = junit_cases(path), []
    for row in manifest.get('bindings', ()):
        if row.get('reviewed') is not True or not row.get('nodes'):
            raise ValueError('A binding requires explicit reviewed exact-node assertions.')
        nodes = tuple(row['nodes'])
        outcomes = [cases.get(node, {}).get('outcome') for node in nodes]
        assertion = ('passed' if all(outcome == 'passed' for outcome in outcomes) else
            'failed' if any(outcome in {'failed', 'error'} for outcome in outcomes) else
            'skipped' if all(outcome in {'passed', 'skipped'} for outcome in outcomes)
                and 'skipped' in outcomes else 'not_run')
        record = snapshot.domains.get(row['target_id'])
        if row.get('occurrence', 'record') == 'publication':
            record = record.publication
        specification = record.commands[row['action_id']]
        result.append(BindingVerification(row['target_id'], row['action_id'], snapshot.identity,
            digest, fingerprint(specification), row['scope'], 'controlled', assertion,
            row['execution_outcome'] if assertion == 'passed' else 'not_run', nodes,
            qualification_outcome=row.get('qualification_outcome', 'not_assessed')
                if assertion == 'passed' else 'not_assessed',
            occurrence=row.get('occurrence', 'record')))
    return tuple(result)


def build(repository, output, *, evidence=(), resolve_methods=True):
    from stratbox.actions.catalog.assembly import catalog_snapshot
    from stratbox.domains.readiness import readiness_rows

    before = source_digest(repository)
    snapshot = catalog_snapshot()
    output.mkdir(parents=True, exist_ok=True)
    domains = {}
    for domain_id in sorted(snapshot.domains.domains):
        rows = [structural(row) for row in readiness_rows(snapshot, source_digest=before,
            evidence=evidence, resolve_methods=resolve_methods, domain_id=domain_id)]
        families = {}
        for row in rows:
            family = '.'.join(row['target_id'].split('.')[:2])
            families.setdefault(family, []).append(row)
        files = []
        for family, members in sorted(families.items()):
            directory = output / domain_id
            directory.mkdir(exist_ok=True)
            path = directory / (family + '.json')
            path.write_text(json.dumps({'schema': 'stratbox.wave-vi-readiness/1',
                'source_digest': before, 'catalog_identity': snapshot.identity,
                'domain_id': domain_id, 'family_id': family, 'rows': members},
                indent=2, sort_keys=True) + '\n', encoding='utf-8')
            files.append({'path': path.relative_to(output).as_posix(),
                'sha256': sha256(path.read_bytes()).hexdigest(), 'rows': len(members)})
        dimensions = ('implementation', 'composition', 'applicability', 'controlled_verification',
            'publisher_verification', 'environment', 'operational_verification', 'execution_outcome')
        domains[domain_id] = {'rows': len(rows), 'files': files,
            'dimensions': {key: dict(Counter(row[key] for row in rows)) for key in dimensions}}
    after = source_digest(repository)
    report = {'schema': 'stratbox.wave-vi-readiness-summary/1',
        'status': 'passed' if before == after else 'incomplete',
        'source_digest': before, 'source_after_digest': after, 'source_unchanged': before == after,
        'catalog_identity': snapshot.identity, 'domains': domains,
        'total_rows': sum(row['rows'] for row in domains.values()),
        'limitations': ['A successful report means the projection was produced consistently.',
            'Method resolution is not publisher or positive scientific qualification.',
            'Only exact scoped executions can fill evidence dimensions; declaration rows remain unqualified.']}
    (output / 'summary.json').write_text(json.dumps(report, indent=2, sort_keys=True) + '\n', encoding='utf-8')
    return report


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repository', type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument('--output-dir', type=Path, required=True)
    parser.add_argument('--skip-method-resolution', action='store_true')
    parser.add_argument('--controlled-evidence', type=Path)
    args = parser.parse_args(argv)
    sys.path.insert(0, str(args.repository.resolve() / 'src'))
    report = build(args.repository.resolve(), args.output_dir.resolve(),
        evidence=controlled_evidence(args.repository.resolve(), args.controlled_evidence)
            if args.controlled_evidence else (),
        resolve_methods=not args.skip_method_resolution)
    print(json.dumps({key: report[key] for key in ('status', 'total_rows', 'source_unchanged')}))
    return report['status'] != 'passed'


if __name__ == '__main__':
    raise SystemExit(main())
