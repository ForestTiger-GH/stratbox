"""Reconcile Wave II and retained Wave I criteria with executed JUnit cases.

Missing reports, missing cases, failures and undispositioned skips remain
blocking. A collected test or a literal reference never establishes a pass.
"""
from __future__ import annotations

import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import xml.etree.ElementTree as ET


CORE = 'tests/core_target/'
ARCH = 'tests/architecture_target/'
SDK = 'tests/sdk_target/'
ACTION = 'tests/actions_target/'
INTEGRATION = 'tests/integration/standard_routes/'


def files(prefix, *names):
    return tuple(prefix + 'test_' + name + '.py' for name in names)


# Each file prefix expands to the actual executed node IDs in the result. The
# file names are deliberately explicit; adding an unrelated test cannot fill a
# missing criterion through a loose substring match.
CRITERIA = (
    ('WII-A01', 'Exact baseline and qualified owner graph', files(ARCH, 'wave_ii_boundaries'), ('baseline', 'architecture', 'migration')),
    ('WII-A02', 'Five package owners and four action composition levels', files(ARCH, 'final_owners') + files(ACTION, 'catalog_contracts'), ('architecture', 'inventory', 'contracts')),
    ('WII-A03', 'Qualified material access and one technical owner', files(CORE, 'functional_materials', 'carrier_format_matrix', 'physical_streaming', 'component_acceptance', 'reuse_qualification', 'physical_reuse_authority'), ('architecture',)),
    ('WII-A04', 'Physical sharing preserves independent logical provenance', files(CORE, 'logical_output_facts', 'reused_boundaries', 'output_obligations_and_generations', 'logical_acceptance', 'component_acceptance', 'scalar_input_provenance', 'execution_adversarial', 'reuse_qualification', 'reuse_qualification_views', 'physical_reuse_authority'), ('architecture', 'performance')),
    ('WII-A05', 'One authoritative Effects protocol and no blind repeat', files(CORE, 'effect_owner', 'effect_evidence', 'effect_claims_and_recovery', 'effect_retention', 'scoped_provider_authority') + files(INTEGRATION, 'effect_restart', 'effect_process_death'), ('architecture', 'migration')),
    ('WII-A06', 'One coordinator and one bounded worker pool', files(CORE, 'service', 'scheduling', 'service_failure_drain', 'execution_composition'), ('architecture',)),
    ('WII-A07', 'Plan, instance and effect admission retain exact catalog seals', files(CORE, 'binding_admission', 'admission_bounds', 'scientific_binding_admission') + files(ACTION, 'intent_and_plan_seal', 'partial_and_effect_admission', 'provider_declarations'), ('plans',)),
    ('WII-A08', 'Commands and domain methods receive only scoped capabilities', files(ARCH, 'wave_ii_boundaries') + files(CORE, 'binding_admission', 'scoped_provider_access', 'scoped_provider_authority', 'execution_adversarial') + files(ACTION, 'provider_declarations'), ('architecture',)),
    ('WII-A09', 'Generic execution consumes declarative output policies', files(ARCH, 'wave_ii_boundaries') + files(CORE, 'carrier_format_matrix', 'logical_output_facts', 'source_state_authority', 'execution_adversarial'), ('architecture', 'plans')),
    ('WII-A10', 'Bounded scheduling, ownership, generations and result lifetime', files(CORE, 'scheduling', 'value_lifecycle', 'buffer_accounting', 'staged_ownership', 'structural_value_ownership', 'component_acceptance', 'scalar_input_provenance', 'component_capacity_diagnostics', 'output_obligations_and_generations', 'reuse_qualification', 'physical_reuse_authority') + files(SDK, 'close_lifecycle'), ('performance',)),
    ('WII-A11', 'Logical acceptance commits mandatory facts before authority', files(CORE, 'journal_diagnostic_failure', 'output_obligations_and_generations', 'execution_obligations', 'stage_facts', 'logical_output_facts', 'logical_acceptance', 'component_acceptance', 'scalar_input_provenance', 'component_capacity_diagnostics', 'source_state_authority'), ('architecture',)),
    ('WII-A12', 'Diagnostics retain primary causes and independent occurrences', files(CORE, 'diagnostic_registration', 'diagnostic_outputs', 'scope_diagnostics', 'typed_diagnostics', 'component_capacity_diagnostics', 'reuse_qualification', 'reuse_qualification_views', 'physical_reuse_authority') + files(ACTION, 'material_reader_applicability'), ('inventory',)),
    ('WII-A13', 'Mandatory journal failures remain distinct from optional delivery', files(CORE, 'optional_observer_dispatch', 'journal_diagnostic_failure', 'service_failure_drain', 'execution_adversarial', 'effect_observation_concurrency'), ('performance',)),
    ('WII-A14', 'Notifications consume committed facts across all scope levels', files(CORE, 'notification_actions', 'notification_consumption') + files(INTEGRATION, 'journal_delivery'), ('architecture',)),
    ('WII-A15', 'Processing assessment has one independent functional owner', files(CORE, 'processing_assessment', 'processing_basis') + files(INTEGRATION, 'selective_restart_state'), ('architecture', 'migration')),
    ('WII-A16', 'Retention, materialization, publication and delivery stay distinct', files(CORE, 'storage_effects', 'maintenance', 'named_materials', 'destination_fulfillment') + files(INTEGRATION, 'product_coverage'), ('architecture', 'migration')),
    ('WII-A17', 'Runtime profile owns one service and one provider set', files(SDK, 'persistent_profile_and_recovery', 'direct_service', 'close_lifecycle'), ('architecture', 'release')),
    ('WII-A18', 'Recovery preserves checkpoints, unknown effects and fencing', files(CORE, 'recovery_adversarial', 'recovery_export_limits', 'recovery_notification_review', 'effect_claims_and_recovery') + files(SDK, 'persistent_profile_and_recovery'), ('architecture', 'performance')),
    ('WII-A19', 'All actions, composites and concrete plans are accounted for', files(ACTION, 'catalog_contracts', 'preparation', 'control_integrity'), ('inventory', 'plans', 'contracts')),
    ('WII-A20', 'All five domains and actual method bindings are preserved', ('tests/domains_target/cbr/', 'tests/domains_target/fns/', 'tests/domains_target/minfin/', 'tests/domains_target/rosstat/', 'tests/domains_target/frank_rg/'), ('inventory', 'migration', 'contracts')),
    ('WII-A21', 'Executable locators and portable types resolve when installed', ('tests/unit/shared/test_portable_catalog_matrix.py', 'tests/unit/shared/test_portable_domain_matrix.py', 'tests/unit/shared/test_portable_type_registry.py'), ('inventory', 'release', 'contracts')),
    ('WII-A22', 'Exact scientific values, grain, evidence and coverage survive', files(INTEGRATION, 'numerical_grain', 'selected_cbr_forms', 'timeseries', 'adjustment_acceptance') + ('tests/domains_target/sors/',), ('plans', 'migration')),
    ('WII-A23', 'Retired modules, aliases and private helper cycles are absent', files(ARCH, 'wave_ii_boundaries', 'final_owners'), ('architecture', 'migration')),
    ('WII-A24', 'Comparable measurements preserve bounded resource growth', files(CORE, 'scheduling', 'buffer_accounting') + ('tests/performance/test_observability_bounds.py',), ('performance',)),
    ('WII-A25', 'Plan and storage cutover preserve original bytes and unknown receipts', files(CORE, 'storage_schema_cutover', 'effect_claims_and_recovery') + files(ACTION, 'intent_and_plan_seal'), ('plans', 'release', 'cutover')),
    ('WII-A26', 'Full local regression and installed distribution gates executed', files(ARCH, 'qualification_inventory', 'qualification_evidence', 'wave_ii_boundaries', 'wave_ii_qualification'), ('inventory', 'release', 'full_suite')),
    ('WII-A27', 'Current documentation, examples and package publication agree', files(INTEGRATION, 'selective_collector_example', 'selective_form_exports_example'), ('release', 'documentation')),
    ('WII-A28', 'Operational qualification limits and later-wave scope are explicit', (), ('scope_limits',)),
)


