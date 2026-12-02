"""Reconcile exact Wave VI evidence and retain five independent verdicts.

A passed controlled refusal does not establish a successful publisher route.
Missing inputs, skipped nodes, historical measurements and changed source
trees remain explicit, independently blocking qualification dimensions.
"""
from __future__ import annotations

import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import xml.etree.ElementTree as ET

if __package__:
    from .qualification_inventory import source_digest
    from .qualification_wave_ii_traceability import junit_cases
    from .qualification_wave_v_traceability import verify_artifacts
else:
    from qualification_inventory import source_digest
    from qualification_wave_ii_traceability import junit_cases
    from qualification_wave_v_traceability import verify_artifacts


REQUIREMENTS = tuple(f'DONE-{index:02d}' for index in range(1, 26))
VERDICTS = {
    'VER-01': ('architectural_adaptation', (1, 2, 3, 4, 5, 6, 7, 8, 11, 12, 22)),
    'VER-02': ('controlled_functional_qualification', (3, 4, 5, 9, 10, 12, 13, 14, 15, 16, 17, 18, 21)),
    'VER-03': ('publisher_historical_qualification', ()),
    'VER-04': ('operational_qualification', (19, 20)),
    'VER-05': ('delivery_readiness', (23, 24, 25)),
}
ROUTES = (
    ('ROUTE-01', 'Exact originals archive and independent selected inventory', (
        'tests/integration/standard_routes/test_original_archive_goal.py::test_direct_original_archival_fetches_once_without_scientific_layout',
        'tests/integration/standard_routes/test_product_lifecycle.py::test_originals_have_an_exact_product_occurrence_without_scientific_relabeling',
        'tests/integration/standard_routes/test_selected_cbr_forms.py::test_physical_unknown_form_is_retained_without_inventing_a_semantic_series')),
    ('ROUTE-02', 'Source refresh, direct sources and retained late entrances', (
        'tests/integration/standard_routes/test_source_lifecycle.py::test_source_refresh_has_visible_check_acquire_decode_interpret_validate',
        'tests/integration/standard_routes/test_source_lifecycle.py::test_supplied_physical_evidence_prunes_network_and_decode',
        'tests/integration/standard_routes/test_source_lifecycle.py::test_refresh_never_promotes_a_partial_scientific_assessment_to_complete')),
    ('ROUTE-03', 'Exact retained history and explicit revision policy', (
        'tests/integration/standard_routes/test_history_revision_lifecycle.py::test_sdk_resolve_select_encode_retain_restore_merge_and_revisit',)),
    ('ROUTE-04', 'Selected reporting feed and unqualified-form preservation', (
        'tests/integration/standard_routes/test_selected_cbr_forms.py::test_selected_feed_form_retains_parent_authority_through_unpack_and_decode',
        'tests/integration/standard_routes/test_selected_cbr_forms.py::test_physical_unknown_form_is_retained_without_inventing_a_semantic_series')),
    ('ROUTE-05', 'Industry derivation, exact grain and scientific operand refusal', (
        'tests/integration/standard_routes/test_numerical_grain.py::test_domain_industry_formula_preserves_incomplete_source_assessment',
        'tests/integration/standard_routes/test_numerical_grain.py::test_ratio_and_formula_reject_economically_different_operands')),
    ('ROUTE-06', 'Coupled SORS continuation and incomplete-basis refusal', (
        'tests/cbr_sors_restoration/test_staged_route.py::test_real_solver_numerical_route_rechecks_every_phase_before_certification',
        'tests/domains_target/sors/test_command_states.py::test_compile_cannot_start_from_partial_deterministic_state',
        'tests/domains_target/sors/test_command_states.py::test_certification_rejects_stale_global_feasibility')),
    ('ROUTE-07', 'Managed members, independent completeness and canonical publication', (
        'tests/integration/standard_routes/test_product_lifecycle.py::test_build_and_publish_are_separate_admitted_action_obligations',
        'tests/integration/standard_routes/test_product_lifecycle.py::test_empty_execution_cannot_weaken_independently_required_members')),
    ('ROUTE-08', 'Selective profile changes and exact accepted reuse', (
        'tests/integration/standard_routes/test_product_work.py::test_profile_change_renders_from_exact_content_and_builds_through_common_processing',
        'tests/integration/standard_routes/test_product_work.py::test_mixed_processing_reuses_one_exact_member_and_renders_only_changed_profile')),
    ('ROUTE-09', 'Exact edition redelivery without repeating scientific work', (
        'tests/integration/standard_routes/test_product_work.py::test_destination_only_processing_copies_exact_artifact_without_new_science_or_edition',
        'tests/integration/standard_routes/test_product_delivery.py::test_multiple_members_keep_confirmed_prefix_on_destination_conflict')),
    ('ROUTE-10', 'Mixed cascade reuses retained members and independent branches', (
        'tests/integration/standard_routes/test_product_mixed_cascade.py::test_mixed_cascade_reuses_exact_member_and_acquires_only_explicit_missing_branch',)),
)


