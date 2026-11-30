"""Account for every published action, domain binding, type and error contract.

Inputs are independently captured executable inventories. Complete differences
remain in the evidence, including admitted new output policies and diagnostic
owner/prose changes. Unexpected semantic changes keep the gate incomplete.
"""
from __future__ import annotations

import argparse
from collections import Counter
import gzip
from hashlib import sha256
import json
from pathlib import Path

if __package__:
    from .compare_prepared_plans import differences
    from .qualification_evidence import write_evidence
else:
    from compare_prepared_plans import differences
    from qualification_evidence import write_evidence


ADDED_ERRORS = frozenset({'material.logical_input_required',
    'material.logical_output_invalid', 'material.logical_output_policy_invalid',
    'material.logical_request_required', 'source_state.output_authority_invalid'})


def inventory(path):
    document = json.loads(path.read_text())
    if 'full_evidence' in document:
        metadata = document['full_evidence']
        payload = (path.parent / metadata['path']).read_bytes()
        if sha256(payload).hexdigest() != metadata['sha256']:
            raise ValueError('Inventory evidence hash mismatch: ' + str(path))
        document = json.loads(gzip.decompress(payload))
    return document.get('runtime_contracts', document)


def compare_rows(before, after, key, *, classify=None):
    old, new = {row[key]: row for row in before}, {row[key]: row for row in after}
    if len(old) != len(before) or len(new) != len(after):
        raise ValueError('Duplicate contract inventory key: ' + key)
    result = []
    for identifier in sorted(old.keys() | new.keys()):
        delta = differences(old.get(identifier), new.get(identifier))
        for change in delta:
            change['disposition'] = classify(identifier, change) if classify else None
        result.append({'id': identifier, 'disposition': 'preserved' if not delta else
            'explained_change' if all(row['disposition'] for row in delta) else 'unresolved',
            'differences': delta})
    return result


def action_change(identifier, change):
    if (change['path'] == '/contract/logical_output' and change['before'] is None
            and isinstance(change['after'], dict)
            and change['after'].get('type') == 'LogicalOutputPolicy'):
        return 'Added sealed declarative logical-output and evidence-authority policy; its complete value is retained.'
    if (identifier == 'command.notification.reconcile' and change == {
            'path': '/contract/effects', 'before': [], 'after': ['notification.deliver']}):
        return 'Receipt reconciliation now admits the existing notification effect kind before scoped provider observation; it does not resend.'
    return None


def error_change(identifier, change):
    if change['path'] in {'/definition/owner', '/definition/description'}:
        return 'Diagnostic owner and explanatory prose follow the actual implementation move; code, category, severity, retry, disclosure and context schema remain separately compared.'
    if identifier in ADDED_ERRORS and change['path'] == '' and change['before'] is None:
        return 'Explicit failure contract for logical attribution or malformed durable output-authority metadata.'
    return None


def compare(before, after):
    rows = {
        'actions': compare_rows(before['actions'], after['actions'], 'id', classify=action_change),
        'domain_bindings': compare_rows(before['domain_bindings'], after['domain_bindings'], 'owner'),
        'domains': compare_rows([{'id': key, 'contract': value} for key, value in before['domains'].items()],
            [{'id': key, 'contract': value} for key, value in after['domains'].items()], 'id'),
        'portable_types': compare_rows(before['portable_types'], after['portable_types'], 'type_id'),
        'errors': compare_rows([{'id': row['definition']['code'], 'definition': row['definition']} for row in before['error_definitions']],
            [{'id': row['definition']['code'], 'definition': row['definition']} for row in after['error_definitions']], 'id', classify=error_change),
        'locators': compare_rows(before['locator_qualification'], after['locator_qualification'], 'locator'),
    }
    unresolved = [{'inventory': name, **row} for name, entries in rows.items()
        for row in entries if row['disposition'] == 'unresolved']
    for stage, capture in (('baseline', before), ('target', after)):
        if capture['counts']['violations'] or not capture['source']['unchanged']:
            unresolved.append({'inventory': stage, 'reason': 'Input inventory is not a stable qualified capture'})
    domain_counts = {name: {kind: sum(len(domain.get(kind, {})) for domain in capture['domains'].values())
        for kind in ('series', 'calculations', 'products')} for name, capture in (('baseline', before), ('target', after))}
    return {'schema': 'stratbox.functional-core-contract-dispositions/1',
        'baseline': before['source'], 'target': after['source'], 'domain_counts': domain_counts,
        'counts': {name: dict(Counter(row['disposition'] for row in entries)) for name, entries in rows.items()},
        'entries': rows, 'unresolved': unresolved, 'status': 'passed' if not unresolved else 'incomplete',
        'limits': ['Published contract equivalence does not replace execution or scientific fixtures.',
            'Error owner/prose changes remain visible; no failure condition is claimed executed from a static reference.',
            'All new policy values remain present; they are not removed to manufacture identity equality.']}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--baseline', type=Path, required=True)
    parser.add_argument('--current', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args(argv)
    report = compare(inventory(args.baseline), inventory(args.current))
    summary = {key: value for key, value in report.items() if key != 'entries'}
    write_evidence(args.output, report, summary,
        omissions=('Every action, binding, domain, portable type, error and locator disposition is retained in compressed evidence.',))
    print(json.dumps({'output': str(args.output), 'status': report['status'],
        'counts': report['counts'], 'unresolved': len(report['unresolved'])}))
    return int(bool(report['unresolved']))


if __name__ == '__main__':
    raise SystemExit(main())
