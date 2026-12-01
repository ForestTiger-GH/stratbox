"""Bind reviewed native qualification reports to one exact final package.

Native report identities retain their own algorithms. This helper validates
those identities against the full file manifest, stores raw report hashes and
refuses missing, failed, source-changed or foreign-source inputs.
"""
from __future__ import annotations

import argparse
from hashlib import sha256
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[5]
WORK = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / 'scripts'))
from qualification_inventory import source_digest
from verify_inputs import verify_entry, verify_frozen_inputs, verify_native_reports


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def transferred_actions(report, item, frozen):
    bridge_entry = {'path': item['transfer_path'], 'sha256': item['transfer_sha256']}
    bridge_path = verify_entry(bridge_entry)
    bridge = json.loads(bridge_path.read_text())
    require(bridge['schema'] == 'stratbox.wave-iv-source-transfer/1' and bridge['status'] == 'passed',
        'The source transfer is not an independently reviewed completed bridge.')
    require(bridge['source_sha256'] == frozen['source_sha256']
        and bridge['target_native_identity'] == frozen['native_lifecycle_scale_source_sha256'],
        'The transfer belongs to another target package or native source tree.')
    require(bridge['source_freeze_sha256'] == sha256((WORK/'evidence/final/source-freeze.json').read_bytes()).hexdigest(),
        'The target source manifest differs from the reviewed transfer.')
    require(bridge.get('reviewed') is True and bridge.get('reviewer') and bridge.get('decision')
        and bridge.get('no_final_timing_transfer') is True,
        'Transfer scope, independent review or timing limitation is absent.')
    old_path = verify_entry({'path': bridge['original_freeze_path'], 'sha256': bridge['original_freeze_sha256']})
    old = json.loads(old_path.read_text())
    require(old['source_sha256'] == bridge['original_source_sha256']
        and old['native_lifecycle_scale_source_sha256'] == bridge['original_native_identity'],
        'The original package manifest does not establish the stated source.')
    differences = {name: (old['files'].get(name), frozen['files'].get(name))
        for name in set(old['files']) | set(frozen['files'])
        if old['files'].get(name) != frozen['files'].get(name)}
    actual = {row['path']: (row['original_sha256'], row['final_sha256']) for row in bridge['changed_files']}
    require(actual == differences and all(row.get('impact_review') for row in bridge['changed_files']),
        'The transfer lacks an exact disposition for every changed executable/test/example/package input.')
    native_path = WORK/item['path']
    digest = sha256(native_path.read_bytes()).hexdigest()
    rows = [row for row in bridge['transfers'] if row['path'] == item['path'] and row['sha256'] == digest]
    require(len(rows) == 1, 'This exact native capture has no unique reviewed transfer.')
    selected = rows[0]
    require(report['source_identity'] == bridge['original_native_identity']
        and selected['original_status'] == report['status']
        and selected['original_start_identity'] == report['source_identity']
        and selected['original_end_identity'] == report['source_identity_end'],
        'Original native source/status metadata was changed or omitted.')
    require(report['assertions_passed'] is True and report['case']['status'] == 'passed'
        and selected.get('reviewed_claim') and selected.get('limitations'),
        'Successful actual workload assertions or their reviewed scope are absent.')
    for field in ('family', 'members', 'rows'):
        if field in report['case']:
            require(selected.get(field) == report['case'][field], 'Transferred workload dimensions differ.')
    def workload_kind(case):
        if case.get('family'):
            return ('structures', case['family'])
        if case.get('rows') is not None:
            return ('kep2',)
        if case.get('issues') is not None:
            return ('mixed-refresh',)
        raise ValueError('The native lifecycle workload kind is not established.')
    matching = []
    for fresh in bridge['fresh_validations']:
        path = verify_entry(fresh)
        data = json.loads(path.read_text())
        if data['source_identity'] == frozen['native_lifecycle_scale_source_sha256']:
            check(data, 'actions_scale', frozen)
        else:
            adoption = bridge.get('fresh_validation_source_transfer', {})
            require(adoption.get('status') == 'passed' and adoption.get('reviewed') is True
                and adoption.get('target_source_sha256') == frozen['source_sha256']
                and adoption.get('target_native_identity') == frozen['native_lifecycle_scale_source_sha256'],
                'The predecessor smoke has no independently reviewed final impact-only adoption.')
            predecessor_path = verify_entry({'path':adoption['original_freeze_path'],
                'sha256':adoption['original_freeze_sha256']})
            predecessor = json.loads(predecessor_path.read_text())
            require(predecessor['source_sha256'] == adoption['original_source_sha256']
                and predecessor['native_lifecycle_scale_source_sha256'] == adoption['original_native_identity'],
                'Predecessor smoke source manifest differs.')
            delta = {name:(predecessor['files'].get(name),frozen['files'].get(name))
                for name in set(predecessor['files'])|set(frozen['files'])
                if predecessor['files'].get(name)!=frozen['files'].get(name)}
            described = {row['path']:(row['original_sha256'],row['final_sha256'])
                for row in adoption['changed_files']}
            require(delta == described and adoption.get('reviewed_scope'),
                'Impact-only smoke adoption omits a changed executable input or its scope.')
            require(any(row['path']==fresh['path'] and row['sha256']==fresh['sha256']
                for row in adoption['artifacts']), 'This exact predecessor smoke is not adopted.')
            check(data, 'actions_scale', predecessor)
        if workload_kind(data['case']) == workload_kind(report['case']):
            matching.append(data)
    require(matching, 'No final-source executed smoke validates the transferred workload family.')
    return {'algorithm': 'reviewed_unchanged_executed_path_transfer',
        'original_identity': report['source_identity'], 'target_identity': bridge['target_native_identity'],
        'bridge_path': item['transfer_path'], 'bridge_sha256': item['transfer_sha256'],
        'scope': 'Structural completion and resource bounds; original timings remain descriptive.'}


