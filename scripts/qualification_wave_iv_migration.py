"""Reconcile every baseline action, binding and source symbol with its target.

This is a structural disposition report. Scientific equivalence, actual route
execution and final acceptance require their separately executed evidence.
Unmatched identifiers or unreviewed owner moves remain unresolved.
"""
from __future__ import annotations

import argparse
from collections import Counter
import gzip
from hashlib import sha256
import json
from pathlib import Path

if __package__:
    from .qualification_inventory import source_digest
    from .qualification_evidence import write_evidence
    from .qualification_wave_ii_migration import symbols, resolve_dispositions, resolve_fields
else:
    from qualification_inventory import source_digest
    from qualification_evidence import write_evidence
    from qualification_wave_ii_migration import symbols, resolve_dispositions, resolve_fields


REVIEWED_SYMBOLS = (
    {'old_locator': 'stratbox.core.processing.assessment:_qualified',
        'new_locator': 'stratbox.core.processing.assessment:_qualification',
        'disposition': 'split',
        'notes': 'Actual exact occurrence, scoped qualification and currentness checks have separate functions in the same owner.'},
    *({'old_locator': 'stratbox.core.processing.assessment:' + name,
        'new_locator': None, 'disposition': 'removed',
        'notes': 'The selected action declarations now derive finite route descriptors; no parallel stage-only route truth remains.'}
        for name in ('_ACTION', '_ANCESTORS', '_BYTE_ONLY_STAGES')),
    {'old_locator': 'stratbox.domains.cbr.methods.actions.forms:_period_context',
        'new_locator': 'stratbox.domains.russia.cbr.common.issues:period_context',
        'disposition': 'moved', 'notes': 'One domain period owner supplies diagnostics to forms and lifecycle-aware declarations.'},
    {'old_locator': 'stratbox.domains.cbr.methods.actions.forms:_period',
        'new_locator': 'stratbox.domains.russia.cbr.common.issues:resolve_form_period',
        'disposition': 'replaced', 'notes': 'Selected form period rules resolve qualified YTD issues and verify explicit caller assertions.'},
)


def load_inventory(summary_path):
    summary = json.loads(summary_path.read_text(encoding='utf-8'))
    reference = summary['full_evidence']
    path = (summary_path.parent / reference['path']).resolve()
    if not path.is_relative_to(summary_path.parent.resolve()):
        raise ValueError('Inventory evidence lies outside its declared directory.')
    payload = path.read_bytes()
    if len(payload) != reference['compressed_size'] or sha256(payload).hexdigest() != reference['sha256']:
        raise ValueError('Inventory compressed evidence changed.')
    decoded = gzip.decompress(payload)
    if len(decoded) != reference['uncompressed_size'] or sha256(decoded).hexdigest() != reference['uncompressed_sha256']:
        raise ValueError('Inventory complete evidence changed.')
    return json.loads(decoded)


def contract_rows(before, after, *, key):
    left = {row[key]: row for row in before}
    right = {row[key]: row for row in after}
    rows = []
    for identifier in sorted(left.keys() | right.keys()):
        original, target = left.get(identifier), right.get(identifier)
        if original is None:
            disposition = 'added'
        elif target is None:
            disposition = 'unresolved_removal'
        elif original == target:
            disposition = 'retained_exact'
        else:
            disposition = 'adapted_in_place'
        rows.append({'id': identifier, 'disposition': disposition,
            'baseline_sha256': sha256(json.dumps(original, sort_keys=True).encode()).hexdigest() if original else None,
            'target_sha256': sha256(json.dumps(target, sort_keys=True).encode()).hexdigest() if target else None,
            'baseline': original, 'target': target})
    return rows


def qualify(repository, baseline, baseline_inventory, current_inventory):
    before_source = source_digest(repository)
    before = load_inventory(baseline_inventory)
    after = load_inventory(current_inventory)
    entries, unresolved = resolve_dispositions(symbols(baseline), symbols(repository),
        REVIEWED_SYMBOLS, module_moves={})
    fields, field_unresolved = resolve_fields(entries, symbols(repository), [])
    actions = contract_rows(before['actions'], after['actions'], key='id')
    bindings = contract_rows(before['domain_bindings'], after['domain_bindings'], key='owner')
    types = contract_rows(before['portable_types'], after['portable_types'], key='type_id')
    removed = [row['id'] for row in (*actions, *bindings, *types) if row['disposition'] == 'unresolved_removal']
    stale = (before['source']['source_after_sha256'] != source_digest(baseline)
        or after['source']['source_after_sha256'] != before_source)
    problems = [*unresolved, *field_unresolved,
        *({'id': name, 'reason': 'A baseline catalog contract has no reviewed target.'} for name in removed)]
    if stale:
        problems.append({'reason': 'An inventory does not match the actual selected source tree.'})
    unchanged = before_source == source_digest(repository)
    if not unchanged:
        problems.append({'reason': 'Target source changed during structural reconciliation.'})
    return {'schema': 'stratbox.wave-iv-migration/1', 'status': 'passed' if not problems else 'incomplete',
        'source_sha256': before_source, 'baseline_source_sha256': source_digest(baseline),
        'source_unchanged': unchanged, 'unresolved': problems,
        'symbols': entries, 'fields': fields, 'actions': actions, 'bindings': bindings, 'portable_types': types,
        'counts': {'symbols': dict(Counter(row['disposition'] for row in entries)),
            'fields': len(fields), 'actions': dict(Counter(row['disposition'] for row in actions)),
            'bindings': dict(Counter(row['disposition'] for row in bindings)),
            'portable_types': dict(Counter(row['disposition'] for row in types))},
        'limits': ['An in-place structural disposition does not establish scientific behavioral equivalence.',
            'Contract metadata and imported locators require separately executed actual SDK routes.',
            'Source hashes bind exact implementation trees; prior published test counts establish no final-tree success.']}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repository', type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument('--baseline', type=Path, required=True)
    parser.add_argument('--baseline-inventory', type=Path, required=True)
    parser.add_argument('--current-inventory', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args(argv)
    report = qualify(args.repository.resolve(), args.baseline.resolve(),
        args.baseline_inventory.resolve(), args.current_inventory.resolve())
    summary = {key: value for key, value in report.items()
        if key not in {'symbols', 'fields', 'actions', 'bindings', 'portable_types'}}
    write_evidence(args.output, report, summary, omissions=(
        'Full exact symbol, field, action, binding and portable contract dispositions are in compressed evidence.',))
    print(json.dumps({key: report[key] for key in ('status', 'counts', 'unresolved')}))
    return report['status'] != 'passed'


if __name__ == '__main__':
    raise SystemExit(main())