def reconcile_requirements(mapping, cases, artifacts):
    rows = []
    for identifier in REQUIREMENTS:
        authored = mapping.get(identifier, {})
        reasons = []
        for field in ('claim', 'scope', 'owner', 'expected_outcome'):
            if not authored.get(field):
                reasons.append('Missing substantive ' + field + '.')
        nodes, reports = tuple(authored.get('nodes', ())), tuple(authored.get('artifacts', ()))
        if authored.get('reviewed') is not True:
            reasons.append('The evidence scope has not been reviewed.')
        if not nodes and not reports:
            reasons.append('No exact executed node or native report establishes this requirement.')
        if len(set(nodes)) != len(nodes) or len(set(reports)) != len(reports):
            reasons.append('Evidence references contain duplicates.')
        for node in nodes:
            if cases.get(node, {}).get('outcome') != 'passed':
                reasons.append('Missing or nonpassing exact executed node: ' + node)
        for name in reports:
            artifact = artifacts.get(name, {})
            if artifact.get('verified') is not True or artifact.get('status') != 'passed':
                reasons.append('Unverified or incomplete native artifact: ' + name)
            if artifact.get('source_scope') == 'baseline' and identifier not in {'DONE-02', 'DONE-06'}:
                reasons.append('Historical evidence cannot close current behavior: ' + name)
        if identifier == 'DONE-19' and not any(
                artifacts.get(name, {}).get('measurement') is True
                and artifacts.get(name, {}).get('verified') is True for name in reports):
            reasons.append('No exact native workload measurement is bound to this requirement.')
        reasons.extend('Open required scope: ' + str(value) for value in authored.get('open_scopes', ()))
        rows.append({'id': identifier, **{key: authored.get(key) for key in (
            'claim', 'scope', 'owner', 'prerequisites', 'expected_outcome', 'limitations')},
            'nodes': nodes, 'artifacts': reports, 'status': 'incomplete' if reasons else 'passed',
            'reasons': reasons, 'actual_outcome': authored.get('actual_outcome', 'not_established'),
            'disposition': authored.get('disposition', 'open')})
    by_id = {row['id']: row for row in rows}
    changed = True
    while changed:
        changed = False
        for row in rows:
            for prerequisite in row.get('prerequisites') or ():
                reason = 'An exact prerequisite is not complete: ' + str(prerequisite)
                if by_id.get(prerequisite, {}).get('status') != 'passed' and reason not in row['reasons']:
                    changed = changed or row['status'] == 'passed'
                    row['status'] = 'incomplete'
                    row['reasons'].append(reason)
    return rows


def reconcile_routes(cases, authored=None, artifacts=None):
    authored, artifacts = authored or {}, artifacts or {}
    rows = []
    for identifier, scope, expected in ROUTES:
        missing = [node for node in expected if cases.get(node, {}).get('outcome') != 'passed']
        declared = authored.get(identifier, {})
        reports = tuple(declared.get('publisher_artifacts', ()))
        publisher = bool(reports) and all(artifacts.get(name, {}).get('verified') is True
            and artifacts[name].get('status') == 'passed'
            and artifacts[name].get('origin') == 'publisher'
            and artifacts[name].get('material_identities') for name in reports)
        rows.append({'id': identifier, 'scope': scope,
            'controlled_verification': 'passed' if not missing else 'incomplete',
            'exact_executed_nodes': tuple(node for node in expected if node in cases),
            'missing_or_nonpassing_nodes': missing,
            'publisher_verification': 'passed_in_scope' if publisher else 'missing_material',
            'publisher_artifacts': reports,
            'limitations': declared.get('limitations', (
                'Controlled cases qualify their explicit mechanics; a complete real-publisher end-to-end route is not established.',))})
    return rows


