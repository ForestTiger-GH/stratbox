"""Build an exact Wave V manifest without promoting coverage into execution.

This assembly tool reads the four independently reviewed owner maps, reviewed
English requirement definitions and native evidence at invocation. It does not
execute tests, change source files, revise native outcomes or waive an open scope.
"""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from hashlib import sha256
import gzip
import importlib
import importlib.util
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys


OWNERS = ('model', 'route', 'storage', 'root')
WORK = '_mw/epochs-001-strategy-box-development/work/release-0-33/wave-v'
SEAL_FILE = 'tests/integration/standard_routes/test_product_seal_boundaries.py'
PLANNED = {
    'PL-Q32': [SEAL_FILE + '::test_retired_candidate_cannot_be_substituted_by_an_equal_retained_occurrence_when_sealing',
        SEAL_FILE + '::test_session_only_candidate_cannot_borrow_equal_retained_payload_when_sealing[live-input]',
        SEAL_FILE + '::test_session_only_candidate_cannot_borrow_equal_retained_payload_when_sealing[canonical-input]'],
    'PL-Q33': [SEAL_FILE + '::test_seal_commit_lost_acknowledgement_resolves_one_exact_edition_without_handler_reexecution'],
}
PHASE_EXTRAS = {
    'PL00': (), 'PL01': ('PL-I01', 'PL-I03', 'PL-I05'),
    'PL02': ('PL-I02',), 'PL03': ('PL-I06', 'PL-I07', 'FI03'),
    'PL04': ('PL-I08', 'FI04'), 'PL05': ('PL-I04', 'PL-I09', 'FI01', 'FI02', 'FI12'),
    'PL06': ('PL-I10', 'FI05', 'FI26'),
    'PL07': ('PL-I11', 'PL-I12', 'PL-I13', 'PL-I14', 'PL-I15', 'PL-I16',
        'FI06', 'FI07', 'FI08', 'FI09', 'FI10', 'FI11', 'FI19', 'FI28'),
    'PL08': ('PL-I17', 'PL-I18', 'FI25'), 'PL09': ('PL-I19', 'FI10'),
    'PL10': ('PL-I20', 'PL-I21', 'FI13', 'FI14', 'FI15', 'FI16', 'FI17'),
    'PL11': ('PL-I22', 'PL-I23', 'PL-I24', 'PL-I25', 'PL-I29',
        'FI18', 'FI20', 'FI21', 'FI22', 'FI23', 'FI24', 'FI26'),
    'PL12': ('PL-I26', 'PL-I27', 'PL-I28', 'FI27'),
    'PL13': ('PL-I30', *(f'PL-B{index:02d}' for index in range(1, 16))),
}
NATIVE_DEFAULTS = {
    'migration': {'path': 'verification/migration.json', 'source_field': 'source/source_after_sha256'},
    'baseline-reconciliation': {'path': 'verification/baseline-reconciliation.json'},
    'installed-release': {'path': 'verification/release.json', 'source_field': 'source_after_sha256', 'status_field': 'result'},
    'full-regression': {'path': 'verification/regression.json', 'source_field': 'source_after_sha256'},
    'baseline-regression': {'path': 'baseline/regression.json', 'source_field': 'source_sha256', 'source_scope': 'baseline'},
    'source-freeze': {'path': 'verification/source-freeze.json'},
    'delivery-pages': {'path': 'verification/product-delivery-pages.json', 'source_field': 'source_after_sha256',
        'reproducer_path': 'qualify_product_delivery_pages.py', 'reproducer_sha256_field': 'probe_sha256'},
    'product-quotas': {'path': 'verification/product-quotas.json', 'source_field': 'source_after_sha256',
        'reproducer_path': 'qualify_product_quotas.py', 'reproducer_sha256_field': 'probe_sha256'},
    'cost-review': {'path': 'verification/cost-review.json'},
    'product-core': {'path': 'verification/product-core.json', 'measurement': True},
    'product-scale': {'path': 'verification/product-scale.json', 'measurement': True},
    'impact-fanout-10000': {'path': 'verification/impact-fanout-10000.json', 'measurement': True},
    'impact-depth-1000': {'path': 'verification/impact-depth-1000.json', 'measurement': True},
}
SPEC_ENGLISH = {
    ('PL-I01', 'requirement'): 'Five package owners and one executor.',
    ('PL-I02', 'requirement'): 'One immutable domain/catalog snapshot; no second product definition registry.',
    ('PL-I03', 'requirement'): 'Pure shared contracts are independent of core/domain implementations.',
    ('PL-I04', 'requirement'): 'Every product has an explicit mode; one-shot work creates no managed edition.',
    ('PL00', 'criterion'): 'Exact source/target scope and complete census; no unexplained baseline product/Action/test groups; architectural decisions recorded; open cost/scientific limits explicit. Missing historical data need not produce a positive result before design starts, but its unqualified scope must remain explicit in the final decision.',
    ('PL01', 'criterion'): 'One set of canonical types/semantic IDs, a closed positive/negative portable matrix, no UI/runtime imports, exact definition/slot/manifest identity, declared transitions and no backwards compatibility shim. A typed declaration does not itself establish actual acceptance or publication.',
}


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(',', ':'), ensure_ascii=False).encode()


