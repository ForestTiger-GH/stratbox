"""Assemble exact executed lifecycle and retained-evidence requirement rows.

This engineering assembly retains the reviewed scope of each requirement.
Missing nodes, required measurements and unresolved costs remain incomplete.
"""
from __future__ import annotations

import argparse
from collections import Counter
import json
from pathlib import Path
import re
import shutil
import sys
from hashlib import sha256

ROOT = Path(__file__).resolve().parents[5]
WORK = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / 'scripts'))
from qualification_wave_iv_traceability import REQUIREMENTS, qualify
from qualification_wave_ii_traceability import junit_cases, matches
from qualification_inventory import source_digest
from verify_inputs import verify_frozen_inputs, verify_native_reports

CORE = 'tests/core_target/'
INTEGRATION = 'tests/integration/standard_routes/'
SHARED = 'tests/unit/shared/'
LIFECYCLE = CORE + 'lifecycle/test_canonical_lifecycle.py'
SCIENCE = INTEGRATION + 'test_lifecycle_science.py'
DOMAINS = INTEGRATION + 'test_domain_lifecycle_qualification.py'
CURRENT = INTEGRATION + 'test_lifecycle_current_work.py'
WORKFLOW = INTEGRATION + 'test_lifecycle_processing_work.py'
MEMBERSHIP = CORE + 'test_lifecycle_membership_selection.py'
EXPECTED = SHARED + 'test_expected_membership.py'
CALENDAR = SHARED + 'test_release_calendars.py'
REVISION = CORE + 'test_temporal_revision_selection.py'
OPERANDS = SHARED + 'qualifications/test_operand_applicability.py'
CALCULATIONS = SHARED + 'qualifications/test_calculation_guards.py'
CLAIMS = SHARED + 'qualifications/test_claims_and_basis.py'
INTAKE = CORE + 'test_wave_iv_intake.py'
PORTABLE = SHARED + 'test_portable_catalog_matrix.py'
PARTIAL = INTEGRATION + 'test_partial_coverage_reuse.py'
CHANGE = INTEGRATION + 'test_lifecycle_change_action.py'
SOURCE_EVIDENCE = CORE + 'lifecycle/test_source_change_evidence.py'
SOURCE_ASSET = CORE + 'test_source_asset_basis.py'
LOGICAL_CUT = CORE + 'test_logical_basis_cut.py'
CHANGE_BUILDER = 'tests/sdk_target/test_source_change_builder.py'
RESULT_RELATIONS = CORE + 'lifecycle/test_result_relations.py'
SUPERSESSION = INTEGRATION + 'test_result_supersession.py'
SUCCESSOR_VIEW = CORE + 'lifecycle/test_supersession_machine_view.py'


