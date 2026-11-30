"""Verify every baseline function/class disposition against real target symbols.

Reviewed maps select semantic owners. Exact unchanged locators and nested
symbols under a reviewed moved owner are derived mechanically. An unmatched
symbol remains unresolved; name similarity never establishes a disposition.
"""
from __future__ import annotations

import argparse
import ast
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path

if __package__:
    from .qualification_inventory import git, source_digest
    from .qualification_evidence import write_evidence
else:
    from qualification_inventory import git, source_digest
    from qualification_evidence import write_evidence


MODULE_MOVES = {
    'stratbox.core.execution.admission': 'stratbox.core.execution.admission.plans',
    'stratbox.core.execution.binding': 'stratbox.core.execution.admission.binding',
    'stratbox.core.execution.owned_values': 'stratbox.core.execution.values.owned',
    'stratbox.core.execution.code_identity': 'stratbox.core.execution.values.identity',
    'stratbox.core.execution.boundary_accounting': 'stratbox.core.execution.runner.accounting',
    'stratbox.core.execution.accepted_values': 'stratbox.core.execution.acceptance.records',
    'stratbox.core.execution.output_uses': 'stratbox.core.execution.acceptance.uses',
    'stratbox.core.execution.members': 'stratbox.core.execution.graph.members',
    'stratbox.core.execution.observers': 'stratbox.core.observability.observers',
    'stratbox.core.execution.effect_state': 'stratbox.core.effects.state.persistent',
    'stratbox.core.execution.effect_evidence': 'stratbox.core.effects.evidence',
}


def symbols(repository):
    source = repository / 'src'
    result = {}
    for path in sorted((source / 'stratbox').rglob('*.py')):
        module = '.'.join(path.relative_to(source).with_suffix('').parts).removesuffix('.__init__')
        tree = ast.parse(path.read_text(encoding='utf-8'), filename=str(path))
        parents = {child: parent for parent in ast.walk(tree) for child in ast.iter_child_nodes(parent)}
        for node in ast.walk(tree):
            if not isinstance(node, (ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)):
                continue
            names, parent = [node.name], node
            while parent in parents:
                parent = parents[parent]
                if isinstance(parent, (ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)):
                    names.append(parent.name)
            fields = set()
            if isinstance(node, ast.ClassDef):
                fields.update(item.target.id for item in node.body
                    if isinstance(item, ast.AnnAssign) and isinstance(item.target, ast.Name))
                fields.update(item.attr for item in ast.walk(node)
                    if isinstance(item, ast.Attribute) and isinstance(item.ctx, ast.Store)
                    and isinstance(item.value, ast.Name) and item.value.id == 'self')
            locator = module + ':' + '.'.join(reversed(names))
            record = {'path': path.relative_to(repository).as_posix(),
                'line': node.lineno, 'kind': 'class' if isinstance(node, ast.ClassDef) else 'function',
                'body_sha256': sha256(ast.dump(node, include_attributes=False).encode()).hexdigest(),
                'fields': sorted(fields)}
            if locator in result:
                previous = result[locator]
                previous.setdefault('alternate_definitions', []).append(record)
                previous['body_sha256'] = sha256((previous['body_sha256'] + record['body_sha256']).encode()).hexdigest()
            else:
                result[locator] = record
        # Named constants participate only when a reviewed ledger mentions them.
        for node in tree.body:
            targets = node.targets if isinstance(node, ast.Assign) else (node.target,) if isinstance(node, ast.AnnAssign) else ()
            for target in targets:
                if isinstance(target, ast.Name):
                    result.setdefault(module + ':' + target.id, {'path': path.relative_to(repository).as_posix(),
                        'line': node.lineno, 'kind': 'constant',
                        'body_sha256': sha256(ast.dump(node, include_attributes=False).encode()).hexdigest(), 'fields': []})
    return result


def resolve_dispositions(before, after, reviewed, *, module_moves=MODULE_MOVES):
    entries, unresolved = [], []
    mapping = {row['old_locator']: row for row in reviewed}
    for locator, original in sorted(before.items()):
        if original['kind'] == 'constant' and locator not in mapping:
            continue
        if locator in mapping:
            row = {key: value for key, value in mapping[locator].items() if key != 'candidates'}
            row['basis'] = 'reviewed explicit owner'
        elif locator in after:
            unchanged = original['body_sha256'] == after[locator]['body_sha256']
            row = {'old_locator': locator, 'new_locator': locator,
                'disposition': 'unchanged' if unchanged else 'retained',
                'notes': 'Exact AST retained.' if unchanged else 'Existing semantic owner retained; implementation adapted in place.',
                'basis': 'same declared locator'}
        else:
            row = None
            for parent in sorted(mapping, key=len, reverse=True):
                explicit = mapping[parent]
                if locator.startswith(parent + '.') and explicit.get('new_locator'):
                    candidate = explicit['new_locator'] + locator[len(parent):]
                    if candidate in after:
                        row = {'old_locator': locator, 'new_locator': candidate,
                            'disposition': 'moved', 'notes': 'Nested symbol under the reviewed owner.',
                            'basis': 'reviewed enclosing symbol'}
                        break
            if row is None:
                module, name = locator.split(':', 1)
                candidate = module_moves.get(module, '') + ':' + name
                if candidate in after:
                    row = {'old_locator': locator, 'new_locator': candidate,
                        'disposition': 'moved', 'notes': 'Exact symbol in the reviewed module move.',
                        'basis': 'reviewed module owner'}
            if row is None:
                row = {'old_locator': locator, 'new_locator': None, 'disposition': 'unresolved',
                    'notes': '', 'basis': 'no reviewed replacement'}
        destination = row.get('new_locator')
        if row['disposition'] == 'removed':
            valid = destination is None and bool(row.get('notes', '').strip())
        else:
            valid = destination in after and row['disposition'] in {
                'unchanged', 'retained', 'moved', 'integrated', 'preserved',
                'consolidated', 'replaced', 'split', 'removed_as_duplicate'}
        if not valid:
            unresolved.append({'old_locator': locator, 'new_locator': destination,
                'reason': 'Missing target definition or explicit removal rationale'})
        row.update(old_symbol=original, new_symbol=after.get(destination), validated=valid)
        entries.append(row)
    for locator in sorted(set(mapping) - set(before)):
        unresolved.append({'old_locator': locator, 'reason': 'Reviewed source symbol is absent from the baseline'})
    return entries, unresolved


