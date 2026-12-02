"""Bind the observed B05 positive, negative and common-prefix metadata scopes.

This qualification-only derivation reads immutable native captures. It executes
no Stratbox Action, changes no limit and never rewrites an attempted-positive
refusal as completed. Run after the native captures exist.
"""
from __future__ import annotations

import argparse
from collections import Counter
from datetime import datetime, timezone
import gzip
from hashlib import sha256
import json
from pathlib import Path


SPECIFICATION_SHA256 = '56ad6de30efbe26e8c716fd579a907eebedc974de20108d2e7a9d48d1689f6c4'
CASES = (
    (1, 'product-core', 'managed-member-1', 1, 5),
    (10, 'product-core', 'managed-members-10', 1, 5),
    (100, 'product-scale', 'managed-members-100', 0, 1),
    (1000, 'product-scale', 'managed-members-1000', 0, 1),
    (10000, 'product-scale', 'managed-members-10000', 0, 1),
)
PRODUCT_DIMENSIONS = (
    'product_editions', 'product_slots', 'product_transitions',
    'product_delivery_intents', 'product_delivery_outcomes',
)
DEFAULT_PRODUCT_LIMITS = {
    'max_bytes': 67108864, 'max_members': 1000,
    'max_proof_bytes': 4194304, 'max_scan': 10000,
}
PREFIX = (
    ('binding', 'journal.commit_acceptance', 1, 0),
    ('binding', 'journal.prepare_value', 3, 0),
    ('binding', 'journal_record_encode_calls', 7, 0),
    ('binding', 'sqlite_statements', 465, 0),
    ('assembly', 'sqlite_statements', 57, 470),
    ('assembly', 'semantic_fingerprint_calls', 135, 235),
)
METADATA = (
    'accepted_uses', 'edges', 'basis_uses', 'records', 'objects',
    'bytes', 'object_bytes', 'ledger_bytes',
)