# These authored routes select the relevant actual executed nodes. Every file
# must have executed cases; an unrelated passing file cannot fill a missing
# selected route. Measurements supplement these assertions independently.
Q = {
    1:(LIFECYCLE,CURRENT), 2:(CLAIMS,CORE+'test_physical_reuse_authority.py',REVISION),
    3:(PORTABLE,SHARED+'test_portable_domain_matrix.py'),
    4:(CLAIMS,CALENDAR,SHARED+'test_portable_type_registry.py'),
    5:('tests/actions_target/test_catalog_contracts.py',CORE+'test_wave_iv_action_contracts.py'),
    6:(REVISION,CALENDAR,MEMBERSHIP), 7:(CALENDAR,), 8:(CALENDAR,MEMBERSHIP),
    9:(INTAKE,MEMBERSHIP,CORE+'test_http_transport.py'),
    10:(EXPECTED,MEMBERSHIP), 11:(REVISION,), 12:(REVISION,),
    13:('tests/unit/domains/test_lifecycle_passports.py',DOMAINS),
    14:('tests/unit/macrobanks/cbr_forms/test_semantic_boundaries.py',DOMAINS),
    15:('tests/unit/macrobanks/cbr_forms/test_semantic_boundaries.py',),
    16:(INTAKE,CORE+'test_carrier_format_matrix.py',CORE+'test_physical_reuse_authority.py'),
    17:(CORE+'test_logical_output_facts.py',CORE+'test_physical_reuse_authority.py'),
    18:(INTAKE,DOMAINS), 19:(INTAKE,CORE+'test_carrier_format_matrix.py'),
    20:(INTEGRATION+'test_selective_form_exports_example.py',CORE+'test_carrier_format_matrix.py'),
    21:(EXPECTED,MEMBERSHIP,PARTIAL), 22:(EXPECTED,MEMBERSHIP),
    23:(EXPECTED,CORE+'test_member_outcomes.py'), 24:(EXPECTED,MEMBERSHIP),
    25:(EXPECTED,CORE+'test_shared_evidence_proofs.py'),
    26:(CORE+'test_member_outcomes.py','tests/actions_target/test_cascade_members.py'),
    27:(CLAIMS,SCIENCE,DOMAINS), 28:(LIFECYCLE,CORE+'test_logical_acceptance.py'),
    29:(SCIENCE,CORE+'test_reuse_qualification.py',LIFECYCLE),
    30:(OPERANDS,CALCULATIONS,SCIENCE), 31:(OPERANDS,CALCULATIONS,LIFECYCLE),
    32:(CALCULATIONS,OPERANDS,SCIENCE), 33:(OPERANDS,CALCULATIONS),
    34:('tests/domains_target/sors/','tests/cbr_sors_restoration/test_staged_route.py'),
    35:(CLAIMS,SCIENCE,DOMAINS,CURRENT),
    36:(LIFECYCLE,CORE+'test_structural_dependency_bindings.py',CORE+'test_repeat_dependency_bindings.py',CURRENT),
    37:(LIFECYCLE,), 38:(LIFECYCLE,), 39:(LIFECYCLE,),
    40:(LIFECYCLE,), 41:(LIFECYCLE,CORE+'test_source_state_canonical_validation.py'),
    42:(LIFECYCLE,CURRENT), 43:(LIFECYCLE,PARTIAL), 44:(LIFECYCLE,),
    45:(CURRENT,PARTIAL,SCIENCE,WORKFLOW), 46:(CURRENT,WORKFLOW),
    47:(LIFECYCLE,WORKFLOW), 48:(CURRENT,),
    49:(WORKFLOW,CORE+'test_effect_claims_and_recovery.py'), 50:(WORKFLOW,),
    51:(LIFECYCLE,CORE+'test_state_evidence_ledger.py'),
    52:(LIFECYCLE,CORE+'test_source_state_projection.py'),
    53:(LIFECYCLE,CORE+'test_source_state_capacity_reservations.py'),
    54:(LIFECYCLE,CORE+'test_state_evidence_ledger.py'),
    55:(LIFECYCLE,CORE+'test_wave_iii_recovery.py',CORE+'test_wave_iii_recovery_suffix.py'),
    56:(LIFECYCLE,CORE+'test_source_state_retention.py'),
    57:(CORE+'test_typed_diagnostics.py',CORE+'test_scope_diagnostics.py'),
    58:(CORE+'test_optional_observer_dispatch.py',CORE+'test_notification_actions.py',
        CORE+'test_notification_consumption.py'),
    59:(CORE+'lifecycle/test_sdk_views.py','tests/sdk_target/test_state_evidence_machine.py'),
    60:('tests/actions_target/test_catalog_contracts.py',CORE+'test_wave_iv_action_contracts.py',WORKFLOW),
    61:('tests/unit/domains/test_lifecycle_passports.py',DOMAINS),
    62:(CORE+'test_storage_schema_cutover.py',),
    63:('tests/architecture_target/test_wave_ii_boundaries.py',PORTABLE),
    64:('tests/architecture_target/test_wave_iv_qualification.py',),
}
for _number in range(35, 45):
    Q[_number] = (*Q[_number], CHANGE)
for _number in (35, 37, 39, 42, 43, 44):
    Q[_number] = (*Q[_number], SOURCE_EVIDENCE, SOURCE_ASSET, CHANGE_BUILDER)
for _number in (44, 45, 46):
    Q[_number] = (*Q[_number], LOGICAL_CUT)
Q[9] = (*Q[9], CORE + 'test_http_failure_diagnostics.py')
Q[15] = (*Q[15], 'tests/unit/macrobanks/cbr_forms/test_source_flakes.py',
    'tests/unit/macrobanks/cbr_forms/test_retained_model_inputs.py')
Q[32] = (*Q[32], INTEGRATION + 'test_numerical_grain.py',
    CORE + 'test_service.py::test_numeric_precision_and_formula_contracts',
    'tests/unit/macrobanks/cbr_forms/test_formula_account_plan.py')