def resolve_fields(entries, after, reviewed):
    """Keep explicit state moves separate from function-level delegation."""
    mapping = {row['old_field']: row for row in reviewed}
    fields, unresolved = [], []
    for entry in entries:
        if entry['old_symbol']['kind'] != 'class':
            continue
        for name in entry['old_symbol']['fields']:
            identifier = entry['old_locator'] + '@' + name
            if identifier in mapping:
                row = dict(mapping[identifier])
            else:
                row = {'old_field': identifier, 'new_owner': entry['new_locator'],
                    'new_field': name, 'disposition': 'retained',
                    'notes': 'The field remains in its qualified class owner.'}
            target = after.get(row['new_owner'])
            valid = target is not None and (row['new_field'] in target['fields']
                if row.get('new_field') is not None else bool(row.get('notes')) and row['disposition'] in {'integrated', 'replaced_by_ports'})
            row['validated'] = valid
            if not valid:
                unresolved.append({'old_field': identifier, 'reason': 'State field has no validated target owner or explicit port replacement'})
            fields.append(row)
    observed = {row['old_field'] for row in fields}
    unresolved.extend({'old_field': identifier, 'reason': 'Reviewed state field is absent from baseline'}
        for identifier in sorted(set(mapping) - observed))
    return fields, unresolved


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--baseline', type=Path, required=True)
    parser.add_argument('--repository', type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument('--mapping', type=Path, action='append', default=[])
    parser.add_argument('--state-mapping', type=Path)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args(argv)
    before_digest, after_digest = source_digest(args.baseline), source_digest(args.repository)
    reviewed, provenance, conflicts = {}, [], []
    baseline = git(args.baseline, 'rev-parse', 'HEAD')
    for path in args.mapping:
        document = json.loads(path.read_text())
        if document.get('baseline') != baseline:
            raise ValueError('The reviewed mapping selects a different baseline: ' + str(path))
        provenance.append({'path': path.name, 'sha256': sha256(path.read_bytes()).hexdigest(), 'rows': len(document['rows'])})
        for row in document['rows']:
            old = row['old_locator']
            if old in reviewed and (row.get('new_locator'), row['disposition']) != (reviewed[old].get('new_locator'), reviewed[old]['disposition']):
                conflicts.append({'old_locator': old, 'reason': 'Conflicting reviewed dispositions', 'rows': [reviewed[old], row]})
            reviewed[old] = row
    original, target = symbols(args.baseline), symbols(args.repository)
    entries, unresolved = resolve_dispositions(original, target, list(reviewed.values()))
    unresolved.extend(conflicts)
    state_review = json.loads(args.state_mapping.read_text()) if args.state_mapping else {'fields': []}
    if args.state_mapping and state_review.get('baseline') != baseline:
        raise ValueError('The reviewed state map selects a different baseline')
    state_fields, state_unresolved = resolve_fields(entries, target, state_review['fields'])
    unresolved.extend(state_unresolved)
    stable = before_digest == source_digest(args.baseline) and after_digest == source_digest(args.repository)
    if not stable:
        unresolved.append({'reason': 'Source changed during migration qualification'})
    report = {'schema': 'stratbox.functional-core-migration/1',
        'baseline': {'commit': baseline, 'source_sha256': before_digest},
        'target': {'commit': git(args.repository, 'rev-parse', 'HEAD'), 'source_sha256': after_digest},
        'source_unchanged': stable, 'reviewed_maps': provenance,
        'module_moves': MODULE_MOVES, 'entries': entries, 'state_fields': state_fields, 'unresolved': unresolved,
        'counts': dict(Counter(row['disposition'] for row in entries)),
        'status': 'passed' if not unresolved else 'incomplete',
        'limits': ['AST target existence verifies migration completeness; behavior is qualified by separate executed tests.',
            'A retained symbol is not proof that its implementation is textually or semantically unchanged.',
            'Constants without a reviewed move are represented by the complete source inventory.']}
    summary = {key: value for key, value in report.items() if key not in {'entries', 'state_fields'}}
    summary['entries'] = len(entries)
    summary['state_fields'] = len(state_fields)
    write_evidence(args.output, report, summary, omissions=('Full per-symbol source/target dispositions are retained in compressed evidence.',))
    print(json.dumps({'output': str(args.output), 'status': report['status'], 'counts': report['counts'], 'unresolved': unresolved}))
    return int(bool(unresolved))


if __name__ == '__main__':
    raise SystemExit(main())