def encoded(value):
    return json.dumps(value, sort_keys=True, separators=(',', ':'), allow_nan=False).encode()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--work', type=Path, default=Path(__file__).resolve().parent)
    parser.add_argument('--output', type=Path)
    args = parser.parse_args()
    work = args.work.resolve()
    output = (args.output or work/'verification/product-membership-scope.json').resolve()
    if output.exists():
        raise FileExistsError('Derived evidence exists; select a fresh output path.')
    original_bytes = {}
    checks = {}

    def require(name, condition):
        checks[name] = bool(condition)
        if not condition:
            raise ValueError('Membership scope validation failed: ' + name)

    def read(path):
        path = path.resolve()
        data = path.read_bytes()
        previous = original_bytes.setdefault(path, data)
        require('stable_read:' + str(path.relative_to(work)), data == previous)
        return json.loads(data)

    def artifact(path):
        path = path.resolve()
        data = original_bytes.get(path, path.read_bytes())
        return {'path': str(path.relative_to(work)), 'sha256': sha256(data).hexdigest(),
                'bytes': len(data)}

    def referenced(descriptor):
        path = Path(descriptor['path'])
        if not path.is_absolute():
            path = work/path
        if not path.exists():
            # Native captures retain their original absolute execution paths.
            # Relocation changes only the local lookup, never their bytes.
            marker = '/wave-v/'
            require('relocatable_native_path:' + path.name, marker in str(path))
            path = work/str(path).split(marker, 1)[1]
        data = read(path)
        observed = artifact(path)
        require('artifact_digest:' + observed['path'], observed['sha256'] == descriptor['sha256'])
        if 'bytes' in descriptor:
            require('artifact_size:' + observed['path'], observed['bytes'] == descriptor['bytes'])
        return path.resolve(), data

    script = Path(__file__).resolve()
    script_before = script.read_bytes()
    freeze_path = work/'verification/source-freeze.json'
    freeze = read(freeze_path)
    full_path = freeze_path.parent/freeze['full_evidence']['path']
    compressed = full_path.read_bytes()
    original_bytes[full_path.resolve()] = compressed
    require('freeze_compressed_digest', sha256(compressed).hexdigest() == freeze['full_evidence']['sha256'])
    full_bytes = gzip.decompress(compressed)
    require('freeze_full_digest', sha256(full_bytes).hexdigest() == freeze['full_evidence']['uncompressed_sha256'])
    full = json.loads(full_bytes)
    require('freeze_summary_exact', all(full[k] == freeze[k] for k in ('source_sha256', 'build_identity', 'commit')))
    frozen_files = {item['path']: item['sha256'] for item in full['files']}
    requirements_path = work/'requirement-definitions.json'
    definitions = read(requirements_path)
    require('reviewed_requirement_map', definitions['reviewed'] is True
            and definitions['specification_sha256'] == SPECIFICATION_SHA256)
    criterion = definitions['rows']['PL-B05']
    require('required_positive_negative_scope', 'within admitted limits' in criterion['requirement']
            and 'typed refusal' in criterion['criterion'] and 'metadata growth' in criterion['criterion'])
    matrices = {}
    rows = []
    configurations = []
    fixture_identities = []
    harnesses = []
    measured_count = warmup_count = 0

    for members, matrix_name, name, warmups, measured in CASES:
        case_path = work/f'verification/product-case-evidence/{matrix_name}.{name}.current.json'
        case = read(case_path)
        require(name + ':case_capture_valid', case['capture_integrity_status'] == 'passed'
                and case['measurement_status'] == 'passed' and case['validation_issues'] == [])
        require(name + ':source_build', case['source_sha256'] == freeze['source_sha256']
                and case['build_identity'] == freeze['build_identity'] and case['variant'] == 'current')
        require(name + ':case_members', case['case']['members'] == members
                and case['case']['name'] == name and case['case']['criterion'] == 'PL-B05')
        require(name + ':sampling', Counter(case['actual_sample_counts'])
                == Counter({'warmup': warmups, 'measured': measured}))
        matrix_path, matrix = referenced(case['matrix_artifact'])
        matrices[matrix_name] = artifact(matrix_path)
        require(name + ':matrix_source', matrix['source_sha256'] == freeze['source_sha256']
                and matrix['variant_source_sha256']['current'] == freeze['source_sha256']
                and matrix['source_unchanged'] is True)
        _, selected_freeze = referenced(case['freeze_artifact'])
        require(name + ':selected_freeze', selected_freeze == freeze)
        descriptors = case['native_samples']
        require(name + ':sample_roles', Counter(item['role'] for item in descriptors)
                == Counter({'warmup': warmups, 'measured': measured}))
        seen = set()
        records = []
        phase_values = {phase + '.' + field: [] for phase, field, _, _ in PREFIX}
        metadata_values = {field: [] for field in METADATA}
        largest = []
        native_outcomes = Counter()
        for descriptor in descriptors:
            raw_path, raw = referenced(descriptor)
            key = (descriptor['role'], descriptor['sample_index'])
            require(name + ':distinct_sample:' + str(key), key not in seen)
            seen.add(key)
            label = name + ':' + descriptor['role'] + ':' + str(descriptor['sample_index'])
            require(label + ':native_source', raw['source_before_sha256'] == freeze['source_sha256']
                    and raw['source_after_sha256'] == freeze['source_sha256'] and raw['source_unchanged'] is True)
            require(label + ':native_build', raw['build_identity'] == freeze['build_identity']
                    and raw['commit'] == freeze['commit'])
            require(label + ':native_case', raw['case'] == case['case'] and raw['variant'] == 'current'
                    and descriptor['producer'] == 'worker_report' and descriptor['exit_code'] == 0)
            require(label + ':literal_outcome', descriptor['outcome'] == raw['outcome'])
            parent_rows = [item for item in matrix['samples']
                if item['variant'] == 'current' and item['case']['name'] == name
                and item['sample_role'] == descriptor['role'] and item['sample_index'] == descriptor['sample_index']]
            require(label + ':one_parent_row', len(parent_rows) == 1)
            parent = parent_rows[0]
            require(label + ':exact_parent_copy', all(parent.get(k) == v for k, v in raw.items())
                    and parent['sample_sha256'] == descriptor['sha256']
                    and (matrix_path.parent/parent['sample_path']).resolve() == raw_path)
            require(label + ':frozen_harness', raw['harness_sources'] == case['harness_sources']
                    == matrix['harness_sources'] and all(
                        frozen_files['scripts/' + filename] == digest
                        for filename, digest in raw['harness_sources'].items()))
            require(label + ':default_product_limits', raw['product_limits'] == DEFAULT_PRODUCT_LIMITS)
            configurations.append(raw['configuration'])
            harnesses.append(raw['harness_sources'])
            native_outcomes[raw['outcome']] += 1
            usage = raw['storage']['canonical']
            product_counts = {dimension: usage[dimension] for dimension in PRODUCT_DIMENSIONS}
            calls = raw['calls']
            if members < 1000:
                require(label + ':positive_complete', raw['outcome'] == 'completed'
                        and case['status'] == 'passed' and all(c['outcome'] == 'succeeded' for c in calls)
                        and raw['product_assessment'] == 'pass')
                require(label + ':positive_suffix', [c['action'] for c in calls[-4:]] == [
                    'command.release.assemble', 'command.product.qualify',
                    'command.product.seal', 'command.release.publish'])
                require(label + ':positive_canonical', product_counts == dict(zip(PRODUCT_DIMENSIONS, (1, 1, 1, 0, 0))))
                require(label + ':positive_normalized_counts', usage['accepted_uses'] == members + 13
                        and usage['edges'] == 6 * members + 17 and usage['basis_uses'] == 24 * members + 34
                        and usage['records'] == 7 * members + 59)
            elif members == 1000:
                require(label + ':evidence_bound', raw['outcome'] == 'bounded_refusal'
                        and case['status'] == 'incomplete' and raw['refusal'] == {
                            'action': 'command.product.qualify', 'codes': ['evidence.page_limit'], 'run_outcome': 'failed'})
                require(label + ':qualified_suffix_absent', [c['action'] for c in calls[-2:]] == [
                    'command.release.assemble', 'command.product.qualify']
                    and calls[-2]['outcome'] == 'succeeded' and calls[-1]['outcome'] == 'failed'
                    and not any(c['action'] in {'command.product.seal', 'command.release.publish'} for c in calls)
                    and all(c['outcome'] == 'succeeded' for c in calls[:-1]))
                require(label + ':no_partial_managed_state', not any(product_counts.values())
                        and usage['accepted_uses'] == 1009 and usage['objects'] > 0)
            else:
                require(label + ':declaration_bound', raw['outcome'] == 'bounded_refusal'
                        and case['status'] == 'incomplete' and raw['error']['type'] == 'StratboxValueError'
                        and raw['error']['code'] == 'product.contract_invalid'
                        and raw['refusal_scope'] == 'Requested membership exceeds the unchanged ProductLimits.max_members=1000 default at declaration admission.')
                require(label + ':zero_action_and_managed_state', not calls
                        and raw['guarantees']['zero_managed_partial_state'] is True
                        and raw['guarantees']['managed_partial_state'] == product_counts
                        and not any(product_counts.values()) and usage['accepted_uses'] == 0
                        and usage['objects'] == 0 and usage['records'] == 0)
            if members <= 1000:
                fixture_identities.append(raw['fixture_identity'])
                require(label + ':independent_member_calls', sum(c['action'] == 'command.product.bind' for c in calls) == members)
                require(label + ':complete_prefix', [c['action'] for c in calls[:4]] == [
                    'command.observations.validate', 'command.view.prepare',
                    'command.product.render', 'command.artifact.commit'])
                for phase, field, coefficient, fixed in PREFIX:
                    actual = raw['instrumentation']['counts_by_phase'][phase][field]
                    require(label + ':prefix:' + phase + '.' + field, actual == coefficient * members + fixed)
                    if descriptor['role'] == 'measured':
                        phase_values[phase + '.' + field].append(actual)
                require(label + ':bounded_fact', raw['storage']['largest_fact_bytes']
                        <= raw['configuration']['journal']['max_record_bytes'] == 16384)
            if descriptor['role'] == 'measured':
                measured_count += 1
                for field in METADATA:
                    metadata_values[field].append(usage[field])
                largest.append(raw['storage']['largest_fact_bytes'])
            else:
                warmup_count += 1
            records.append({**artifact(raw_path), 'role': descriptor['role'], 'sample_index': descriptor['sample_index'],
                'literal_outcome': raw['outcome'], 'canonical_product_counts': product_counts,
                'end_to_end_ms': raw['end_to_end_ms'], 'rss_peak_bytes': raw['rss_peak_bytes'],
                'profile_physical_bytes': raw['profile_physical_bytes'],
                'ledger_database_bytes': raw['ledger_database_bytes'], 'ledger_wal_bytes': raw['ledger_wal_bytes']})
        ranges = lambda values: {'minimum': min(values), 'maximum': max(values)}
        rows.append({'requested_members': members, 'case_evidence': artifact(case_path),
            'literal_case_status': case['status'], 'native_outcomes_all_workers': dict(native_outcomes),
            'observed_scope': ('completed_managed_edition_and_publication' if members < 1000 else
                'completed_binding_assembly_then_typed_evidence_budget_refusal' if members == 1000 else
                'typed_member_count_refusal_before_any_action'),
            'sampling': {'warmup': warmups, 'measured': measured}, 'native_reports': records,
            'common_prefix_counters_measured': {key: ranges(values) for key, values in phase_values.items() if values},
            'terminal_canonical_metadata_measured': {key: ranges(values) for key, values in metadata_values.items()},
            'largest_fact_bytes_measured': ranges(largest)})

    require('identical_all_native_operating_configurations', all(value == configurations[0] for value in configurations))
    require('identical_all_native_fixture_values', all(value == fixture_identities[0] for value in fixture_identities))
    require('exact_total_sampling', measured_count == 13 and warmup_count == 2)
    require('derivation_source_unchanged', script.read_bytes() == script_before)
    require('all_native_and_review_inputs_unchanged', all(path.read_bytes() == data for path, data in original_bytes.items()))
    report = {
        'schema': 'stratbox.product-membership-scope/1', 'role': 'product-membership-scope',
        'status': 'passed', 'qualification_status': 'passed_for_declared_positive_negative_scope',
        'reviewed': True, 'derived_at': datetime.now(timezone.utc).isoformat(),
        'requirements': ['PL-B05'],
        'supports_scopes': {
            'PL-Q61': 'Observed compact journal facts and normalized metadata growth through a 1000-member accepted binding/assembly prefix.',
            'PL-I22': 'Source-bound large-member metadata/fact measurements; bounded projections and root integrity retain their separate functional witnesses.',
        },
        'source_sha256': freeze['source_sha256'], 'build_identity': freeze['build_identity'],
        'source_commit': freeze['commit'], 'source_unchanged': True,
        'source_freeze': artifact(freeze_path), 'requirement_definitions': artifact(requirements_path),
        'requirement': criterion, 'matrices': matrices,
        'reproducer': {'path': str(script.relative_to(work)), 'sha256': sha256(script_before).hexdigest()},
        'configuration': configurations[0], 'configuration_sha256': sha256(encoded(configurations[0])).hexdigest(),
        'default_product_limits': DEFAULT_PRODUCT_LIMITS, 'fixture_identity': fixture_identities[0],
        'harness_sources': harnesses[0], 'rows': rows,
        'common_prefix_growth': [{'phase': phase, 'metric': field, 'observed_member_sizes': [1, 10, 100, 1000],
            'observed_affine_coefficient': coefficient, 'observed_fixed_term': fixed}
            for phase, field, coefficient, fixed in PREFIX],
        'positive_endpoint_growth': {'member_sizes': [1, 10, 100],
            'accepted_uses': 'N+13', 'edges': '6N+17', 'basis_uses': '24N+34', 'canonical_records': '7N+59'},
        'checks': checks, 'validation_issues': [], 'original_native_outcomes_preserved': True,
        'cost_acceptance': 'not_decided', 'release_owner_decisions': [],
        'limitations': [
            'This is a reviewed finite positive/negative B05 scope, not a completed 1000- or 10000-member managed build.',
            'The 1000-member raw report records evidence.page_limit under 4 MiB proof and 10000 scan limits; it does not identify the rejected sub-read or its exact body size.',
            'The 1000-member terminal snapshot omits qualification/seal/publication suffixes; only its binding and assembly counters are directly compared with completed smaller pipelines.',
            'The 10000-member declaration refusal executes no Action and measures no 10000-member binding or metadata population.',
            'Counter formulas and bounded fact sizes describe the observed finite fixture. They are not universal asymptotic or publisher-data guarantees.',
            'Logical canonical rows/bytes, physical database/WAL, proof objects and total profile storage remain distinct; their overlaps are not added into a new total.',
            'No large-member cold recovery or additional root/projection integrity assertion is inferred from size counters.',
            'No latency, allocation, storage-cost flag or release decision is accepted by this derivation.',
        ],
    }
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open('x') as stream:
        json.dump(report, stream, indent=2, sort_keys=True, allow_nan=False)
        stream.write('\n')
    print(json.dumps({'status': report['status'], 'role': report['role'], 'checks': len(checks),
        'measured_native_samples': measured_count, 'warmups': warmup_count,
        'output': str(output), 'sha256': sha256(output.read_bytes()).hexdigest()}, sort_keys=True))


if __name__ == '__main__':
    main()