for _number in (32, 33):
    Q[_number] = (*Q[_number], INTEGRATION + 'test_calculation_quantity_outputs.py')
for _number in (42, 43, 44, 45, 55, 56):
    Q[_number] = (*Q[_number], RESULT_RELATIONS, SUPERSESSION)
Q[59] = (*Q[59], SUCCESSOR_VIEW)

I = {
    1:('tests/architecture_target/test_wave_ii_boundaries.py',CLAIMS),
    2:('tests/unit/domains/test_lifecycle_passports.py',DOMAINS),
    3:('tests/actions_target/test_catalog_contracts.py',WORKFLOW),
    4:('tests/architecture_target/test_wave_ii_boundaries.py',),
    5:(CLAIMS,CORE+'test_physical_reuse_authority.py'), 6:(SCIENCE,CLAIMS),
    7:(EXPECTED,MEMBERSHIP), 8:(CALENDAR,REVISION),
    9:(OPERANDS,REVISION,DOMAINS), 10:(SCIENCE,OPERANDS),
    11:(OPERANDS,CALCULATIONS,LIFECYCLE), 12:(LIFECYCLE,CORE+'test_logical_acceptance.py'),
    13:(LIFECYCLE,), 14:(LIFECYCLE,SCIENCE), 15:(LIFECYCLE,),
    16:(CORE+'test_effect_evidence.py',CORE+'test_notification_consumption.py'),
    17:(CORE+'test_effect_claims_and_recovery.py',WORKFLOW),
    18:(CORE+'test_state_evidence_ledger.py',LIFECYCLE),
    19:(CALENDAR,EXPECTED,LIFECYCLE),
    20:(CORE+'test_wave_iii_recovery.py',LIFECYCLE),
    21:(CORE+'test_optional_observer_dispatch.py',),
    22:('tests/unit/domains/test_lifecycle_passports.py',DOMAINS,WORKFLOW),
    23:('tests/domains_target/sors/',CALCULATIONS),
    24:('tests/architecture_target/test_wave_iv_qualification.py',),
}
for _number in (14, 20):
    I[_number] = (*I[_number], CHANGE, SOURCE_EVIDENCE, LOGICAL_CUT)
I[6] = (*I[6], SOURCE_ASSET, SOURCE_EVIDENCE)
I[12] = (*I[12], SOURCE_EVIDENCE, LOGICAL_CUT)
for _number in (5, 12, 13, 14, 19, 20):
    I[_number] = (*I[_number], RESULT_RELATIONS, SUPERSESSION)

ARTIFACTS_BY_REQUIREMENT = {
    **{f'DL-Q{k:02d}':['calendar_coverage'] for k in (7,8,10,22,23,24,25)},
    'DL-Q03':['installed_release'], 'DL-Q26':['structures'],
    'DL-Q32':['index_arithmetic','named_formula'],
    'DL-Q35':['basis_scale'], 'DL-Q37':['basis_scale','cold_queries'],
    'DL-Q40':['impact_scale'], 'DL-Q50':['finite_refresh'],
    'DL-Q51':['retained_scale','kep2_scale'], 'DL-Q52':['retained_scale','basis_scale'],
    'DL-Q53':['lifecycle_recovery'], 'DL-Q55':['lifecycle_recovery'],
    'DL-Q56':['sustained_cycles'], 'DL-Q60':['prepared','migration'],
    'DL-Q61':['domain_matrix','inventory','migration'],
    'DL-Q62':['cutover'], 'DL-Q63':['architecture','installed_release'],
    'DL-Q64':['full_suite','test_migration','performance_review'],
    'DL-P01':['calendar_coverage'], 'DL-P02':['retained_scale'],
    'DL-P03':['calendar_coverage'], 'DL-P04':['retained_scale'],
    'DL-P05':['basis_scale'], 'DL-P06':['impact_scale'],
    'DL-P07':['sustained_cycles'], 'DL-P08':['structures'],
    'DL-P09':['finite_refresh'], 'DL-P10':['kep2_scale'],
    'DL-P11':['cold_queries'], 'DL-P12':['lifecycle_recovery'],
    'DL-I03':['inventory','prepared'], 'DL-I18':['retained_scale','basis_scale'],
    'DL-I19':['calendar_coverage','impact_scale','cold_queries'],
    'DL-I22':['inventory','migration','domain_matrix','prepared'],
    'DL-I24':['full_suite','test_migration','performance_review'],
    'D00':['inventory','migration'], 'D01':['inventory'],
    'D02':['domain_matrix','calendar_coverage'], 'D03':['installed_release'],
    'D04':['calendar_coverage','retained_scale'], 'D05':['domain_matrix'],
    'D06':['basis_scale','impact_scale','lifecycle_recovery'],
    'D07':['finite_refresh'], 'D08':['prepared','migration'],
    'D09':['domain_matrix','migration'], 'D10':['installed_release'],
    'D11':['cutover','installed_release'],
    'D12':['full_suite','test_migration','performance_review','installed_release'],
}

