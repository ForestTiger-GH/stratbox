"""Capture executable identities and reconcile all authored domain scopes.

This engineering helper records structural scope separately from representative
executed routes. It cannot turn a passport into acquired publisher evidence.
"""
from __future__ import annotations

import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import platform
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[5]
WORK = Path(__file__).resolve().parent
sys.path[:0] = [str(ROOT / 'src'), str(ROOT / 'scripts')]

from qualification_inventory import _walk_specs, source_digest
from qualification_wave_ii_traceability import junit_cases


def write(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2, sort_keys=True) + '\n', encoding='utf-8')


def capture_freeze():
    from benchmark_state_evidence import _tree_identity
    from qualification_wave_iv_lifecycle import source_identity
    from stratbox import __version__
    from stratbox.shared.build import implementation_identity
    names = subprocess.check_output(['git', 'ls-files', '-co', '--exclude-standard'], cwd=ROOT, text=True).splitlines()
    files = {name: sha256((ROOT / name).read_bytes()).hexdigest()
        for name in sorted(set(names)) if (ROOT / name).is_file()
        and (name.startswith(('src/', 'scripts/', 'tests/', 'examples/'))
             or name in ('pyproject.toml', 'MANIFEST.in'))
        and '__pycache__' not in Path(name).parts}
    result = {'schema': 'stratbox.wave-iv-source-freeze/1',
        'source_sha256': source_digest(ROOT), 'build_identity': implementation_identity(),
        'executable_tree_sha256': _tree_identity(ROOT),
        'native_lifecycle_scale_source_sha256': source_identity(),
        'source_commit': subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip(),
        'package_version': __version__, 'python': platform.python_version(), 'files': files,
        'capture_helper_sha256': sha256(Path(__file__).read_bytes()).hexdigest(),
        'limits': ['The four identities use distinct declared algorithms; exact file SHA values bridge their scopes.',
            'Documentation and engineering evidence can be completed independently of executable inputs.',
            'A later source or harness edit requires rerunning its affected qualification; no arbitrary source bridge.']}
    write(WORK / 'evidence/final/source-freeze.json', result)
    return result


def domain_matrix(junit):
    from stratbox.actions.catalog import catalog_snapshot
    from stratbox.actions.catalog.domains import load_domains
    from stratbox.domains.lifecycle import lifecycle_rows
    catalog = load_domains()
    rows = [row for domain in catalog.domains.values() for row in lifecycle_rows(domain)]
    prefix = 'tests/integration/standard_routes/test_domain_lifecycle_qualification.py::test_domain_route_commits_exact_validity_without_inventing_closed_source_coverage'
    expected_nodes = [prefix + '[' + domain + ']' for domain in ('cbr', 'fns', 'minfin', 'frank_rg', 'rosstat')]
    cases = junit_cases(junit) if junit else {}
    outcomes = {node: cases.get(node, {}).get('outcome', 'not_executed') for node in expected_nodes}
    qualified = all(value == 'passed' for value in outcomes.values())
    bindings = []
    for domain_id, domain in catalog.domains.items():
        for path, spec in _walk_specs(domain, domain_id):
            bindings.append({'owner': path, 'method': spec.method.locator,
                'semantic_rules': [ref.rule_id for ref in spec.semantic_rules],
                'declaration_disposition': 'adapted',
                'runtime_evidence_status': 'representative_domain_routes_passed' if qualified
                    else 'representative_domain_routes_require_final_JUnit'})
    counts = {'domains': len(catalog.domains), 'bindings': len(bindings),
        'records_by_kind': dict(Counter(row['kind'] for row in rows))}
    if counts != {'domains': 5, 'bindings': 1019,
            'records_by_kind': {'series': 89, 'calculation': 20, 'product': 12, 'feed': 6}}:
        raise ValueError('The complete authored catalog changed; review its exact census before qualification.')
    result = {'schema': 'stratbox.wave-iv-domain-qualification/1',
        'status': 'passed' if qualified else 'declared_scope_verified_execution_pending',
        'source_sha256': source_digest(ROOT),
        'catalog_identity': catalog_snapshot().identity, 'counts': counts,
        'records': rows, 'bindings': bindings, 'representative_nodes': expected_nodes,
        'representative_outcomes': outcomes,
        'limits': ['Every authored domain record and nested binding has an explicit lifecycle disposition.',
            'The five executed domain entrances qualify only their controlled fixtures and declared method scope.',
            'A reviewed passport does not establish historical publisher layout, completeness or due windows.',
            'Original 35-form, 197-DBF and real SORS archives remain unavailable and are not certified by synthetic shapes.']}
    write(WORK / 'domain-qualification-matrix.json', result)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--capture-freeze', action='store_true')
    parser.add_argument('--domains', action='store_true')
    parser.add_argument('--junit', type=Path)
    args = parser.parse_args()
    if args.capture_freeze:
        result = capture_freeze()
        print(json.dumps({key: value for key, value in result.items() if key != 'files'}))
    if args.domains:
        result = domain_matrix(args.junit)
        print(json.dumps({key: result[key] for key in ('status', 'source_sha256', 'counts')}))


if __name__ == '__main__':
    main()