def default_repository():
    for candidate in (Path.cwd(), *Path(__file__).resolve().parents):
        if (candidate / 'pyproject.toml').is_file() and (candidate / 'src/stratbox').is_dir():
            return candidate
    return Path.cwd()


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def read(path, default=None):
    return json.loads(path.read_text(encoding='utf-8')) if path.is_file() else default


def field(value, path, default=None):
    try:
        for key in path.split('/'):
            value = value[int(key)] if isinstance(value, list) else value[key]
        return value
    except (KeyError, TypeError, IndexError, ValueError):
        return default


def unique(values):
    return list(dict.fromkeys(values))


def no_findings(value):
    if isinstance(value, list):
        return not value
    return isinstance(value, dict) and all(isinstance(items, list) and not items for items in value.values())


def safe_path(root, relative):
    path = (root / relative).resolve()
    if not path.is_relative_to(root.resolve()):
        raise ValueError('Evidence path escapes its declared root: ' + str(relative))
    return path


def copy_input(path, destination):
    if path.resolve() != destination.resolve():
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(path, destination)


def write(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2, sort_keys=True, ensure_ascii=False) + '\n', encoding='utf-8')


def specification(path, expected):
    rows = {}
    phases = {}
    for line in path.read_text(encoding='utf-8').splitlines():
        match = re.match(r'^## (PL\d{2}) — (.+)$', line)
        if match:
            phases[match[1]] = {'requirement': match[2], 'criterion': None, 'stage_links': []}
        match = re.match(r'^\*\*Gate (PL\d{2}):\*\* (.+)$', line)
        if match:
            phases[match[1]]['criterion'] = match[2]
        if re.match(r'^\| (PL-[QIB]\d{2}|FI\d{2}) \|', line):
            cells = [part.strip() for part in line.strip('|').split('|')]
            stages = []
            if len(cells) > 3:
                stages = ['PL' + item for item in re.findall(r'\d{2}', cells[3])]
            rows[cells[0]] = {'requirement': cells[1], 'criterion': cells[2], 'stage_links': stages}
    rows.update(phases)
    if set(rows) != set(expected) or len(rows) != 159:
        raise ValueError('Specification requirement IDs differ: ' + str(sorted(set(rows) ^ set(expected))))
    for (identifier, name), english in SPEC_ENGLISH.items():
        rows[identifier][name + '_original_text_sha256'] = sha256(rows[identifier][name].encode()).hexdigest()
        rows[identifier][name] = english
    return rows