E2E_ROUTES = (
    ('E2E01', 'CBR escrow retained workbook, interpretation and qualified history', ('tests/unit/cbr_escrow/', 'tests/domains_target/cbr/test_qualified_histories.py') + files(INTEGRATION, 'source_lifecycle', 'product_coverage'), ()),
    ('E2E02', 'CBR corporate lending/APK exact grain, derivation and workbook replay', ('tests/unit/cbr_statistics/',) + files(INTEGRATION, 'numerical_grain'), ()),
    ('E2E03', 'CBR reporting forms and explicit flow-period contracts', ('tests/domains_target/cbr/test_archive_route.py', 'tests/unit/macrobanks/cbr_forms/') + files(INTEGRATION, 'selected_cbr_forms') + files(CORE, 'component_acceptance', 'reuse_qualification'), ()),
    ('E2E04', 'DBF exact CSV representations and ZIP members', files(INTEGRATION, 'selective_form_exports_example') + files(CORE, 'carrier_format_matrix'), ('performance', 'release')),
    ('E2E05', 'Selected CBR original collection and incomplete markers', files(INTEGRATION, 'selective_collector_example') + ('tests/domains_target/cbr/test_selective_publications.py',), ()),
    ('E2E06', 'Rosstat reviewed KEP2 observations, products and rich-record limits', ('tests/domains_target/rosstat/test_tables.py', 'tests/domains_target/rosstat/test_selected_products.py', 'tests/domains_target/rosstat/test_runtime.py'), ('limits',)),
    ('E2E07', 'Rosstat published population/industry support boundaries', ('tests/domains_target/rosstat/test_publications.py', 'tests/domains_target/rosstat/test_tables.py'), ()),
    ('E2E08', 'FNS exact legal-entity/SME values, source evidence and portable representation', ('tests/domains_target/fns/',), ()),
    ('E2E09', 'Minfin budget/fund periods, exact values and product contracts', ('tests/domains_target/minfin/',), ()),
    ('E2E10', 'Frank RG supplied files, selection, maintenance and archive prerequisites', ('tests/domains_target/frank_rg/',) + files(CORE, 'maintenance'), ()),
    ('E2E11', 'Bounded SORS scientific state, infeasibility and exact serialization', ('tests/domains_target/sors/', 'tests/cbr_sors_restoration/test_snapshots.py', 'tests/cbr_sors_restoration/test_staged_route.py'), ()),
    ('E2E12', 'Independent/shared branches and partial member acceptance', files(CORE, 'member_outcomes', 'scheduling', 'execution_adversarial', 'logical_acceptance', 'component_acceptance', 'scalar_input_provenance', 'structural_value_ownership'), ()),
    ('E2E13', 'Committed facts to notification intent, receipt and cursor', files(INTEGRATION, 'journal_delivery') + files(CORE, 'notification_actions', 'notification_consumption'), ()),
    ('E2E14', 'Persistent checkpoint, actual baseline reopen and fenced restore', files(SDK, 'persistent_profile_and_recovery') + files(CORE, 'recovery_adversarial', 'effect_claims_and_recovery'), ('cutover',)),
)