def check(report, kind, frozen, item=None):
    canonical, build = frozen['source_sha256'], frozen['build_identity']
    if kind in {'reviewed_component_scope', 'reviewed_retained_structure', 'reviewed_mapping_boundary'}:
        import reviewed_components
        function = {'reviewed_component_scope': reviewed_components.component,
            'reviewed_retained_structure': reviewed_components.retained,
            'reviewed_mapping_boundary': reviewed_components.mapping}[kind]
        return function(report, item, frozen)
    if kind == 'actions_scale_transfer':
        return transferred_actions(report, item, frozen)
    if kind == 'installed_release':
        require(report['result'] == 'passed' and report['source_unchanged'] is True, 'Installed qualification is incomplete or source changed.')
        require(report['source_build_identity'] == build, 'Installed source build differs from the frozen package.')
        require(len(report['steps']) == 16 and all(step['exit_code'] == 0 for step in report['steps']), 'An installed step failed or is absent.')
        for name in ('installed_contract_smoke', 'sdist_installed_contract_smoke'):
            require(report[name]['build_identity'] == build, 'Installed contract probe imported a different package.')
            require(report[name]['status'] == 'passed', 'An installed contract probe failed.')
        for name in ('installed_example_catalog', 'sdist_installed_example_catalog'):
            require(report[name]['status'] == 'passed' and report[name]['catalog_examples'] == 19
                and report[name]['build_identity'] == build, 'Installed examples are incomplete or imported another package.')
        return {'algorithm': 'packaged_code_and_resources', 'identity': build}
    if kind == 'inventory':
        require(report['counts']['violations'] == 0 and not any(report['violations'].values())
            and report['source']['unchanged'], 'Catalog inventory has unresolved violations or source changed.')
        require(report['source']['source_before_sha256'] == report['source']['source_after_sha256'] == canonical, 'Catalog inventory source differs.')
        return {'algorithm': 'length_framed_source_tree', 'identity': canonical}
    if kind == 'architecture':
        require(not report['violations'] and report['source']['unchanged'], 'Architecture has unresolved violations or source changed.')
        require(report['source']['source_sha256'] == canonical, 'Architecture source differs.')
        return {'algorithm': 'length_framed_source_tree', 'identity': canonical}
    if kind == 'prepared':
        require(report['source_unchanged'] and report['current']['source_before_sha256'] == report['current']['source_after_sha256'] == canonical, 'Prepared comparison source differs or changed.')
        counts = report['counts']
        require(counts['fixtures'] == counts['prepared_after'] == 54 and counts['composites_prepared_after'] == 38, 'Prepared fixture or composite census is incomplete.')
        require(not counts['binding_admission_failures'] and not counts['uncovered_composites'] and counts['unexplained_differences'] == 0, 'Prepared comparison has unresolved differences.')
        require(report['harness_sha256'] == frozen['files']['scripts/compare_prepared_plans.py'], 'Prepared comparison harness changed.')
        return {'algorithm': 'length_framed_source_tree', 'identity': canonical}
    if kind == 'actions_scale':
        require(report['case']['status'] == 'passed' and report['status'] == 'passed'
            and report['assertions_passed'] is True, 'A lifecycle scale case failed.')
        require(report['source_unchanged'] is True and report['source_identity_end'] == report['source_identity'],
            'Lifecycle scale source changed during execution.')
        require(report['source_identity'] == frozen['native_lifecycle_scale_source_sha256'], 'Lifecycle scale belongs to another Python/harness tree.')
        return {'algorithm': 'python_sources_plus_lifecycle_and_structural_harnesses', 'identity': report['source_identity']}
    if kind == 'storage_scale':
        require(report['status'] == 'passed' and report['source_digest'] == canonical, 'Storage scale failed or belongs to another source tree.')
        require(report['script_sha256'] == frozen['files']['scripts/benchmark_lifecycle_evidence.py'], 'Storage scale harness differs.')
        require(report['implementation_identity'] == build, 'Storage scale build differs.')
        return {'algorithm': 'length_framed_source_tree', 'identity': canonical}
    if kind == 'retained_scale':
        require(report['status'] == 'passed' and report['source_unchanged'] is True, 'Retained scale is incomplete or source changed.')
        require(report['source_sha256'] == canonical and report['executable_tree_sha256'] == frozen['executable_tree_sha256'], 'Retained matrix source or executable tree differs.')
        require(report['harness_sha256'] == frozen['files']['scripts/benchmark_state_evidence.py'], 'Retained worker differs.')
        require(len(report['samples']) == 67 and all(sample['outcome'] == 'passed' for sample in report['samples']), 'Retained 67-sample matrix is incomplete.')
        return {'algorithm': 'tracked_and_untracked_src_scripts_tests_pyproject', 'identity': report['executable_tree_sha256']}
    if kind == 'calendar_coverage':
        require(report['status'] == 'passed' and report['source_unchanged'] is True and report['source_sha256'] == canonical, 'Calendar or coverage matrix is incomplete or source differs.')
        require(report['harness_sha256'] == frozen['files']['scripts/benchmark_data_lifecycle.py'], 'Calendar/coverage harness differs.')
        require(len(report['samples']) == 42 and all(sample['status'] == 'passed' for sample in report['samples']), 'Calendar/coverage one-warmup five-sample matrix is incomplete.')
        return {'algorithm': 'length_framed_source_tree', 'identity': canonical}
    if kind == 'cold_supplement':
        require(report['status'] == 'passed' and report['source_digest'] == canonical, 'Cold point-query supplement failed or source differs.')
        require(report['frozen_helper_sha256'] == frozen['files']['scripts/benchmark_lifecycle_evidence.py'], 'Cold query helper differs.')
        require(sha256(report['reproduction_source'].encode()).hexdigest() == report['reproduction_sha256'], 'Cold query reproduction code changed.')
        return {'algorithm': 'length_framed_source_tree', 'identity': canonical}
    if kind == 'canonical':
        require(report['status'] == 'passed' and report['source_sha256'] == canonical, 'The scoped native report is incomplete or belongs to another source tree.')
        return {'algorithm': 'length_framed_source_tree', 'identity': canonical}
    raise ValueError('Unknown reviewed native report kind: ' + kind)