def requirement_definitions(path, expected, *, audit_specification=None):
    value = read(path)
    if (not isinstance(value, dict) or value.get('schema') != 'stratbox.wave-v-requirement-definitions/1'
            or value.get('reviewed') is not True or not re.fullmatch(r'[0-9a-f]{64}', value.get('specification_sha256', ''))):
        raise ValueError('The reviewed neutral requirement definitions are missing or invalid.')
    rows = value.get('rows', {})
    if not isinstance(rows, dict) or set(rows) != set(expected) or len(rows) != 159:
        raise ValueError('The neutral definition IDs differ from the 159 required IDs.')
    for identifier, row in rows.items():
        if (not isinstance(row, dict) or not all(isinstance(row.get(key), str) and row[key].strip()
                for key in ('requirement', 'criterion'))
                or not isinstance(row.get('stage_links'), list)
                or any(stage not in PHASE_EXTRAS for stage in row['stage_links'])
                or re.search('[\u0400-\u04ff]', row['requirement'] + row['criterion'])):
            raise ValueError('A reviewed English requirement row is invalid: ' + identifier)
    if audit_specification is not None:
        if digest(audit_specification) != value['specification_sha256']:
            raise ValueError('The optional original specification has a different identity.')
        original = specification(audit_specification, expected)
        for identifier, row in rows.items():
            if row['stage_links'] != original[identifier]['stage_links']:
                raise ValueError('The optional specification audit found different stage links: ' + identifier)
            for name in ('requirement', 'criterion'):
                original_hash = original[identifier].get(name + '_original_text_sha256',
                    sha256(original[identifier][name].encode()).hexdigest())
                if row.get(name + '_original_text_sha256') != original_hash:
                    raise ValueError('The optional specification audit found different cell provenance: ' + identifier + '/' + name)
    return rows, value['specification_sha256']


def fragment_rows(value):
    rows = value.get('rows', value.get('requirements', {}))
    return {row['id']: row for row in rows} if isinstance(rows, list) else rows


def fragment_hashes(value):
    result = {}
    files = value.get('files', ())
    if isinstance(files, dict):
        result.update(files)
    else:
        result.update((item['path'], item['sha256']) for item in files)
    result.update(value.get('node_file_sha256', {}))
    for row in fragment_rows(value).values():
        for proof in row.get('evidence', ()):
            if proof.get('test_path') and proof.get('source_sha256'):
                result[proof['test_path']] = proof['source_sha256']
    return result


def full_evidence(report, path, evidence_root, output_root):
    descriptor = report.get('full_evidence')
    if not isinstance(descriptor, dict):
        return {'available': False, 'reason': 'The native full report is not declared.'}
    relative = (path.parent / descriptor['path']).relative_to(evidence_root)
    raw_path = safe_path(evidence_root, relative)
    if not raw_path.is_file():
        return {'available': False, 'reason': 'Declared native full report is missing.'}
    raw = raw_path.read_bytes()
    try:
        unpacked = gzip.decompress(raw) if descriptor.get('compression') == 'gzip' else raw
    except (OSError, EOFError) as error:
        return {'available': False, 'reason': str(error)}
    valid = (sha256(raw).hexdigest() == descriptor.get('sha256')
        and sha256(unpacked).hexdigest() == descriptor.get('uncompressed_sha256')
        and len(unpacked) == descriptor.get('uncompressed_size'))
    copy_input(raw_path, output_root / relative)
    return {'available': valid, 'path': relative.as_posix(), 'sha256': sha256(raw).hexdigest(),
        'uncompressed_sha256': sha256(unpacked).hexdigest(), 'uncompressed_bytes': len(unpacked)}


