"""Reconcile the frozen Wave V baseline with the actual selected source catalog.

Every baseline Action and ProductSpec receives an explicit target disposition.
The report verifies compressed baseline evidence, records complete contracts,
scans maintained caller references and binds all findings to source/file hashes.
It establishes structural migration, not scientific execution equivalence.
"""
from __future__ import annotations

import argparse
import ast
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import re

if __package__:
    from .qualification_evidence import canonical_json, write_evidence
    from .qualification_inventory import git, source_digest, structural
    from .qualification_wave_iv_migration import load_inventory
else:
    from qualification_evidence import canonical_json, write_evidence
    from qualification_inventory import git, source_digest, structural
    from qualification_wave_iv_migration import load_inventory


BASELINE = ('_mw/epochs-001-strategy-box-development/work/release-0-33/'
            'wave-v/baseline/inventory.json')
ACTION_RENAMES = {
    'operation.product.publish': 'operation.product.retain',
    'operation.archive.publish': 'operation.archive.retain',
}
PRODUCT_MERGES = {'rosstat.kep2.monthly.xlsx': 'rosstat.kep2.monthly'}
RETIRED_PHYSICAL_IDENTIFIERS = frozenset({
    'publication.write', 'storage.state_conflict', 'effect.conditional_publication_evidence_required',
})
ACTION_CHANGES = {
    'command.release.assemble': (
        'replaced_in_place',
        'Independent requirements and exact accepted member bindings produce a logical candidate, manifest and coverage.'),
    'command.release.publish': (
        'replaced_in_place',
        'Canonical conditional publication replaces physical JSON writing; command.release.materialize_manifest owns the explicit physical export.'),
    'operation.release.publish': (
        'replaced_in_place',
        'An accepted edition and exact token are bound into an immutable intent before canonical publication.'),
    'scenario.release.publish': (
        'replaced_in_place',
        'The scenario composes the standard canonical publication operation through the existing hierarchy.'),
    'cascade.analysis.release': (
        'replaced_in_place',
        'Explicit scenario branches form exact members, then satisfy independent build requirements before publication.'),
    'scenario.analysis.prepare': (
        'adapted_in_place',
        'Explicit analysis, retain or managed formation selects the requested ordinary operation.'),
    'operation.processing.apply': (
        'adapted_in_place',
        'The common finite processing mechanism accepts product work and exact prior output bindings.'),
}
HISTORICAL_REFERENCE_FILES = {
    'scripts/qualification_wave_v_migration.py': 'Explicit old-to-current migration definitions.',
    'scripts/compare_prepared_plans.py': 'Isolated comparison with an actual historical checkout.',
    'scripts/benchmark_product_lifecycle.py': 'The explicit baseline-only one-shot comparison executes the retired identifier in the selected historical source process.',
    'tests/product_domain_fixtures.py': 'Explicit twelve-baseline-to-eleven-current scientific fixture mapping.',
}
MIGRATION_GUIDE = 'docs/current-how/product-lifecycle.md'
HISTORICAL_DOCUMENT = re.compile(r'^core-0-\d+(?:-|\.)')


def identity(value):
    return sha256(canonical_json(value)).hexdigest()


def _ancestors(node, parents):
    while node in parents:
        node = parents[node]
        yield node


def _expected_rejection(ancestors):
    return any(isinstance(node, ast.With) and any(
        isinstance(item.context_expr, ast.Call)
        and ast.unparse(item.context_expr.func).endswith('raises')
        for item in node.items) for node in ancestors)


def _caller_files(repository):
    paths = []
    for owner in ('src', 'examples', 'tests', 'scripts'):
        paths.extend(path for path in (repository / owner).rglob('*.py')
                     if '__pycache__' not in path.parts)
    paths.append(repository / 'README.md')
    paths.extend(path for path in (repository / 'docs/current-how').glob('*.md')
                 if not HISTORICAL_DOCUMENT.match(path.name))
    return tuple(sorted(set(paths)))


def _file_manifest(repository, paths):
    return [{'path': path.relative_to(repository).as_posix(),
             'bytes': path.stat().st_size, 'sha256': sha256(path.read_bytes()).hexdigest()}
            for path in paths]