STAGE_NODES = {
    0:('tests/architecture_target/test_wave_iv_qualification.py',),
    1:(PORTABLE,CLAIMS), 2:(CALENDAR,REVISION,DOMAINS), 3:(INTAKE,),
    4:(EXPECTED,MEMBERSHIP,PARTIAL), 5:(SCIENCE,OPERANDS,CALCULATIONS),
    6:(LIFECYCLE,), 7:(WORKFLOW,CURRENT),
    8:('tests/actions_target/test_catalog_contracts.py',CORE+'test_wave_iv_action_contracts.py'),
    9:('tests/unit/domains/test_lifecycle_passports.py',DOMAINS),
    10:(CORE+'lifecycle/test_sdk_views.py',CORE+'test_notification_consumption.py'),
    11:(CORE+'test_storage_schema_cutover.py',),
    12:('tests/architecture_target/test_wave_iv_qualification.py',),
}
for _number in (6, 10):
    STAGE_NODES[_number] = (*STAGE_NODES[_number], CHANGE, SOURCE_EVIDENCE, CHANGE_BUILDER, LOGICAL_CUT)
STAGE_NODES[6] = (*STAGE_NODES[6], RESULT_RELATIONS, SUPERSESSION)
STAGE_NODES[10] = (*STAGE_NODES[10], SUCCESSOR_VIEW)


RETAINED_ARTIFACTS = {
    'Q27': ('structures',), 'Q29': ('retained_scale',), 'Q30': ('retained_scale',),
    'Q35': ('projection_quota',), 'Q69': ('kep2_scale',),
    'Q75': ('inventory', 'migration', 'prepared'),
    'Q77': ('installed_release',), 'Q78': ('test_migration',),
}


def retained_requirements(cases, artifacts, source_sha256):
    text = (WORK.parents[1] / 'release-0-31/wave-iii/acceptance-matrix.md').read_text(encoding='utf-8')
    rows=[]
    for line in text.splitlines():
        if not re.match(r'^\| Q\d\d \|',line):
            continue
        cells=[value.strip() for value in line.strip('|').split('|')]
        references=re.findall(r'`(tests/[^`]+)`',cells[3])
        missing=[ref for ref in references if not any(matches(node,ref) for node in cases)]
        actual={node:case for node,case in cases.items() if any(matches(node,ref) for ref in references)}
        names = RETAINED_ARTIFACTS.get(cells[0], ())
        missing_artifacts = [name for name in names if artifacts.get(name, {}).get('verified') is not True
            or artifacts.get(name, {}).get('status') != 'passed'
            or artifacts.get(name, {}).get('source_sha256') != source_sha256]
        passed=bool(actual) and not missing and not missing_artifacts and all(case['outcome']=='passed' for case in actual.values())
        rows.append({'id':'WIII-'+cells[0],'claim':cells[1],'status':'passed' if passed else 'incomplete',
            'nodes':sorted(actual),'missing_references':missing,
            'artifacts': list(names), 'missing_or_incomplete_artifacts': missing_artifacts,
            'limitations': ['Large workload and publisher scope remain qualified by the bound artifact; small passing assertions alone establish no scale claim.'],
            'outcomes':dict(Counter(case['outcome'] for case in actual.values()))})
    return {'status':'passed' if len(rows)==78 and all(row['status']=='passed' for row in rows) else 'incomplete',
        'requirements':rows,'counts':dict(Counter(row['status'] for row in rows))}