def prepare_native(evidence_root, output_root, source_sha, baseline_sha, spec_sha, registry):
    definitions, gates, input_reports = {}, {}, {}

    def load(relative):
        path = safe_path(evidence_root, relative)
        report = read(path)
        if report is not None:
            copy_input(path, output_root / relative)
            input_reports[relative] = {'sha256': digest(path), 'path': relative}
        return path, report

    def derived(name, relative, checks, report, *, baseline=False, full=None):
        literal = None if report is None else report.get('status', report.get('result'))
        # A failed/incomplete literal outcome is never rewritten into a pass.
        status = literal if literal not in (None, 'passed') else ('passed' if all(checks.values()) else 'incomplete')
        gates[name] = {'status': status, 'checks': checks, 'native': input_reports.get(relative),
            'native_literal_status': literal, 'full_evidence': full,
            'source_scope': 'baseline' if baseline else 'target'}
        definitions[name] = {'path': 'verification/traceability-gates.json', 'sha256': None,
            'source_field': 'baseline_source_sha256' if baseline else 'source_sha256',
            'status_field': 'gates/' + name + '/status', 'status': status,
            'source_scope': 'baseline' if baseline else 'target'}

    for name, relative, expected, baseline in (
            ('inventory', 'verification/inventory.json', source_sha, False),
            ('baseline-inventory', 'baseline/inventory.json', baseline_sha, True)):
        path, report = load(relative)
        full = full_evidence(report, path, evidence_root, output_root) if report else {'available': False}
        checks = {'native_present': report is not None,
            'exact_before_source': field(report, 'source/source_before_sha256') == expected and bool(expected),
            'exact_after_source': field(report, 'source/source_after_sha256') == expected and bool(expected),
            'unchanged': field(report, 'source/unchanged') is True,
            'zero_violations': field(report, 'counts/violations') == 0 and no_findings(field(report, 'violations')),
            'full_report_verified': full['available']}
        derived(name, relative, checks, report, baseline=baseline, full=full)

    relative = 'baseline/source-freeze.json'
    path, freeze = load(relative)
    inventory = read(evidence_root / 'baseline/inventory.json', {})
    checks = {'native_present': freeze is not None,
        'exact_specification': field(freeze, 'specification_sha256') == spec_sha,
        'exact_inventory_commit': field(freeze, 'commit') == field(inventory, 'source/commit') and bool(field(freeze, 'commit')),
        'exact_inventory_tree': field(freeze, 'tree') == field(inventory, 'source/tree') and bool(field(freeze, 'tree')),
        'manifest_verified': bool(field(freeze, 'files')) and sha256(canonical(field(freeze, 'files'))).hexdigest() == field(freeze, 'manifest_sha256'),
        'baseline_inventory_verified': gates['baseline-inventory']['status'] == 'passed'}
    derived('baseline-source-freeze', relative, checks, freeze, baseline=True)

    relative = 'verification/prepared-plans.json'
    path, plans = load(relative)
    full = full_evidence(plans, path, evidence_root, output_root) if plans else {'available': False}
    checks = {'native_present': plans is not None,
        'exact_before_source': field(plans, 'current/source_before_sha256') == source_sha,
        'exact_after_source': field(plans, 'current/source_after_sha256') == source_sha,
        'unchanged': field(plans, 'source_unchanged') is True,
        'actual_finite_fixtures': isinstance(field(plans, 'counts/fixtures'), int) and field(plans, 'counts/fixtures', 0) > 0,
        'no_unexplained_differences': field(plans, 'counts/unexplained_differences') == 0,
        'no_uncovered_composites': field(plans, 'counts/uncovered_composites') == [],
        'no_binding_failures': field(plans, 'counts/binding_admission_failures') == [],
        'full_report_verified': full['available']}
    derived('prepared-plans', relative, checks, plans, full=full)

    relative = 'verification/release.json'
    _, release = load(relative)
    checks = {'native_present': release is not None, 'release_passed': field(release, 'result') == 'passed',
        'exact_before_source': field(release, 'source_before_sha256') == source_sha,
        'exact_after_source': field(release, 'source_after_sha256') == source_sha,
        'source_unchanged': field(release, 'source_unchanged') is True}
    for name in ('installed_example_catalog', 'sdist_installed_example_catalog'):
        checks[name + '_passed'] = field(release, name + '/status') == 'passed'
        checks[name + '_same_build'] = (field(release, name + '/build_identity') == field(release, 'source_build_identity')
            and bool(field(release, 'source_build_identity')))
        checks[name + '_complete_catalog'] = (field(release, name + '/missing_examples') == []
            and field(release, name + '/unexpected_examples') == [])
    derived('installed-examples', relative, checks, release)

    for name, config in sorted(registry.items()):
        relative = config['path']
        path, report = load(relative)
        source_field = config.get('source_field', 'source_sha256')
        status_field = config.get('status_field', 'status')
        definitions[name] = {**config, 'path': relative, 'sha256': digest(path) if path.is_file() else None,
            'source_field': source_field, 'status_field': status_field,
            'status': field(report, status_field, 'missing' if report is None else 'unreported')}
        if report and config.get('reproducer_path'):
            code_path = safe_path(evidence_root, config['reproducer_path'])
            recorded_hash = field(report, config['reproducer_sha256_field'])
            if not code_path.is_file() or digest(code_path) != recorded_hash:
                raise ValueError('Native qualification reproducer is missing or changed: ' + name)
            copy_input(code_path, output_root / config['reproducer_path'])
            definitions[name]['reproducer_sha256'] = recorded_hash
        if report and isinstance(report.get('full_evidence'), dict):
            full_evidence(report, path, evidence_root, output_root)
    gate_path = output_root / 'verification/traceability-gates.json'
    write(gate_path, {'schema': 'stratbox.wave-v-derived-gates/1', 'source_sha256': source_sha,
        'baseline_source_sha256': baseline_sha, 'gates': gates, 'native_inputs': input_reports,
        'semantics': 'Native reports without a status receive explicit checked gates. Literal failed/incomplete outcomes are preserved.'})
    for item in definitions.values():
        if item['path'] == 'verification/traceability-gates.json':
            item['sha256'] = digest(gate_path)
    return definitions, gates


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repository', type=Path, default=default_repository())
    parser.add_argument('--specification', type=Path, help='Optional original specification for a local identity audit; never copied.')
    parser.add_argument('--definitions', type=Path, help='Reviewed English definitions; defaults to the evidence root.')
    parser.add_argument('--evidence-root', type=Path)
    parser.add_argument('--output', type=Path)
    parser.add_argument('--decisions', type=Path)
    parser.add_argument('--fragments-directory', type=Path)
    args = parser.parse_args(argv)
    repo = args.repository.resolve()
    evidence_root = (args.evidence_root or repo / WORK).resolve()
    output = (args.output or evidence_root / 'traceability-manifest.json').resolve()
    output_root = output.parent
    args.decisions = args.decisions or evidence_root / 'traceability-decisions.json'
    args.fragments_directory = args.fragments_directory or evidence_root / 'owner-reviews'
    args.definitions = args.definitions or evidence_root / 'requirement-definitions.json'
    sys.path[:0] = [str(repo), str(repo / 'scripts'), str(repo / 'src')]
    inventory_module = importlib.import_module('qualification_inventory')
    qualifier = importlib.import_module('qualification_wave_v_traceability')
    source_sha = inventory_module.source_digest(repo)
    specs, spec_sha = requirement_definitions(args.definitions, qualifier.REQUIREMENTS,
        audit_specification=args.specification)
    copy_input(args.definitions, output_root / 'requirement-definitions.json')
    decisions = read(args.decisions, {})
    baseline_inventory = read(evidence_root / 'baseline/inventory.json', {})
    baseline_sha = field(baseline_inventory, 'source/source_after_sha256')
    registry = {**NATIVE_DEFAULTS, **decisions.get('native_artifacts', {})}
    artifacts, gates = prepare_native(evidence_root, output_root, source_sha, baseline_sha, spec_sha, registry)
    verified = qualifier.verify_artifacts(artifacts, output_root, source_sha, baseline_sha)

    regression_path = evidence_root / 'verification/regression.json'
    run = read(regression_path, {})
    run_junit = safe_path(regression_path.parent, run.get('junit_path', 'pytest.xml'))
    recorded_junit_sha = run.get('junit_sha256', field(run, 'artifacts/' + run_junit.name))
    cases, run_issues = {}, []
    if run_junit.is_file():
        relative = run_junit.relative_to(evidence_root)
        copy_input(run_junit, output_root / relative)
        try:
            cases = qualifier.junit_cases(run_junit)
        except ValueError as error:
            run_issues.append(str(error))
    else:
        relative = Path('verification/pytest.xml')
        run_issues.append('The full native JUnit report is unavailable.')
    if recorded_junit_sha != (digest(run_junit) if run_junit.is_file() else None):
        run_issues.append('The JUnit hash differs from its native run report.')
    collected = run.get('collected_nodes', [])
    if not isinstance(collected, list) or set(collected) != set(cases) or len(collected) != len(set(collected)):
        run_issues.append('The exact collected and executed node sets do not reconcile.')
    current_run = run.get('source_before_sha256') == source_sha == run.get('source_after_sha256')
    if not current_run:
        run_issues.append('The native full run has no completed before/after binding to the exact current executable source tree.')
    harness_path = repo / WORK / 'run_regression.py'
    current_harness_sha = None
    if harness_path.is_file():
        harness_spec = importlib.util.spec_from_file_location('wave_v_native_regression_capture', harness_path)
        harness = importlib.util.module_from_spec(harness_spec)
        harness_spec.loader.exec_module(harness)
        current_harness_sha = harness.harness_digest()
    if (run.get('harness_before_sha256') != current_harness_sha
            or run.get('harness_after_sha256') != current_harness_sha or not current_harness_sha):
        run_issues.append('The native full run does not bind the exact current unchanged test/harness tree.')
    execution_bound = current_run and not run_issues

    contributors = defaultdict(list)
    fragments, source_review_issues = [], []
    for owner in OWNERS:
        path = args.fragments_directory / ('wave-v-' + owner + '-traceability.json')
        data = read(path)
        if data is None:
            raise ValueError('Required owner fragment is missing: ' + str(path))
        copy_input(path, output_root / 'owner-reviews' / path.name)
        fragments.append({'owner': owner, 'path': 'owner-reviews/' + path.name, 'sha256': digest(path),
            'schema': data.get('schema'), 'execution_semantics': 'Prior owner outcomes are provenance only; final JUnit is authoritative for this assembly.'})
        hashes = fragment_hashes(data)
        for identifier, original in fragment_rows(data).items():
            if identifier not in specs:
                raise ValueError('Unknown owner requirement: ' + identifier)
            nodes = unique([*original.get('nodes', ()), *(item['nodeid'] for item in original.get('evidence', ()))])
            opens = unique([*original.get('open_scopes', ()), *([original['remaining_scope']] if original.get('remaining_scope') else [])])
            reviewed = original.get('reviewed', data.get('reviewed',
                owner == 'storage' and original.get('status') in {'covered', 'partial', 'missing'})) is True
            for node in nodes:
                test_path = node.split('::', 1)[0]
                test_file = safe_path(repo, test_path)
                expected_hash = hashes.get(test_path)
                actual_hash = digest(test_file) if test_file.is_file() else None
                accepted = decisions.get('test_source_reviews', {}).get(test_path, {})
                hash_reviewed = (accepted.get('reviewed') is True and accepted.get('sha256') == actual_hash
                    and bool(accepted.get('reason')))
                if expected_hash and actual_hash != expected_hash and not hash_reviewed:
                    issue = {'requirement': identifier, 'owner': owner, 'path': test_path,
                        'reviewed_sha256': expected_hash, 'current_sha256': actual_hash}
                    if issue not in source_review_issues:
                        source_review_issues.append(issue)
                    opens.append('Mapped test source changed after ' + owner + ' review: ' + test_path)
            contributors[identifier].append({'owner': owner, 'claim': original.get('claim', ''),
                'nodes': nodes, 'reviewed': reviewed, 'coverage_status': original.get('status', 'reviewed_scope'),
                'limitations': list(original.get('limitations', ())), 'open_scopes': unique(opens),
                'artifacts': unique([*original.get('artifacts', ()), *original.get('required_native', ()),
                    *original.get('required_artifact_roles', ())]), 'original_scope': original})

    rows, conflicts = {}, []
    for identifier in qualifier.REQUIREMENTS:
        if re.fullmatch(r'PL\d{2}', identifier):
            continue
        selected = contributors[identifier]
        if identifier.startswith('PL-B'):
            rows[identifier] = {**specs[identifier], 'reviewed': True,
                'claim': 'Requested measured workload: ' + specs[identifier]['requirement'] + '. ' + specs[identifier]['criterion'],
                'nodes': [], 'artifacts': [], 'limitations': ['A passing functional/fault fixture is not the requested scale measurement.'],
                'open_scopes': ['Exact source-bound workload measurements and explicit review remain pending.'],
                'coverage': 'measurement_pending', 'contributors': []}
            continue
        claims = unique(item['claim'] for item in selected if item['claim'])
        opens = unique(value for item in selected for value in item['open_scopes'])
        if selected and any(item['open_scopes'] for item in selected) and any(not item['open_scopes'] for item in selected) and len(selected) > 1:
            conflicts.append({'requirement': identifier, 'owners': [item['owner'] for item in selected],
                'decision': 'Keep the union of exact evidence and every open scope. Manual reviewed resolution is required before any open scope is removed.'})
        nodes = unique(node for item in selected for node in item['nodes'])
        planned = unique([*PLANNED.get(identifier, ()), *decisions.get('planned_bindings', {}).get(identifier, ())])
        rows[identifier] = {**specs[identifier], 'reviewed': bool(selected) and all(item['reviewed'] for item in selected),
            'claim': ' '.join(claims), 'nodes': unique([*nodes, *planned]),
            'originally_planned_nodes': planned,
            'planned_nodes': [node for node in planned if not execution_bound or node not in cases],
            'artifacts': unique(name for item in selected for name in item['artifacts']),
            'limitations': unique(value for item in selected for value in item['limitations']),
            'open_scopes': opens, 'coverage': 'partial' if opens else 'mapped' if selected else 'missing',
            'contributors': selected}

    for identifier, decision in decisions.get('supplemental_bindings', {}).items():
        if identifier not in rows or decision.get('reviewed') is not True or not decision.get('reason'):
            continue
        rows[identifier]['artifacts'] = unique([*rows[identifier]['artifacts'], *decision.get('artifacts', ())])
        rows[identifier]['nodes'] = unique([*rows[identifier]['nodes'], *decision.get('nodes', ())])
        rows[identifier]['supplemental_review'] = decision

    resolved_scopes = []
    for decision in decisions.get('scope_resolutions', ()):
        identifier = decision['requirement']
        if identifier not in rows or decision.get('reviewed') is not True or not decision.get('reason'):
            continue
        required_nodes, required_artifacts = decision.get('nodes', []), decision.get('artifacts', [])
        has_evidence = bool(required_nodes or required_artifacts)
        proven = has_evidence and all(execution_bound and cases.get(node, {}).get('outcome') == 'passed'
            for node in required_nodes) and all(verified.get(name, {}).get('verified') is True
                and verified[name].get('status') == 'passed' for name in required_artifacts)
        if not proven:
            continue
        scope = decision['open_scope']
        if scope in rows[identifier]['open_scopes']:
            rows[identifier]['open_scopes'].remove(scope)
            rows[identifier]['nodes'] = unique([*rows[identifier]['nodes'], *required_nodes])
            rows[identifier]['artifacts'] = unique([*rows[identifier]['artifacts'], *required_artifacts])
            if not rows[identifier]['open_scopes']:
                rows[identifier]['coverage'] = 'mapped_with_reviewed_scope_resolution'
            resolved_scopes.append(decision)

    for identifier, decision in decisions.get('scale_bindings', {}).items():
        if identifier not in rows or not identifier.startswith('PL-B') or decision.get('reviewed') is not True:
            continue
        if not decision.get('claim') or not decision.get('artifacts'):
            raise ValueError('A reviewed scale binding requires an exact claim and native measurements: ' + identifier)
        rows[identifier].update(claim=decision['claim'], artifacts=list(decision['artifacts']),
            limitations=list(decision.get('limitations', ())), open_scopes=list(decision.get('open_scopes', ())),
            coverage='measurement_mapped')

    for conflict in conflicts:
        identifier = conflict['requirement']
        conflict['remaining_open_scopes'] = rows[identifier]['open_scopes']
        conflict['review_required'] = bool(rows[identifier]['open_scopes'])
        conflict['reviewed_resolution_applied'] = any(item['requirement'] == identifier for item in resolved_scopes)

    for phase in PHASE_EXTRAS:
        children = [key for key, spec in specs.items() if key.startswith('PL-Q') and phase in spec['stage_links']]
        children = unique([*children, *PHASE_EXTRAS[phase]])
        selected = [rows[key] for key in children]
        phases_artifacts = unique(name for row in selected for name in row['artifacts'])
        if phase != 'PL00':
            phases_artifacts = [name for name in phases_artifacts if artifacts.get(name, {}).get('source_scope') != 'baseline']
        rows[phase] = {**specs[phase], 'reviewed': all(row['reviewed'] for row in selected),
            'claim': 'The specification gate is evaluated through the linked reviewed constituent requirements. ' + specs[phase]['criterion'],
            'nodes': unique(node for row in selected for node in row['nodes']), 'artifacts': phases_artifacts,
            'limitations': unique(value for row in selected for value in row['limitations']),
            'open_scopes': unique(key + ': ' + value for key in children for value in rows[key]['open_scopes']),
            'constituent_requirements': children, 'coverage': 'derived_gate', 'contributors': []}

    node_evidence = {}
    for row in rows.values():
        for node in row['nodes']:
            path = safe_path(repo, node.split('::', 1)[0])
            actual = cases.get(node)
            node_evidence[node] = {'test_path': node.split('::', 1)[0],
                'test_source_sha256': digest(path) if path.is_file() else None,
                'execution': actual if execution_bound and actual else {'outcome': 'planned' if actual is None else 'not_bound_to_current_source'},
                'prior_run_observation': actual if not execution_bound else None}
    test_run = {key: run.get(key) for key in ('source_before_sha256', 'source_after_sha256',
        'harness_before_sha256', 'harness_after_sha256', 'commit', 'status', 'command', 'returncode')}
    test_run.update(junit_path=relative.as_posix(), junit_sha256=recorded_junit_sha, collected_nodes=collected)
    manifest = {'schema': 'stratbox.wave-v-evidence-manifest/1', 'source_sha256': source_sha,
        'baseline_source_sha256': baseline_sha, 'specification_sha256': spec_sha,
        'requirements': {key: rows[key] for key in qualifier.REQUIREMENTS}, 'test_run': test_run,
        'artifacts': artifacts, 'owner_fragments': fragments, 'node_evidence': node_evidence,
        'scope_merge_reviews': conflicts, 'resolved_scopes': resolved_scopes,
        'source_review_issues': source_review_issues, 'run_binding_issues': run_issues,
        'current_harness_sha256': current_harness_sha,
        'builder_sha256': digest(Path(__file__)),
        'decision_sha256': digest(args.decisions) if args.decisions.is_file() else None,
        'requirement_definitions_sha256': digest(args.definitions),
        'status_semantics': 'Coverage mappings and planned nodes are not execution. Only exact final JUnit and independently verified native artifacts establish outcomes. Open scopes remain blocking.'}
    write(output, manifest)
    report = qualifier.qualify(repo, output)
    write(output_root / 'qualification-preview.json', report)
    proposal = {'schema': 'stratbox.wave-v-decision-proposal/1', 'reviewed': False,
        'source_sha256': source_sha, 'manifest_sha256': digest(output),
        'formal_qualification': report['status'], 'counts': report['counts'],
        'executed_counts': report['executed_counts'], 'run_binding_issues': run_issues,
        'source_review_issues': source_review_issues, 'merge_reviews': conflicts,
        'open_requirements': [{'id': row['id'], 'reasons': row['reasons']} for row in report['requirements'] if row['status'] != 'passed'],
        'limitations': ['This generated proposal is not an owner waiver or a release decision.',
            'Every PL-B01–15 outcome is evaluated from its own reviewed scope and verified measurement roles; incomplete attempts and open owner decisions remain explicit.',
            'Prior focused passes and source collection do not replace the exact unchanged full regression.',
            'Unavailable real archives and opt-in SORS input scopes remain explicit in the owner reviews.']}
    write(output_root / 'decision-proposal.json', proposal)
    print(json.dumps({'manifest': str(output), 'rows': len(rows), 'source_sha256': source_sha,
        'formal_qualification': report['status'], 'counts': report['counts'],
        'run_binding_issues': run_issues, 'source_review_issues': len(source_review_issues),
        'conflicting_scope_reviews': sum(item['review_required'] for item in conflicts)}, sort_keys=True))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
