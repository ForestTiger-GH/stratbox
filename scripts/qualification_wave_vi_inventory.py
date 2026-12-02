"""Capture and reconcile every Wave VI record and nested method occurrence.

This structural census is separate from execution and scientific qualification.
Run the same file in an immutable baseline checkout and the selected current
checkout; a disappeared binding never receives an implicit successful removal.
"""
from __future__ import annotations

import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import sys

if __package__:
    from .qualification_evidence import canonical_json, write_evidence
    from .qualification_inventory import _walk_specs, git, source_digest, structural
else:
    from qualification_evidence import canonical_json, write_evidence
    from qualification_inventory import _walk_specs, git, source_digest, structural


def capture(repository, *, commit=None):
    import stratbox
    from stratbox.actions.catalog.assembly import catalog_snapshot

    repository = Path(repository).resolve()
    if not Path(stratbox.__file__).resolve().is_relative_to(repository / 'src'):
        raise ValueError('The imported package is outside the selected source checkout.')
    before = source_digest(repository)
    snapshot = catalog_snapshot()
    records, bindings = [], []
    for domain_id, domain in snapshot.domains.domains.items():
        groups = (('series', domain.series), ('calculation', domain.calculations),
                  ('product', domain.products), ('feed', domain.common.get('publications', {})))
        for kind, values in groups:
            for identifier, record in sorted(values.items()):
                records.append({'domain_id': domain_id, 'kind': kind,
                    'id': identifier, 'contract': structural(record)})
        for owner, specification in _walk_specs(domain, domain_id):
            bindings.append({'owner': owner, 'nested_publication': '.publication.commands.' in owner,
                'method': specification.method.locator, 'contract': structural(specification)})
    after = source_digest(repository)
    actions = [{'id': key, 'kind': value.kind, 'contract': structural(value)}
               for key, value in sorted(snapshot.actions.definitions.items())]
    return {'schema': 'stratbox.wave-vi-inventory/1',
        'status': 'passed' if before == after else 'incomplete',
        'source': {'commit': commit or git(repository, 'rev-parse', 'HEAD'),
            'package_version': stratbox.__version__, 'catalog_identity': snapshot.identity,
            'source_before_sha256': before, 'source_after_sha256': after,
            'unchanged': before == after},
        'records': records, 'bindings': bindings, 'actions': actions,
        'counts': {'records': dict(Counter(row['kind'] for row in records)),
            'domains': len(snapshot.domains.domains), 'actions': len(actions),
            'action_kinds': dict(Counter(row['kind'] for row in actions)),
            'binding_occurrences': len(bindings),
            'nested_binding_occurrences': sum(row['nested_publication'] for row in bindings)},
        'limitations': ['A declared and resolvable method is not executed evidence.',
            'Publisher, historical, environment and workload evidence have independent scope.']}


def read_capture(path):
    import gzip
    path = Path(path)
    value = json.loads(path.read_text(encoding='utf-8'))
    if value.get('report_role') != 'summary':
        return value
    definition = value['full_evidence']
    native = path.with_name(definition['path'])
    compressed = native.read_bytes()
    if sha256(compressed).hexdigest() != definition['sha256']:
        raise ValueError('The compressed census identity differs from its manifest.')
    raw = gzip.decompress(compressed)
    if sha256(raw).hexdigest() != definition['uncompressed_sha256']:
        raise ValueError('The complete census identity differs from its manifest.')
    return json.loads(raw)


def reconcile(baseline, current, *, dispositions=None):
    dispositions = dispositions or {}
    rows, unresolved = [], []
    for group, key_fields in (('records', ('kind', 'id')), ('bindings', ('owner',)),
                              ('actions', ('id',))):
        targets = {tuple(row[key] for key in key_fields): row for row in current[group]}
        for original in baseline[group]:
            key = tuple(original[name] for name in key_fields)
            explicit = dispositions.get('/'.join((group, *key)), {})
            mapped_key = tuple(explicit.get('target', key))
            target = targets.get(mapped_key)
            disposition = ('retained_exact' if target == original else 'adapted_in_place') if target else 'unresolved_removal'
            if target is None and explicit.get('disposition') == 'retired' and explicit.get('reason'):
                disposition = 'retired_with_reason'
            row = {'group': group, 'baseline_key': list(key), 'target_key': list(mapped_key),
                'disposition': disposition, 'reason': explicit.get('reason'),
                'baseline_sha256': sha256(canonical_json(original)).hexdigest(),
                'target_sha256': sha256(canonical_json(target)).hexdigest() if target else None}
            rows.append(row)
            if disposition.startswith('unresolved'):
                unresolved.append(row)
    return {'schema': 'stratbox.wave-vi-migration/1',
        'status': 'passed' if not unresolved and current['source']['unchanged'] else 'incomplete',
        'source': current['source'], 'baseline_source': baseline['source'],
        'entries': rows, 'unresolved': unresolved,
        'counts': {'baseline': baseline['counts'], 'current': current['counts'],
            'dispositions': dict(Counter(row['disposition'] for row in rows)),
            'unresolved': len(unresolved)},
        'limitations': ['Structural reconciliation does not establish scientific equality.',
            'Retired records require an explicit reviewed reason; inferred disappearance is blocking.']}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repository', type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument('--commit')
    parser.add_argument('--baseline', type=Path)
    parser.add_argument('--dispositions', type=Path)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args(argv)
    sys.path.insert(0, str(args.repository.resolve() / 'src'))
    current = capture(args.repository, commit=args.commit)
    report = reconcile(read_capture(args.baseline), current,
        dispositions=json.loads(args.dispositions.read_text()) if args.dispositions else None) if args.baseline else current
    summary = {key: value for key, value in report.items() if key not in {'records', 'bindings', 'actions', 'entries'}}
    write_evidence(args.output, report, summary,
        omissions=('Every complete record, action and nested method occurrence is retained in compressed evidence.',))
    print(json.dumps({key: report[key] for key in ('status', 'counts')}))
    return report['status'] != 'passed'


if __name__ == '__main__':
    raise SystemExit(main())