def junit_cases(path):
    cases = {}
    for case in ET.parse(path).getroot().iter('testcase'):
        classname = case.attrib.get('classname', '')
        parts = classname.split('.')
        split = next((index for index, part in enumerate(parts) if part.startswith('Test')), len(parts))
        filename = '/'.join(parts[:split]) + '.py'
        prefix = '::'.join(parts[split:])
        nodeid = filename + '::' + (prefix + '::' if prefix else '') + case.attrib['name']
        outcome = 'failed' if case.find('failure') is not None else 'error' if case.find('error') is not None else 'skipped' if case.find('skipped') is not None else 'passed'
        item = {'nodeid': nodeid, 'outcome': outcome, 'seconds': float(case.attrib.get('time', 0))}
        if outcome == 'skipped':
            item['reason'] = case.find('skipped').attrib.get('message', '')
        if nodeid in cases:
            raise ValueError('Duplicate executed node ID: ' + nodeid)
        cases[nodeid] = item
    if not cases:
        raise ValueError('The JUnit report has no executed test cases')
    return cases


def matches(nodeid, prefix):
    if prefix.endswith('/'):
        return nodeid.startswith(prefix)
    if prefix.endswith('.py'):
        return nodeid.startswith(prefix + '::')
    return nodeid == prefix or nodeid.startswith(prefix + '[')