def verdicts(requirements, routes, *, regression_valid, release_valid):
    lookup = {row['id']: row for row in requirements}
    outcomes = []
    for identifier, (name, numbers) in VERDICTS.items():
        required = tuple(f'DONE-{number:02d}' for number in numbers)
        reasons = [value for value in required if lookup[value]['status'] != 'passed']
        if identifier == 'VER-02' and not regression_valid:
            reasons.append('The exact current unchanged-source regression has not passed.')
        if identifier == 'VER-02':
            reasons.extend(row['id'] for row in routes if row['controlled_verification'] != 'passed')
        if identifier == 'VER-03':
            reasons.extend(row['id'] for row in routes if row['publisher_verification'] != 'passed_in_scope')
        if identifier == 'VER-05' and not release_valid:
            reasons.append('The current installed wheel/sdist local release gate has not passed.')
        outcomes.append({'id': identifier, 'dimension': name,
            'status': 'passed' if not reasons else 'incomplete',
            'requirements': required, 'open_scope': reasons})
    return outcomes


def verify_native_reports(definitions, root, source_sha256, baseline_sha256):
    artifacts = verify_artifacts(definitions, root, source_sha256, baseline_sha256)
    for row in artifacts.values():
        if row.get('verified') is not True:
            continue
        native = json.loads((root / row['path']).read_text(encoding='utf-8'))
        def field(path):
            value = native
            for key in path.split('/'):
                value = value[int(key)] if isinstance(value, list) else value[key]
            return value
        try:
            expected = baseline_sha256 if row.get('source_scope') == 'baseline' else source_sha256
            if row.get('source_after_field') and field(row['source_after_field']) != expected:
                raise ValueError('Native evidence changed source during execution.')
            if row.get('unchanged_field') and field(row['unchanged_field']) is not True:
                raise ValueError('Native evidence does not establish an unchanged source execution.')
            if row.get('origin') == 'publisher' and (native.get('origin') != 'publisher'
                    or not row.get('material_identities')
                    or native.get('material_identities') != row.get('material_identities')):
                raise ValueError('Native publisher origin and exact material identities do not establish this claim.')
        except (KeyError, TypeError, IndexError, ValueError) as error:
            row.update(verified=False, reason=str(error))
    return artifacts


def verify_complete_native_run(repository, receipt, *, receipt_sha256, junit_sha256, nodes):
    """Adopt a full native run only with its current tested-source boundaries."""
    if __package__:
        from .qualification_wave_vi_merge import harness_digest, test_files, working_files
    else:
        from qualification_wave_vi_merge import harness_digest, test_files, working_files
    receipt = Path(receipt).resolve()
    if sha256(receipt.read_bytes()).hexdigest() != receipt_sha256:
        raise ValueError('The complete native run receipt is unavailable or changed.')
    native = json.loads(receipt.read_text(encoding='utf-8'))
    source, harness = source_digest(repository), harness_digest(test_files(repository))
    examples = {key: sha256(value).hexdigest() for key, value in working_files(repository, 'examples').items()}
    scripts = {key: sha256(value).hexdigest() for key, value in working_files(repository, 'scripts').items()
        if key.endswith('.py')}
    if (native.get('status') != 'passed' or native.get('exit_code') != 0
            or native.get('interrupted') is not False
            or native.get('source_before_sha256') != source or native.get('source_after_sha256') != source
            or native.get('source_unchanged') is not True
            or native.get('harness_before_sha256') != harness or native.get('harness_after_sha256') != harness
            or native.get('harness_unchanged') is not True
            or native.get('example_files_before_sha256') != examples or native.get('example_files_after_sha256') != examples
            or native.get('examples_unchanged') is not True
            or native.get('script_files_before_sha256') != scripts or native.get('script_files_after_sha256') != scripts
            or native.get('scripts_unchanged') is not True):
        raise ValueError('The complete native test run does not qualify the unchanged current source, tests, examples and scripts.')
    native_nodes = tuple(native.get('collected_nodes', ()))
    if (native.get('collected_executed_equal') is not True or len(set(native_nodes)) != len(native_nodes)
            or set(native_nodes) != set(nodes) or native.get('junit_sha256') != junit_sha256):
        raise ValueError('The complete native test run does not reconcile exact current nodes and JUnit identity.')
    for path_field, hash_field in (('junit_path', 'junit_sha256'), ('collection_path', 'collection_sha256')):
        path = (receipt.parent / native[path_field]).resolve()
        if not path.is_relative_to(receipt.parent) or sha256(path.read_bytes()).hexdigest() != native[hash_field]:
            raise ValueError('A native complete-run artifact is missing or changed.')
    collected = tuple(line.strip() for line in (receipt.parent / native['collection_path']).read_text().splitlines()
        if line.startswith('tests/') and '::' in line)
    if native.get('collection_exit_code') != 0 or len(set(collected)) != len(collected) or set(collected) != set(nodes):
        raise ValueError('The complete run did not execute its independently collected current node set.')
    if any(case['outcome'] not in {'passed', 'skipped'} for case in junit_cases(receipt.parent / native['junit_path']).values()):
        raise ValueError('The original complete native JUnit still contains a failure.')
    return native