def assemble(junit_path, collected_path, artifact_definitions, claims_path):
    verify_frozen_inputs()
    verify_native_reports(artifact_definitions)
    target=WORK/'evidence/final/pytest.xml'
    if junit_path.resolve()!=target.resolve():shutil.copyfile(junit_path,target)
    cases=junit_cases(target)
    claims=json.loads(claims_path.read_text(encoding='utf-8'))
    specific=json.loads((WORK/'criterion-specific-dispositions.json').read_text(encoding='utf-8'))
    if set(claims) != set(REQUIREMENTS) or any(not isinstance(value, str) or not value.strip() for value in claims.values()):
        raise ValueError('Every one of the 113 substantive criterion claims must be authored exactly; titles cannot replace missing claims.')
    all_prefixes={**{f'DL-Q{k:02d}':v for k,v in Q.items()},
        **{f'DL-I{k:02d}':v for k,v in I.items()}, **{f'D{k:02d}':v for k,v in STAGE_NODES.items()}}
    rows={}
    for identifier,title in REQUIREMENTS.items():
        prefixes=all_prefixes.get(identifier,())
        nodes=sorted(node for node in cases if any(matches(node,prefix) for prefix in prefixes))
        missing=[prefix for prefix in prefixes if not any(matches(node,prefix) for node in cases)]
        rows[identifier]={'reviewed':True,'claim':claims[identifier],
            'nodes':nodes,'artifacts':ARTIFACTS_BY_REQUIREMENT.get(identifier,[]),
            'open_scopes':['Required executed route missing: '+prefix for prefix in missing],
            'limitations':['Real publisher fixture scope stays separate from controlled synthetic qualification.']}
        if identifier == 'DL-Q32':
            rows[identifier]['limitations'].append(
                'Named exact formula/model arithmetic is exercised independently. Generic aggregation remains unqualified without a disjoint coverage proof; an arithmetic sum supplies no publisher or universal aggregation claim.')
        if identifier in specific:
            disposition = specific[identifier]
            exact = disposition.get('required_exact_nodes', [])
            missing_exact = [node for node in exact if cases.get(node, {}).get('outcome') != 'passed']
            if (disposition.get('status') != 'positive_executed_source_verified'
                    or disposition.get('verified_source_sha256') != source_digest(ROOT)
                    or not exact or missing_exact):
                rows[identifier]['open_scopes'].append(disposition['open_required_scope'])
            else:
                rows[identifier]['nodes'] = sorted(set(rows[identifier]['nodes']) | set(exact))
    collected=[line.strip() for line in collected_path.read_text(encoding='utf-8').splitlines()
        if line.startswith('tests/') and '::' in line]
    frozen=json.loads((WORK/'evidence/final/source-freeze.json').read_text())
    manifest={'requirements':rows,'artifacts':artifact_definitions,
        'test_run':{'source_before_sha256':frozen['source_sha256'],
            'source_after_sha256':source_digest(ROOT),'junit_path':'evidence/final/pytest.xml',
            'junit_sha256':sha256(target.read_bytes()).hexdigest(),'collected_nodes':collected}}
    path=WORK/'traceability-manifest.json';path.write_text(json.dumps(manifest,indent=2,sort_keys=True)+'\n')
    report=qualify(ROOT,path);report['retained_wave_iii']=retained_requirements(cases, report['artifacts'], report['source_sha256'])
    if report['retained_wave_iii']['status']!='passed':report['status']='incomplete'
    (WORK/'traceability.json').write_text(json.dumps(report,indent=2,sort_keys=True)+'\n')
    table=['# Executed lifecycle acceptance and invariants','',
        'Every row binds the exact executed node IDs and separately reviewed artifact scope. Missing or incomplete evidence remains visible.','',
        '| Requirement | Scope | Decision | Evidence nodes | Supplemental artifacts |',
        '|---|---|---|---:|---|']
    table += ['| '+row['id']+' | '+row['title']+' | '+row['status']+' | '+str(len(row['nodes']))+' | '+', '.join(row['artifacts'])+' |'
        for row in report['requirements']]
    table += ['',f"Retained Wave III requirements: {report['retained_wave_iii']['counts']}.",'']
    (WORK/'acceptance-matrix.md').write_text('\n'.join(table),encoding='utf-8')
    return report


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--junit',type=Path,required=True)
    parser.add_argument('--collected',type=Path,required=True)
    parser.add_argument('--artifacts',type=Path,required=True)
    parser.add_argument('--claims',type=Path,required=True)
    args=parser.parse_args()
    result=assemble(args.junit,args.collected,json.loads(args.artifacts.read_text()),args.claims)
    print(json.dumps({key:result[key] for key in ('status','counts','problems','executed_counts')}))
    return result['status']!='passed'


if __name__=='__main__':raise SystemExit(main())