def gate_status(name, report):
    if name == 'architecture':
        return report.get('counts', {}).get('violations') == 0 and report.get('counts', {}).get('retired_consumer_imports') == 0 and report.get('source', {}).get('unchanged') is True
    if name == 'inventory':
        return (report.get('counts', {}).get('violations') == 0
            and report.get('counts', {}).get('runtime', {}).get('violations') == 0
            and report.get('source', {}).get('unchanged') is True)
    if name == 'plans':
        counts = report.get('counts', {})
        return (counts.get('fixtures', 0) > 0 and counts.get('prepared_after') == counts.get('fixtures')
            and counts.get('unexplained_differences') == 0 and not counts.get('uncovered_composites', ['missing'])
            and not counts.get('binding_admission_failures', ['missing']) and report.get('source_unchanged') is True)
    if name == 'release':
        return report.get('result') == 'passed' and report.get('source_unchanged') is True
    if name == 'migration':
        return report.get('status') == 'passed' and report.get('unresolved') == [] and bool(report.get('entries'))
    if name == 'contracts':
        return report.get('status') == 'passed' and report.get('unresolved') == [] and bool(report.get('counts'))
    if name == 'cutover':
        return report.get('status') == 'passed' and len(report.get('checks', [])) >= 15 and report.get('unknown_status_preserved') is True and report.get('fresh_claim_admitted') is False
    if name == 'limits':
        return report.get('status') == 'passed' and report.get('source_unchanged') is True and bool(report.get('cases'))
    if name == 'performance':
        return report.get('status') == 'passed' and report.get('unexplained_regressions') == [] and bool(report.get('cases'))
    # These gates are reviewed records with their substantive evidence. Their
    # filenames alone never suffice; the author must retain review conclusions.
    return report.get('status') == 'passed' and bool(report.get('evidence'))


def reconcile(cases, definitions, gates, *, allowed_skips=()):
    allowed = set(allowed_skips)
    result = []
    for identifier, description, prefixes, required in definitions:
        missing = [prefix for prefix in prefixes if not any(matches(nodeid, prefix) for nodeid in cases)]
        selected = [row for nodeid, row in cases.items() if any(matches(nodeid, prefix) for prefix in prefixes)]
        blocking = [row['nodeid'] for row in selected if row['outcome'] != 'passed' and not (row['outcome'] == 'skipped' and row['nodeid'] in allowed)]
        missing_gates = [name for name in required if name not in gates]
        failed_gates = [name for name in required if name in gates and not gates[name]['passed']]
        status = 'FAIL' if blocking or failed_gates else 'BLOCKED' if missing or missing_gates else 'PASS'
        result.append({'id': identifier, 'criterion': description, 'status': status,
            'test_prefixes': list(prefixes), 'executed_cases': selected,
            'counts': dict(Counter(row['outcome'] for row in selected)),
            'missing_tests': missing, 'blocking_tests': blocking, 'required_gates': list(required),
            'missing_gates': missing_gates, 'failed_gates': failed_gates})
    return result


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--junit', type=Path, required=True)
    parser.add_argument('--gate', action='append', default=[], help='NAME=executed-or-reviewed-report.json')
    parser.add_argument('--wave-i', type=Path, default=Path(__file__).resolve().parents[1] / 'docs_old/2.0/current-how/core-0-29-traceability.json')
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args(argv)
    cases = junit_cases(args.junit)
    gates = {}
    for value in args.gate:
        name, filename = value.split('=', 1)
        path = Path(filename)
        content = path.read_bytes()
        report = json.loads(content)
        gates[name] = {'path': str(path), 'sha256': sha256(content).hexdigest(), 'passed': gate_status(name, report)}
    previous = json.loads(args.wave_i.read_text())
    retained = [(row['id'], row['criterion'], tuple(row['test_nodeid_prefixes']), ()) for row in previous['criteria']]
    original = reconcile(cases, retained, gates)
    criteria = reconcile(cases, CRITERIA, gates)
    routes = reconcile(cases, E2E_ROUTES, gates)
    report = {'schema': 'stratbox.functional-core-traceability/1', 'junit': str(args.junit),
        'junit_sha256': sha256(args.junit.read_bytes()).hexdigest(), 'gates': gates,
        'counts': dict(Counter(row['outcome'] for row in cases.values())),
        'criteria': criteria, 'retained_wave_i_criteria': original, 'e2e_routes': routes,
        'skipped_cases': [row for row in cases.values() if row['outcome'] == 'skipped'],
        'status': 'passed' if all(row['status'] == 'PASS' for row in (*criteria, *original, *routes)) else 'incomplete',
        'limits': ['Executed prefix matching establishes traceability, not scientific completeness beyond the declared fixture scope.',
            'The exact architecture, migration, performance and cutover reports are independent required gates.',
            'No unavailable real-data case is counted as executed success.']}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2, sort_keys=True) + '\n')
    print(json.dumps({'output': str(args.output), 'status': report['status'], 'counts': report['counts'],
        'criteria': dict(Counter(row['status'] for row in criteria)),
        'retained_wave_i': dict(Counter(row['status'] for row in original))}))
    return int(report['status'] != 'passed')


if __name__ == '__main__':
    raise SystemExit(main())