def scan_callers(repository, action_ids, product_ids, profile_ids):
    """Retain literal sites, including explicitly reviewed negative references."""
    paths = _caller_files(repository)
    before = _file_manifest(repository, paths)
    retired = set(ACTION_RENAMES) | set(PRODUCT_MERGES) | RETIRED_PHYSICAL_IDENTIFIERS
    selected = set(action_ids) | set(product_ids) | retired
    references, violations = [], []
    for path in paths:
        relative = path.relative_to(repository).as_posix()
        source = path.read_text(encoding='utf-8')
        if path.suffix == '.md':
            for line, text in enumerate(source.splitlines(), start=1):
                for value in sorted(retired):
                    if value not in text:
                        continue
                    disposition = ('migration_documentation' if relative == MIGRATION_GUIDE
                                   else 'representation_profile_documentation'
                                   if value in profile_ids and 'profile' in text.lower()
                                   else 'unresolved_retired_documentation')
                    record = {'path': relative, 'line': line, 'identifier': value,
                              'disposition': disposition, 'expression': text.strip()}
                    references.append(record)
                    if disposition.startswith('unresolved'):
                        violations.append(record)
            continue
        tree = ast.parse(source, filename=relative)
        parents = {child: parent for parent in ast.walk(tree) for child in ast.iter_child_nodes(parent)}
        for node in ast.walk(tree):
            if not isinstance(node, ast.Constant) or not isinstance(node.value, str) or node.value not in selected:
                continue
            ancestors = tuple(_ancestors(node, parents))
            call = next((item for item in ancestors if isinstance(item, ast.Call)), None)
            scope = next((item.name for item in ancestors
                          if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))), '<module>')
            disposition = 'current_action_reference' if node.value in action_ids else 'current_product_reference'
            note = None
            if node.value in retired:
                if relative in HISTORICAL_REFERENCE_FILES:
                    disposition, note = 'reviewed_migration_reference', HISTORICAL_REFERENCE_FILES[relative]
                elif relative.startswith('tests/') and (any(isinstance(item, ast.Assert) for item in ancestors)
                                                        or _expected_rejection(ancestors)):
                    disposition = 'negative_catalog_assertion'
                    note = 'The source site asserts absence or an expected catalog rejection.'
                elif (node.value in PRODUCT_MERGES and call is not None
                      and ast.unparse(call.func).rsplit('.', 1)[-1] == 'RepresentationProfile'):
                    disposition = 'representation_profile_identifier'
                    note = 'The former product spelling now identifies an explicit representation profile.'
                else:
                    disposition = 'unresolved_retired_caller'
            record = {'path': relative, 'line': node.lineno, 'scope': scope,
                      'identifier': node.value, 'disposition': disposition,
                      'expression': ast.unparse(call or node)[:1024]}
            if note:
                record['notes'] = note
            references.append(record)
            if disposition.startswith('unresolved'):
                violations.append(record)
    after = _file_manifest(repository, _caller_files(repository))
    return {'files': before, 'references': references, 'violations': violations,
            'files_sha256': identity(before), 'files_after_sha256': identity(after),
            'unchanged': before == after,
            'scope': ['All Python files under src, examples, tests and scripts.',
                      'Root README and maintained top-level Current HOW articles.',
                      'Dated core-0-* qualification articles and historical Work remain historical evidence.'],
            'limits': ['The scan records literal references and their lexical contexts.',
                       'Dynamic expressions require the separately executed route and catalog admission checks.']}


def action_dispositions(baseline, current):
    rows = []
    for identifier, original in sorted(baseline.items()):
        target_id = ACTION_RENAMES.get(identifier, identifier)
        target = current.get(target_id)
        if target is None:
            disposition, reason = 'unresolved_removal', 'No current Action owns the explicit target identifier.'
        elif identifier in ACTION_RENAMES:
            disposition, reason = ('renamed_retention',
                'One-shot retention keeps its physical and partial assessment semantics under an explicit retention name.')
        elif identifier in ACTION_CHANGES:
            disposition, reason = ACTION_CHANGES[identifier]
        elif original == target:
            disposition, reason = 'retained_exact', 'The complete declared Action contract is unchanged.'
        else:
            disposition, reason = ('adapted_in_place',
                'The same Action remains the owner; full before/after declared contracts record its exact changes.')
        rows.append({'baseline_id': identifier, 'target_id': target_id,
                     'disposition': disposition, 'reason': reason,
                     'baseline_sha256': identity(original),
                     'target_sha256': identity(target) if target is not None else None,
                     'baseline': original, 'target': target})
    mapped = {row['target_id'] for row in rows}
    additions = [{'id': key, 'contract': value, 'sha256': identity(value)}
                 for key, value in sorted(current.items()) if key not in mapped]
    return rows, additions