def qualify(repository, manifest_path):
    manifest_path = manifest_path.resolve()
    manifest = json.loads(manifest_path.read_text(encoding='utf-8'))
    current_source = source_digest(repository)
    root = manifest_path.parent
    problems, cases = [], {}
    run = manifest.get('test_run', {})
    if run.get('source_before_sha256') != current_source or run.get('source_after_sha256') != current_source:
        problems.append('The test run does not qualify this exact unchanged source tree.')
    try:
        path = (root / run['junit_path']).resolve()
        if not path.is_relative_to(root) or sha256(path.read_bytes()).hexdigest() != run['junit_sha256']:
            raise ValueError('The exact JUnit report is unavailable or changed.')
        cases = junit_cases(path)
        if set(run.get('collected_nodes', ())) != set(cases):
            problems.append('Collected and executed exact node IDs do not reconcile.')
        if any(case['outcome'] in {'failed', 'error'} for case in cases.values()):
            problems.append('The exact regression contains failed or errored test cases.')
        derived = any(suite.attrib.get('name') == 'wave-vi-verified-file-scope-aggregate'
            for suite in ET.parse(path).getroot().iter('testsuite'))
        if derived or run.get('merge_proof_path'):
            if not run.get('merge_proof_path') or not run.get('merge_proof_sha256'):
                raise ValueError('A derived JUnit requires its exact native whole-file merge proof.')
            proof = (root / run['merge_proof_path']).resolve()
            if not proof.is_relative_to(root) or sha256(proof.read_bytes()).hexdigest() != run['merge_proof_sha256']:
                raise ValueError('The native whole-file merge proof is unavailable or changed.')
            if __package__:
                from .qualification_wave_vi_merge import verify_merge_report
            else:
                from qualification_wave_vi_merge import verify_merge_report
            verified = verify_merge_report(repository, proof)
            if verified['junit_sha256'] != run['junit_sha256'] or set(verified['collected_nodes']) != set(cases):
                raise ValueError('The derived JUnit is not the exact verified native aggregate.')
        else:
            if not run.get('native_run_path') or not run.get('native_run_sha256'):
                raise ValueError('The exact complete native run receipt is required for qualification.')
            receipt = (root / run['native_run_path']).resolve()
            if not receipt.is_relative_to(root):
                raise ValueError('The complete native run receipt is outside its manifest.')
            verify_complete_native_run(repository, receipt, receipt_sha256=run['native_run_sha256'],
                junit_sha256=run['junit_sha256'], nodes=cases)
    except (OSError, KeyError, ValueError) as error:
        problems.append(str(error))
    artifacts = verify_native_reports(manifest.get('artifacts', {}), root,
        current_source, manifest.get('baseline_source_sha256'))
    # Native counts remain observable after a failed provenance check, but
    # those assertions cannot qualify the current tree in any dimension.
    eligible_cases = {} if problems else cases
    requirements = reconcile_requirements(manifest.get('requirements', {}), eligible_cases, artifacts)
    routes = reconcile_routes(eligible_cases, manifest.get('routes'), artifacts)
    release_valid = any(row.get('verified') is True and row.get('role') == 'installed_release'
        and row.get('status') == 'passed' for row in artifacts.values())
    dimensions = verdicts(requirements, routes, regression_valid=not problems,
        release_valid=release_valid)
    unknown = sorted(set(manifest.get('requirements', {})) - set(REQUIREMENTS))
    return {'schema': 'stratbox.wave-vi-traceability/1', 'source_sha256': current_source,
        'manifest_sha256': sha256(manifest_path.read_bytes()).hexdigest(),
        'status': 'passed' if not problems and not unknown and all(
            row['status'] == 'passed' for row in dimensions) else 'incomplete',
        'requirements': requirements, 'routes': routes, 'verdicts': dimensions,
        'artifacts': artifacts, 'problems': problems, 'unknown_requirement_ids': unknown,
        'node_evidence_eligible': not problems,
        'eligible_node_count': len(eligible_cases),
        'executed_counts': dict(Counter(case['outcome'] for case in cases.values())),
        'skipped_nodes': [case for case in cases.values() if case['outcome'] == 'skipped'],
        'counts': dict(Counter(row['status'] for row in requirements))}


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
