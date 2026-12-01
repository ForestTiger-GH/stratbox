"""Write the final implementation decision without inventing cost acceptance."""
from pathlib import Path
from hashlib import sha256
import json

WORK = Path(__file__).resolve().parent
FINAL = WORK / 'evidence/final'


def load(path):
    return json.loads(path.read_text())


def reference(path):
    return {'path': str(path.relative_to(WORK)), 'sha256': sha256(path.read_bytes()).hexdigest()}


def main():
    frozen = load(FINAL / 'source-freeze.json')
    suite = load(FINAL / 'full-suite.json')
    trace = load(WORK / 'traceability.json')
    cost_path = FINAL / 'state-paired-impact-final-analysis.json'
    cost = load(cost_path) if cost_path.exists() else None
    specific = load(WORK / 'criterion-specific-dispositions.json')['DL-Q42']
    functional = (suite['status'] == 'passed' and suite['source_sha256'] == frozen['source_sha256']
        and specific['status'] == 'positive_executed_source_verified'
        and specific['verified_source_sha256'] == frozen['source_sha256'])
    open_costs = [] if cost is None else [row for row in cost['flags']
        if row['status'] == 'open_release_owner_decision']
    problems = []
    if not functional:
        problems.append('The final complete regression and exact supersession evidence are not reconciled.')
    if cost is None or cost['measured_source_sha256'] != frozen['source_sha256']:
        problems.append('The final source-exact paired cost dossier is not reconciled.')
    if open_costs:
        problems.append('Every measured increase above 15 percent requires an explicit cost decision; none is inferred.')
    if trace['status'] != 'passed':
        problems.append('The exact formal traceability rows retain their explicit incomplete dispositions.')
    refs = [FINAL / 'source-freeze.json', FINAL / 'full-suite.json', WORK / 'traceability.json',
        WORK / 'criterion-specific-dispositions.json']
    if cost_path.exists():
        refs.append(cost_path)
    report = {'schema': 'stratbox.wave-iv-final-decision/1',
        'source_sha256': frozen['source_sha256'], 'source_code_commit': frozen['source_commit'],
        'build_identity': frozen['build_identity'],
        'executable_tree_sha256': frozen['executable_tree_sha256'],
        'implementation': {'status': 'completed_verified' if functional else 'pending_final_reconciliation',
            'functional_outcomes': suite['outcomes'], 'executed_nodes': suite['executed_nodes'],
            'remaining_confirmed_implementation_blockers': [] if functional else ['Final complete evidence reconciliation'],
            'scope': 'The authorized Wave IV lifecycle implementation, including exact scientific-result supersession and OLD-seeded bounded impact, is distinguished from formal release cost acceptance.'},
        'formal_qualification': {'status': 'passed' if not problems else 'incomplete',
            'traceability_status': trace['status'], 'traceability_counts': trace['counts'],
            'retained_requirements': trace['retained_wave_iii']['counts'], 'open_reasons': problems,
            'release_owner_exception_assumed': False, 'pypi_release_performed': False},
        'cost_review': {'status': 'not_available' if cost is None else cost['status'],
            'measured_source_sha256': None if cost is None else cost['measured_source_sha256'],
            'open_flags': open_costs, 'decisions': [] if cost is None else cost['release_owner_decisions'],
            'native_full_value_comparator_preserved': True},
        'external_scientific_inputs': [
            {'scope': 'Original35-form and197-DBF historical publisher archives', 'status': 'unavailable_unqualified'},
            {'scope': 'Seven opt-in real SORS fixtures', 'status': 'retained_skipped'},
            {'scope': 'Unknown publisher layouts, per-bank completeness, due windows and official revision ordering',
             'status': 'outside_verified_scientific_scope'}],
        'external_input_acquisition_plan': [
            'Obtain dated original35-form and197-DBF publisher archives and the seven real SORS fixtures.',
            'Record each original URL, retrieval timestamp, publication/date scope, exact byte hash and archive member manifest before interpretation.',
            'Execute the existing standard acquisition/intake/domain/retention routes on the originals and enable all seven opt-in real SORS cases.',
            'Retain canonical proofs, exact executed outcomes and refused scopes, then refresh the scientific qualification matrix. This is external-input validation, not deferred route implementation.'],
        'measurement_rules': [
            'All original source/status/harness/native hashes remain visible, including failures and interruptions.',
            'Structural relevance never relabels historical timing, RSS, physicalSQLite bytes or SLA as final-source measurements.',
            'The67 retained samples comprise60b7 and7ad9 native executions, not67 executions of the final source.',
            'The source-edition default4MiB limit at cycle57 and separate32MiB reconstruction stream remain distinct.',
            'A synthetic count or controlled fixture grants no unavailable publisher-science certification.'],
        'evidence': [reference(path) for path in refs],
        'reporting_helper_sha256': sha256(Path(__file__).read_bytes()).hexdigest()}
    (WORK / 'final-decision.json').write_text(json.dumps(report, indent=2, sort_keys=True) + '\n')
    print(json.dumps({'implementation': report['implementation']['status'],
        'formal_qualification': report['formal_qualification']['status'], 'open_cost_flags': len(open_costs)}))


if __name__ == '__main__':
    main()