def product_dispositions(baseline, current):
    rows = []
    for identifier, original in sorted(baseline.items()):
        target_id = PRODUCT_MERGES.get(identifier, identifier)
        target = current.get(target_id)
        contract = target.get('product_contract') if target else None
        if contract is None:
            disposition, reason = 'unresolved_removal', 'No authored current product contract resolves the baseline product.'
        elif identifier in PRODUCT_MERGES:
            disposition, reason = ('merged_representation',
                'The same KEP2 monthly scientific content is one logical product with explicit CSV and XLSX profiles.')
        else:
            disposition, reason = ('authored_contract',
                'The same logical product now declares independent scoped obligations, competent member rules and explicit profiles.')
        rows.append({'baseline_id': identifier, 'target_id': target_id,
                     'disposition': disposition, 'reason': reason,
                     'baseline_sha256': identity(original),
                     'target_sha256': identity(target) if target else None,
                     'profile_ids': [profile['profile_id'] for profile in contract['profiles']] if contract else [],
                     'formats': [profile['format'] for profile in contract['profiles']] if contract else [],
                     'baseline': original, 'target': target})
    return rows


def qualify(repository, baseline_path):
    import stratbox
    from stratbox.actions.catalog.assembly import catalog_snapshot
    from stratbox.core.runtime.access import _CONTRACTS
    from stratbox.core.storage.filestore import LocalFileStore

    source_before = source_digest(repository)
    selected_source = Path(stratbox.__file__).resolve()
    if not selected_source.is_relative_to(repository / 'src'):
        raise ValueError('The imported stratbox package is outside --repository; select its absolute src through PYTHONPATH.')
    baseline_summary = json.loads(baseline_path.read_text(encoding='utf-8'))
    before = load_inventory(baseline_path)
    snapshot = catalog_snapshot()
    actions = {key: structural(value) for key, value in snapshot.actions.definitions.items()}
    products = {key: structural(value) for domain in snapshot.domains.domains.values()
                for key, value in domain.products.items()}
    old_actions = {row['id']: row['contract'] for row in before['actions']}
    old_products = {key: value for domain in before['domains'].values()
                    for key, value in domain['products'].items()}
    action_rows, additions = action_dispositions(old_actions, actions)
    product_rows = product_dispositions(old_products, products)
    profile_ids = {profile['profile_id'] for value in products.values()
                   for profile in value['product_contract']['profiles']}
    callers = scan_callers(repository, actions, products, profile_ids)
    retired_protocol = {
        'filestore_compare_and_set_removed': not hasattr(LocalFileStore, 'compare_and_set'),
        'filestore_compare_and_set_grant_removed': 'compare_and_set' not in _CONTRACTS['filestore'].mutations,
        'obsolete_error_definitions_removed': not any(
            code in snapshot.errors for code in RETIRED_PHYSICAL_IDENTIFIERS - {'publication.write'}),
        'physical_replacement_owner': 'NamedEffectIntent with storage.write',
        'canonical_publication_owner': 'ProductPublicationIntent with product.publication',
    }
    problems = []
    if (len(old_actions) != 107 or len(before['actions']) != 107
            or before['counts']['actions'] != 107 or len(old_products) != 12):
        problems.append({'reason': 'The supplied inventory is not the frozen 107-Action, 12-product Wave V baseline.'})
    if (before['source'] != baseline_summary['source']
            or not before['source']['unchanged']
            or before['source']['source_before_sha256'] != before['source']['source_after_sha256']):
        problems.append({'reason': 'Baseline provenance is inconsistent or records a source mutation.'})
    for row in (*action_rows, *product_rows):
        if row['disposition'].startswith('unresolved'):
            problems.append({'id': row['baseline_id'], 'reason': row['reason']})
    if set(ACTION_RENAMES) & actions.keys():
        problems.append({'reason': 'A retired one-shot publication identifier remains in the current Action catalog.'})
    if set(PRODUCT_MERGES) & products.keys():
        problems.append({'reason': 'The consolidated representation still exists as a separate ProductSpec.'})
    if {row['target_id'] for row in product_rows} != products.keys() or len(products) != 11:
        problems.append({'reason': 'The twelve baseline products do not resolve exactly to the eleven authored current products.'})
    monthly = products.get('rosstat.kep2.monthly', {}).get('product_contract', {})
    if {row['format'] for row in monthly.get('profiles', ())} != {'csv', 'xlsx'}:
        problems.append({'reason': 'The consolidated KEP2 product lacks its exact CSV and XLSX representation alternatives.'})
    problems.extend(callers['violations'])
    if not all(value for key, value in retired_protocol.items() if key.endswith('_removed')):
        problems.append({'reason': 'An obsolete physical publication protocol remains active.',
                         'checks': retired_protocol})
    source_after = source_digest(repository)
    if source_before != source_after or not callers['unchanged']:
        problems.append({'reason': 'Source or maintained caller files changed during migration capture.'})
    return {
        'schema': 'stratbox.wave-v-migration/1', 'status': 'passed' if not problems else 'incomplete',
        'source': {'commit': git(repository, 'rev-parse', 'HEAD'),
                   'package_version': stratbox.__version__, 'catalog_identity': snapshot.identity,
                   'source_before_sha256': source_before, 'source_after_sha256': source_after,
                   'unchanged': source_before == source_after,
                   'caller_files_sha256': callers['files_sha256']},
        'baseline': {'source': before['source'],
                     'inventory_summary_sha256': sha256(baseline_path.read_bytes()).hexdigest(),
                     'full_evidence': baseline_summary['full_evidence']},
        'actions': action_rows, 'added_actions': additions, 'products': product_rows,
        'callers': callers, 'retired_physical_protocol': retired_protocol, 'unresolved': problems,
        'counts': {'baseline_actions': len(old_actions), 'current_actions': len(actions),
                   'action_dispositions': dict(Counter(row['disposition'] for row in action_rows)),
                   'added_actions': len(additions), 'baseline_products': len(old_products),
                   'current_products': len(products),
                   'product_dispositions': dict(Counter(row['disposition'] for row in product_rows)),
                   'caller_files': len(callers['files']), 'caller_references': len(callers['references']),
                   'caller_dispositions': dict(Counter(row['disposition'] for row in callers['references'])),
                   'unresolved': len(problems)},
        'limits': ['Contract migration and caller inventory are structural evidence.',
                   'Scientific eligibility, exact Effects, physical bytes and recovery require separately executed tests.',
                   'Historical evidence is preserved; no compatibility alias is installed.'],
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repository', type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument('--baseline-inventory', type=Path)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args(argv)
    repository = args.repository.resolve()
    baseline = (args.baseline_inventory or repository / BASELINE).resolve()
    report = qualify(repository, baseline)
    summary = {key: value for key, value in report.items()
               if key not in {'actions', 'added_actions', 'products', 'callers'}}
    summary['actions'] = [{key: value for key, value in row.items() if key not in {'baseline', 'target'}}
                          for row in report['actions']]
    summary['products'] = [{key: value for key, value in row.items() if key not in {'baseline', 'target'}}
                           for row in report['products']]
    summary['added_actions'] = [{key: value for key, value in row.items() if key != 'contract'}
                               for row in report['added_actions']]
    summary['caller_scan'] = {key: value for key, value in report['callers'].items()
                              if key not in {'files', 'references'}}
    write_evidence(args.output, report, summary, omissions=(
        'Every complete before/after Action and ProductSpec contract is preserved in compressed evidence.',
        'All maintained caller files, exact literal reference locations and their dispositions are preserved in compressed evidence.',
    ))
    print(json.dumps({key: report[key] for key in ('status', 'counts', 'unresolved')}, sort_keys=True))
    return report['status'] != 'passed'


if __name__ == '__main__':
    raise SystemExit(main())