def collect(configuration):
    freeze_path = WORK / 'evidence/final/source-freeze.json'
    frozen = verify_frozen_inputs()
    require(source_digest(ROOT) == frozen['source_sha256'], 'Final product no longer matches its frozen source.')
    definitions = {}
    for name, group in configuration.items():
        files = []
        for item in group['reports']:
            path = (WORK / item['path']).resolve()
            require(path.is_relative_to(WORK.resolve()), 'Native report path is outside the retained engineering evidence.')
            report = json.loads(path.read_text())
            binding = check(report, item['kind'], frozen, item)
            for field, expected in item.get('expected', {}).items():
                actual = report
                for part in field.split('/'):
                    actual = actual[part]
                require(actual == expected, 'Native workload dimension differs: ' + item['path'] + ':' + field)
            for supporting in binding.get('supporting_reports', []):
                reference = {**supporting, 'native_kind': 'reviewed_exact_native_support'}
                if reference not in files:
                    files.append(reference)
            for relation in ('minimum', 'maximum'):
                for field, bound in item.get(relation, {}).items():
                    actual = report
                    for part in field.split('/'):
                        actual = actual[part]
                    require(type(actual) in (int, float) and
                        (actual >= bound if relation == 'minimum' else actual <= bound),
                        'Native workload resource bound differs: ' + item['path'] + ':' + field)
            files.append({'path': item['path'], 'sha256': sha256(path.read_bytes()).hexdigest(),
                'native_kind': item['kind'], 'validated_native_identity': binding})
            if item['kind'] == 'actions_scale_transfer':
                reference = {'path': item['transfer_path'], 'sha256': item['transfer_sha256'],
                    'native_kind': 'reviewed_source_transfer'}
                if reference not in files:
                    files.append(reference)
        require(files and group.get('reviewed_claim', '').strip(), 'A scoped artifact needs actual report inputs and a substantive reviewed claim.')
        if group.get('measurement', False):
            require(any(item['native_kind'] in {'actions_scale', 'actions_scale_transfer', 'storage_scale', 'retained_scale',
                'calendar_coverage', 'cold_supplement', 'reviewed_component_scope', 'reviewed_retained_structure'} for item in files), 'A measurement artifact needs an actual executed workload report.')
        for reproduction in group.get('reproduction_files', []):
            verify_entry(reproduction)
            files.append({**reproduction, 'native_kind': 'exact_reproduction_source'})
        result = {'schema': 'stratbox.wave-iv-qualified-artifact/1', 'status': 'passed',
            'source_sha256': frozen['source_sha256'], 'artifact': name,
            'reviewed_claim': group['reviewed_claim'], 'measurement': group.get('measurement', False),
            'limitations': group.get('limitations', []), 'native_reports': files,
            'measurement_scope': group.get('measurement_scope', 'declared_native_scope'),
            'source_manifest_sha256': sha256(freeze_path.read_bytes()).hexdigest(),
            'assembly_helper_sha256': sha256(Path(__file__).read_bytes()).hexdigest()}
        path = WORK / 'evidence/final' / (name + '-artifact.json')
        path.write_text(json.dumps(result, indent=2, sort_keys=True) + '\n')
        definitions[name] = {'path': str(path.relative_to(WORK)), 'sha256': sha256(path.read_bytes()).hexdigest(),
            'source_sha256': frozen['source_sha256'], 'status': 'passed',
            'measurement': result['measurement']}
    require(source_digest(ROOT) == frozen['source_sha256'], 'Product source changed during artifact assembly.')
    verify_frozen_inputs()
    verify_native_reports(definitions)
    (WORK / 'artifact-definitions.json').write_text(json.dumps(definitions, indent=2, sort_keys=True) + '\n')
    return definitions


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--inputs', type=Path, required=True)
    args = parser.parse_args()
    result = collect(json.loads(args.inputs.read_text()))
    print(json.dumps({'artifacts': sorted(result)}))


if __name__ == '__main__':
    main()
