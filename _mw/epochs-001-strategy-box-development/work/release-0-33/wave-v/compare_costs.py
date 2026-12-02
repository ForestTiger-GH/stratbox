"""Validate paired native Wave V costs and preserve unresolved cost decisions.

This qualification helper reads existing evidence; it never runs a benchmark,
changes source or rewrites a native capture. A passed measurement check is
separate from release qualification. Every inherited Wave IV flag remains open.
"""
from __future__ import annotations

import argparse
from collections import defaultdict
from datetime import datetime, timezone
from hashlib import sha256
import json
import math
from pathlib import Path
import statistics
import subprocess

REVIEW_PERCENT = 15.0
CASES = {
    'W01-small': dict(workload='W01', observations=8, source_uses=1, ports=1),
    'W02-ports-3': dict(workload='W02', observations=32, source_uses=10, ports=3),
    'W03-sources-50': dict(workload='W03', observations=15000, source_uses=50, ports=1),
}
PRODUCT_TABLES = ('product_editions', 'product_slots', 'product_transitions',
                  'product_delivery_intents', 'product_delivery_outcomes')
ADDITIVE_DEFAULTS = {
    'max_product_editions': 100000, 'max_product_slots': 100000,
    'max_product_transitions': 1000000, 'max_product_delivery_intents': 100000,
    'max_product_delivery_outcomes': 1000000, 'payload_codecs': None,
}
HISTORICAL_IDS = {
    ('W01-small', 'core_pipeline_wall_ms'): 'W01-core',
    ('W01-small', 'elapsed_wall_ms'): 'W01-end-to-end',
    ('W01-small', 'peak_python_allocated_bytes'): 'W01-allocations',
    ('W02-ports-3', 'elapsed_wall_ms'): 'W02-end-to-end',
    ('W02-ports-3', 'peak_python_allocated_bytes'): 'W02-allocations',
}


class EvidenceError(ValueError):
    def __init__(self, code, detail):
        self.code, self.detail = code, detail
        super().__init__(detail)


def require(condition, code, detail):
    if not condition:
        raise EvidenceError(code, detail)


def digest(path):
    return sha256(Path(path).read_bytes()).hexdigest()


def canonical_digest(value):
    return sha256(json.dumps(value, sort_keys=True, separators=(',', ':'), allow_nan=False).encode()).hexdigest()


def document(path):
    path = Path(path).resolve()
    require(path.is_file(), 'evidence.file_missing', str(path))
    body = path.read_bytes()
    value = json.loads(body, parse_constant=lambda value: (_ for _ in ()).throw(
        EvidenceError('evidence.nonfinite_json', value)))
    require(isinstance(value, dict), 'evidence.mapping_required', str(path))
    return value, {'path': str(path), 'sha256': sha256(body).hexdigest(), 'bytes': len(body)}


def finite_number(value, name, *, nonnegative=True):
    require(type(value) in (int, float) and math.isfinite(value)
            and (not nonnegative or value >= 0), 'evidence.metric_invalid', name)
    return value


def executable_tree(repository):
    """Use exactly benchmark_state_evidence._tree_identity's file algorithm."""
    names = subprocess.check_output(['git', 'ls-files', '-co', '--exclude-standard'],
        cwd=repository, text=True).splitlines()
    result = sha256()
    for name in sorted(set(names)):
        path = repository / name
        if not path.is_file() or not (name.startswith(('src/', 'scripts/', 'tests/')) or name == 'pyproject.toml'):
            continue
        result.update(name.encode() + b'\0')
        with path.open('rb') as stream:
            while block := stream.read(1024 * 1024):
                result.update(block)
    return result.hexdigest()


def resolve_raw_directory(report_path, declared):
    supplied = Path(declared)
    candidate = report_path.parent / supplied.name
    result = supplied if supplied.is_dir() else candidate
    require(result.is_dir(), 'evidence.native_directory_missing', str(supplied))
    return result.resolve()


def expected_fixture(name):
    return {'name': name, **CASES[name], 'repetitions': 5, 'warmups': 1,
            'generated_output': False, 'carrier': 'source_dataset'}


def distributions(values):
    require(bool(values), 'evidence.samples_missing', 'A distribution needs actual measured samples.')
    values = [finite_number(value, 'distribution', nonnegative=False) for value in values]
    ordered = sorted(values)
    position = (len(ordered) - 1) * .95
    lower = int(position)
    p95 = ordered[lower] + (ordered[min(lower + 1, len(ordered) - 1)] - ordered[lower]) * (position - lower)
    return {'sample_count': len(values), 'median': statistics.median(values),
            'range': [ordered[0], ordered[-1]], 'p95_interpolated': p95, 'samples': values}


def compare_numbers(baseline, target):
    before, after = distributions(baseline), distributions(target)
    left, right = before['median'], after['median']
    ratio = right / left if left > 0 else None
    max_ratio = after['range'][1] / before['range'][1] if before['range'][1] > 0 else None
    return {'baseline': before, 'target': after, 'absolute_median_delta': right - left,
            'target_to_baseline_median_ratio': ratio,
            'median_increase_percent': (ratio - 1) * 100 if ratio is not None else None,
            'target_to_baseline_maximum_ratio': max_ratio,
            'ratio_limitation': None if ratio is not None else 'A zero or negative baseline has no finite relative ratio.'}


def validate_capture(path, variant, repository_override=None):
    path = Path(path).resolve()
    report, artifact = document(path)
    require(report.get('schema') == 'stratbox.state-evidence-matrix/1', 'evidence.schema', str(path))
    require(report.get('status') == 'passed' and report.get('source_trees_unchanged') is True,
            'evidence.capture_not_passed', str(path))
    require(report.get('quick') is False and report.get('allocation_tracking') is True,
            'evidence.measurement_policy', 'The paired scope requires full samples with identical allocation tracking.')
    require(set(report.get('variants', {})) == {variant}, 'evidence.variant', str(path))
    fixtures = report.get('fixtures', [])
    require(len(fixtures) == len(CASES) and {item.get('name') for item in fixtures} == set(CASES),
            'evidence.fixture_set', str(path))
    for fixture in fixtures:
        require(fixture == expected_fixture(fixture['name']), 'evidence.fixture_shape', fixture['name'])
    raw_directory = resolve_raw_directory(path, report['raw_directory'])
    manifest, manifest_artifact = document(raw_directory / 'matrix.json')
    for key in ('schema', 'variants', 'fixtures', 'allocation_tracking', 'quick', 'created_at', 'measurement_notes'):
        require(report[key] == manifest.get(key), 'evidence.native_manifest_mismatch', key)
    native_build = report['variants'][variant]
    repository = Path(repository_override or native_build['repository']).resolve()
    require(repository.is_dir(), 'evidence.repository_missing', str(repository))
    actual_tree = executable_tree(repository)
    require(actual_tree == native_build['executable_tree_sha256'], 'evidence.source_changed', str(repository))
    revision = subprocess.check_output(['git', 'rev-parse', native_build['git_revision'] + '^{commit}'],
        cwd=repository, text=True).strip()
    require(revision == native_build['git_revision'], 'evidence.revision_invalid', str(repository))
    harness = repository / 'scripts/benchmark_state_evidence.py'
    harness_text = harness.read_text(encoding='utf-8')
    require('subprocess.run(command, cwd=repository' in harness_text
            and "tempfile.TemporaryDirectory(prefix='stratbox-state-benchmark-')" in harness_text,
            'evidence.fresh_process_harness', str(harness))
    samples = report.get('samples', [])
    require(len(samples) == 18, 'evidence.sample_count', variant)
    grouped, native_artifacts, streams, starts, names = defaultdict(list), [], set(), set(), set()
    invariant = None
    storage_configuration = None
    for embedded in samples:
        fixture = embedded.get('fixture', {})
        name, role, index = fixture.get('name'), embedded.get('sample_role'), embedded.get('sample_index')
        require(name in CASES and fixture == expected_fixture(name), 'evidence.sample_fixture', str(name))
        require(role in {'warmup', 'measured'} and type(index) is int, 'evidence.sample_role', str(name))
        expected_name = f'{name}-{variant}-{role}-{index:02d}.json'
        require(Path(embedded.get('raw_path', '')).name == expected_name,
                'evidence.native_locator', expected_name)
        raw_path = raw_directory / expected_name
        raw, native_artifact = document(raw_path)
        require({key: value for key, value in embedded.items() if key != 'raw_path'} == raw,
                'evidence.native_body_mismatch', expected_name)
        require(expected_name not in names, 'evidence.duplicate_native', expected_name)
        names.add(expected_name)
        require(raw.get('schema') == 'stratbox.state-evidence-sample/1'
                and raw.get('variant') == variant, 'evidence.native_sample_schema', expected_name)
        require(raw.get('outcome') == 'passed' and raw.get('run_outcome') == 'succeeded'
                and raw.get('diagnostics') == [], 'evidence.sample_not_successful', expected_name)
        require(raw.get('executable_tree_sha256') == actual_tree
                and raw.get('git_revision') == native_build['git_revision'],
                'evidence.sample_build_mismatch', expected_name)
        require(raw.get('allocation_tracking') is True
                and raw.get('python_allocation', {}).get('traceback_frames') == 1,
                'evidence.allocation_policy', expected_name)
        current = {key: raw.get(key) for key in ('configuration', 'python', 'sqlite', 'platform',
                                               'implementation_identity', 'version')}
        require(all(current.get(key) for key in ('python', 'sqlite', 'platform', 'implementation_identity', 'version')),
                'evidence.environment_missing', expected_name)
        if invariant is None:
            invariant = current
        require(current == invariant, 'evidence.within_variant_configuration_changed', expected_name)
        require(raw.get('instrumentation', {}).get('notes'), 'evidence.instrumentation_missing', expected_name)
        stream = raw.get('journal_checkpoint', {}).get('stream_id')
        started = raw.get('started_at')
        require(isinstance(stream, str) and stream and stream not in streams,
                'evidence.store_reuse', expected_name)
        require(isinstance(started, str) and started not in starts,
                'evidence.sample_start_reused', expected_name)
        datetime.fromisoformat(started)
        streams.add(stream); starts.add(started)
        for field in ('core_pipeline_wall_ms', 'elapsed_wall_ms', 'peak_rss_bytes'):
            finite_number(raw.get(field), field)
        finite_number(raw['python_allocation'].get('peak_bytes'), 'python_allocation.peak_bytes')
        for phase in ('fixture', 'invocation', 'scientific_verification', 'projection', 'query', 'proof_and_value_read'):
            finite_number(raw['phase_ms'].get(phase), 'phase_ms.' + phase)
        require(math.isclose(raw['core_pipeline_wall_ms'],
                raw['phase_ms']['invocation'] + raw['phase_ms']['projection'], rel_tol=1e-12, abs_tol=1e-6)
                and raw['elapsed_wall_ms'] >= raw['core_pipeline_wall_ms'],
                'evidence.phase_accounting', expected_name)
        require(raw['worker'].get('calls') == 1, 'evidence.physical_work_changed', expected_name)
        require(raw['unique_payload_roots'] == 1, 'evidence.payload_multiplicity', expected_name)
        require(raw['scientific_input'].get('rows') == fixture['observations']
                and raw['scientific_input'].get('columns') == ['subject', 'value'],
                'evidence.scientific_shape', expected_name)
        identity = raw.get('value_identity')
        require(isinstance(identity, str) and len(identity) == 64
                and raw.get('scientific_output_identities') == [identity] * fixture['ports'],
                'evidence.value_readback', expected_name)
        require(isinstance(raw.get('source_use_sequence_identity'), str)
                and len(raw['source_use_sequence_identity']) == 64, 'evidence.source_identity_missing', expected_name)
        require(raw['query']['links_per_logical_result'] == [fixture['source_uses']] * fixture['ports'],
                'evidence.source_link_coverage', expected_name)
        require(raw['source_applied_through'] == raw['journal_checkpoint']['tail'],
                'evidence.projection_incomplete', expected_name)
        require(raw['journal_records']['largest_bytes'] <= raw['configuration']['journal']['max_record_bytes'],
                'evidence.journal_bound_changed', expected_name)
        require(not any(kind.startswith('product.') and count for kind, count
                        in raw['journal_records']['event_kinds'].items()),
                'evidence.implicit_managed_fact', expected_name)
        for storage_name in ('storage_before', 'storage_after'):
            state = raw[storage_name]
            selected_storage = {owner: {key: state[owner][key]
                for key in ('journal_mode', 'synchronous', 'page_size')}
                for owner in ('ledger_sqlite', 'source_sqlite')}
            if storage_configuration is None:
                storage_configuration = selected_storage
            require(selected_storage == storage_configuration,
                    'evidence.storage_policy_changed_within_capture', expected_name + ':' + storage_name)
            require(sum(state['physical_bytes'].values()) == state['total_physical_bytes'],
                    'evidence.physical_accounting', expected_name + ':' + storage_name)
            for table, count in state['ledger_sqlite']['rows'].items():
                if table.startswith('product_'):
                    require(count == 0, 'evidence.implicit_managed_work', expected_name + ':' + table)
        if variant == 'target':
            require(set(PRODUCT_TABLES) <= raw['storage_after']['ledger_sqlite']['rows'].keys(),
                    'evidence.product_index_inventory_missing', expected_name)
        native_artifact.update(case=name, sample_role=role, sample_index=index,
                               stream_id=stream, started_at=started)
        log = raw_path.with_suffix('.log')
        require(log.is_file(), 'evidence.native_log_missing', str(log))
        native_artifact['log'] = {'path': str(log), 'sha256': digest(log), 'bytes': log.stat().st_size}
        native_artifacts.append(native_artifact)
        grouped[name].append(raw)
    for name, items in grouped.items():
        require(sorted((item['sample_index'], item['sample_role']) for item in items)
                == [(0, 'warmup'), *[(index, 'measured') for index in range(1, 6)]],
                'evidence.fresh_sample_policy', name)
        chronological = [datetime.fromisoformat(item['started_at'])
                         for item in sorted(items, key=lambda item: item['sample_index'])]
        require(all(left < right for left, right in zip(chronological, chronological[1:])),
                'evidence.warmup_order', name)
        require(len({canonical_digest(item['scientific_input']) for item in items}) == 1
                and len({item['value_identity'] for item in items}) == 1
                and len({item['source_use_sequence_identity'] for item in items}) == 1,
                'evidence.within_case_identity_changed', name)
        measured = [item for item in items if item['sample_role'] == 'measured']
        summary = [item for item in report.get('summary', []) if item.get('case') == name and item.get('variant') == variant]
        require(len(summary) == 1 and summary[0].get('samples') == 5
                and summary[0].get('outcomes') == {'passed': 5}, 'evidence.summary_outcomes', name)
        for metric in ('elapsed_wall_ms', 'core_pipeline_wall_ms', 'peak_rss_bytes'):
            recomputed = distributions([item[metric] for item in measured])
            declared = summary[0][metric]
            require(all(math.isclose(declared[key], recomputed[value], rel_tol=1e-12, abs_tol=1e-9)
                        for key, value in (('p50', 'median'), ('p95', 'p95_interpolated')))
                    and declared['minimum'] == recomputed['range'][0]
                    and declared['maximum'] == recomputed['range'][1], 'evidence.summary_metric', name + ':' + metric)
    actual_files = {file.name for file in raw_directory.glob('*.json') if file.name != 'matrix.json'}
    require(actual_files == names, 'evidence.unaccounted_native_files', str(raw_directory))
    return {'report': report, 'artifact': artifact, 'manifest_artifact': manifest_artifact,
            'repository': str(repository), 'grouped': dict(grouped), 'invariant': invariant,
            'storage_configuration': storage_configuration,
            'harness': {'path': str(harness), 'sha256': digest(harness)},
            'build': {**native_build, 'implementation_identity': invariant['implementation_identity'],
                      'version': invariant['version'], 'current_tree_verified': True},
            'native_artifacts': native_artifacts,
            'fresh_process_evidence': {'warmups_per_case': 1, 'measured_fresh_samples_per_case': 5,
                'distinct_store_streams': len(streams), 'distinct_started_at': len(starts),
                'harness_fresh_subprocess_and_directory_verified': True,
                'limitation': 'Native reports contain no PID; fresh-process ownership is established by the unchanged harness and distinct native store identities.'}}


def settings_comparison(baseline, target):
    require(set(baseline) == set(target), 'evidence.configuration_sections', 'Configuration sections differ.')
    for key in ('execution', 'journal', 'source_state', 'original_source_defaults'):
        require(baseline[key] == target[key], 'evidence.settings_changed', key)
    old, new = baseline['original_journal_defaults'], target['original_journal_defaults']
    require(old.keys() <= new.keys(), 'evidence.journal_default_removed', 'Existing journal defaults were removed.')
    require(all(new[key] == value for key, value in old.items()),
            'evidence.journal_default_changed', 'A pre-existing journal capacity or policy default changed.')
    additions = {key: value for key, value in new.items() if key not in old}
    require(all(key in ADDITIVE_DEFAULTS and ADDITIVE_DEFAULTS[key] == value for key, value in additions.items()),
            'evidence.unreviewed_default_addition', json.dumps(additions, sort_keys=True))
    return {'full_configuration_equal': baseline == target, 'explicit_settings_equal': True,
            'pre_existing_defaults_equal': True, 'target_only_defaults': additions,
            'configuration_sha256': {'baseline': canonical_digest(baseline), 'target': canonical_digest(target)},
            'scope': 'Identical explicit execution/journal/source settings and all pre-existing defaults; additive product quotas and an unbound optional codec parameter are disclosed separately.'}


def metric_values(sample):
    values = {
        'core_pipeline_wall_ms': sample['core_pipeline_wall_ms'],
        'elapsed_wall_ms': sample['elapsed_wall_ms'],
        'peak_rss_bytes': sample['peak_rss_bytes'],
        'peak_python_allocated_bytes': sample['python_allocation']['peak_bytes'],
        'tracemalloc_metadata_bytes': sample['python_allocation']['tracer_memory_bytes'],
    }
    for phase in ('before', 'after'):
        store = sample['storage_' + phase]
        physical, canonical, source = store['physical_bytes'], store['canonical'], store['source']
        entries = {
            'physical_total': store['total_physical_bytes'],
            'physical_database': physical.get('database', 0),
            'physical_wal': physical.get('wal', 0),
            'physical_shared_memory': physical.get('shared_memory', 0),
            'physical_immutable_objects': physical.get('immutable_objects', 0),
            'physical_ledger_database': physical.get('database', 0) - source['physical_bytes'].get('database', 0),
            'physical_ledger_wal': physical.get('wal', 0) - source['physical_bytes'].get('wal', 0),
            'physical_source_database': source['physical_bytes'].get('database', 0),
            'physical_source_wal': source['physical_bytes'].get('wal', 0),
            'logical_ledger_pages': store['ledger_sqlite']['pages'] * store['ledger_sqlite']['page_size'],
            'logical_source_pages': store['source_sqlite']['pages'] * store['source_sqlite']['page_size'],
            'logical_canonical_facts': canonical['bytes'],
            'logical_proof_objects': canonical['object_bytes'],
            'logical_source_hot': source['hot_bytes'],
            'logical_source_archive': source['archive_bytes'],
            'logical_ledger_encoded_cells': sum(store['ledger_sqlite']['encoded_cell_bytes'].values()),
            'logical_source_encoded_cells': sum(store['source_sqlite']['encoded_cell_bytes'].values()),
        }
        values.update({key + '_' + phase + '_bytes': finite_number(value, key) for key, value in entries.items()})
    for key in tuple(values):
        if key.endswith('_after_bytes'):
            prefix = key[:-len('_after_bytes')]
            values[prefix + '_growth_bytes'] = values[key] - values[prefix + '_before_bytes']
    return values


def cost_reasons(metric, comparison):
    reasons = []
    increase = comparison['median_increase_percent']
    if increase is not None and increase > REVIEW_PERCENT:
        reasons.append('comparable_median_increase_over_15_percent')
    maximum_ratio = comparison['target_to_baseline_maximum_ratio']
    if maximum_ratio is not None and maximum_ratio > 1 + REVIEW_PERCENT / 100:
        reasons.append('observed_upper_range_increase_over_15_percent')
    return reasons


def review_observations(metric, comparison):
    """Keep smaller changes visible without converting them into approval gates."""
    reasons = []
    increase = comparison['median_increase_percent']
    if increase is not None and 0 < increase <= REVIEW_PERCENT:
        reasons.append('positive_median_delta_within_15_percent_review_threshold')
    maximum_ratio = comparison['target_to_baseline_maximum_ratio']
    if maximum_ratio is not None and 1 < maximum_ratio <= 1 + REVIEW_PERCENT / 100:
        reasons.append('upper_range_delta_within_documented_15_percent_envelope')
    if metric.startswith(('physical_', 'logical_')) and comparison['absolute_median_delta'] > 0:
        reasons.append('positive_storage_delta_visible_for_review')
    if comparison['baseline']['median'] == 0 and comparison['target']['median'] > 0:
        reasons.append('positive_zero_cost_requires_attribution_before_boundary_classification')
    return reasons


def canonical_boundary(metric, comparison, measured):
    """A positive-zero byte change needs a newly populated canonical owner."""
    if comparison['baseline']['median'] != 0 or comparison['target']['median'] <= 0:
        return None
    owners = {
        'logical_canonical_facts': ('canonical', 'records'),
        'logical_proof_objects': ('canonical', 'objects'),
        'physical_immutable_objects': ('canonical', 'objects'),
        'logical_source_hot': ('source', 'hot_records'),
        'logical_source_archive': ('source', 'archive_records'),
    }
    matched = next((prefix for prefix in owners if metric.startswith(prefix + '_')), None)
    if matched is None:
        return None
    phase = metric[len(matched) + 1:-len('_bytes')]
    if phase not in {'before', 'after', 'growth'}:
        return None
    owner, counter = owners[matched]
    def count(sample):
        if phase == 'growth':
            return sample['storage_after'][owner][counter] - sample['storage_before'][owner][counter]
        return sample['storage_' + phase][owner][counter]
    counts = {label: distributions([count(sample) for sample in samples])
              for label, samples in measured.items()}
    if not all(value == 0 for value in counts['baseline']['samples']) or not all(
            value >= 1 for value in counts['target']['samples']):
        return None
    return {'status': 'attributed_new_canonical_population', 'owner': owner, 'counter': counter,
        'phase': phase, 'observed_counts': counts,
        'criterion': 'A previously empty canonical record/object population now contains at least one actual native record/object and has a positive measured byte cost.',
        'limitation': 'The native owner/counter identifies the resource boundary. This does not isolate a causal function-level latency increment.'}


def phase_and_counter_distributions(samples):
    result = {}
    for section in ('phase_ms',):
        names = sorted({key for sample in samples for key in sample.get(section, {})})
        result[section] = {key: distributions([sample[section].get(key, 0) for sample in samples]) for key in names}
    for section in ('counts_by_phase', 'cumulative_call_ms_by_phase'):
        keys = sorted({(phase, name) for sample in samples
            for phase, entries in sample['instrumentation'][section].items() for name in entries})
        result[section] = {phase + '.' + name: distributions([
            sample['instrumentation'][section].get(phase, {}).get(name, 0) for sample in samples])
            for phase, name in keys}
    return result


def storage_details(samples):
    result = {}
    for phase in ('before', 'after'):
        for owner, field in (('ledger_sqlite', 'rows'), ('ledger_sqlite', 'encoded_cell_bytes'),
                             ('source_sqlite', 'rows'), ('source_sqlite', 'encoded_cell_bytes')):
            keys = sorted({name for sample in samples for name in sample['storage_' + phase][owner][field]})
            result[phase + '.' + owner + '.' + field] = {name: distributions([
                sample['storage_' + phase][owner][field].get(name, 0) for sample in samples]) for name in keys}
    proof_keys = sorted({name for sample in samples for name in sample['proof_sharing']})
    result['proof_sharing'] = {name: {metric: distributions([
        sample['proof_sharing'].get(name, {}).get(metric, 0) for sample in samples])
        for metric in ('logical_references', 'unique_objects', 'logical_reference_bytes', 'unique_object_bytes')}
        for name in proof_keys}
    result['journal_records'] = {key: distributions([sample['journal_records'][key] for sample in samples])
        for key in ('count', 'largest_bytes')}
    return result


def inherited_flags(decision_path, handoff_path):
    decision, artifact = document(decision_path)
    handoff, handoff_artifact = document(handoff_path)
    require(decision.get('schema') == 'stratbox.wave-iv-final-decision/1'
            and decision['cost_review']['status'] == 'open_release_owner_decision',
            'evidence.historical_decision', str(decision_path))
    flags = decision['cost_review']['open_flags']
    require(len(flags) == 5 and {(row['case'], row['metric']) for row in flags} == set(HISTORICAL_IDS),
            'evidence.inherited_flag_set', 'The five inherited Wave IV flags must remain exact.')
    original = {row['id']: row for row in handoff['cost_flags']}
    require(set(original) == set(HISTORICAL_IDS.values()), 'evidence.handoff_flag_set', str(handoff_path))
    result = []
    for flag in flags:
        identifier = HISTORICAL_IDS[(flag['case'], flag['metric'])]
        item = original[identifier]
        require(flag['status'] == 'open_release_owner_decision'
                and item['status'] == 'open' and item['decision'] is None,
                'evidence.inherited_decision_changed', identifier)
        for key, field in (('baseline', 'baseline_median'), ('target', 'target_median'),
                           ('increase_percent', 'increase_percent')):
            require(math.isclose(item[key], flag[field], rel_tol=1e-8, abs_tol=1e-3),
                    'evidence.inherited_metric_mismatch', identifier)
        result.append({**flag, 'id': 'inherited-wave-iv-' + identifier,
            'origin': 'Wave IV final paired capture', 'decision': None,
            'historical_build': {'implementation_identity': decision['build_identity'],
                'source_code_commit': decision['source_code_commit'], 'source_sha256': decision['source_sha256'],
                'executable_tree_sha256': decision['executable_tree_sha256']},
            'current_pair_can_close_this_flag': False,
            'continuity': 'Current Wave V versus pinned 0.32 measurements do not retroactively close the earlier Wave IV versus its predecessor cost decision.'})
    return result, {'decision': artifact, 'handoff': handoff_artifact,
        'native_historical_comparator': 'Full value identity differed in Assessment status/schema; the historical numerical-row/source-use scoped comparison remains historical.'}


def compare_captures(baseline, target):
    require(baseline['harness']['sha256'] == target['harness']['sha256'],
            'evidence.instrumentation_source_changed', 'Paired harness source differs.')
    for key in ('python', 'sqlite', 'platform'):
        require(baseline['invariant'][key] == target['invariant'][key], 'evidence.environment_changed', key)
    require(baseline['storage_configuration'] == target['storage_configuration'],
            'evidence.paired_storage_policy_changed', 'Actual SQLite durability, journal mode or page size differs.')
    configuration = settings_comparison(baseline['invariant']['configuration'], target['invariant']['configuration'])
    require(baseline['report']['measurement_notes'] == target['report']['measurement_notes'],
            'evidence.instrumentation_policy_changed', 'Matrix measurement notes differ.')
    builds = {label: capture['build'] for label, capture in (('baseline', baseline), ('target', target))}
    environment = {key: baseline['invariant'][key] for key in ('python', 'sqlite', 'platform')}
    rows, flags, observations = [], [], []
    for name in CASES:
        all_values = baseline['grouped'][name] + target['grouped'][name]
        require(len({canonical_digest(item['instrumentation']['notes']) for item in all_values}) == 1,
                'evidence.instrumentation_notes_changed', name)
        identity = {
            'full_value_identity_equal': len({item['value_identity'] for item in all_values}) == 1,
            'scientific_input_identity_equal': len({canonical_digest(item['scientific_input']) for item in all_values}) == 1,
            'source_use_sequence_identity_equal': len({item['source_use_sequence_identity'] for item in all_values}) == 1,
            'full_value_identities': {label: capture['grouped'][name][0]['value_identity']
                for label, capture in (('baseline', baseline), ('target', target))},
            'scientific_input': all_values[0]['scientific_input'],
            'source_use_sequence_identity': all_values[0]['source_use_sequence_identity'],
        }
        require(all(identity[key] for key in ('full_value_identity_equal', 'scientific_input_identity_equal',
                                              'source_use_sequence_identity_equal')),
                'evidence.paired_identity_mismatch', name + ':' + json.dumps(identity, sort_keys=True))
        measured = {label: [item for item in capture['grouped'][name] if item['sample_role'] == 'measured']
            for label, capture in (('baseline', baseline), ('target', target))}
        sample_metrics = {label: [metric_values(item) for item in items] for label, items in measured.items()}
        keys = list(sample_metrics['baseline'][0])
        require(all(set(item) == set(keys) for items in sample_metrics.values() for item in items),
                'evidence.metric_set_changed', name)
        metrics = {key: compare_numbers([item[key] for item in sample_metrics['baseline']],
                                       [item[key] for item in sample_metrics['target']]) for key in keys}
        for key, comparison in metrics.items():
            reasons = cost_reasons(key, comparison)
            boundary = canonical_boundary(key, comparison, measured)
            if boundary is not None:
                reasons.append('attributed_new_canonical_resource_population')
            observation_reasons = review_observations(key, comparison)
            if observation_reasons and not reasons:
                observations.append({'case': name, 'metric': key, **comparison,
                    'signals': observation_reasons, 'status': 'review_observation',
                    'requires_release_owner_decision': False,
                    'interpretation': 'The exact change remains visible; no acceptance, waiver or mandatory approval is inferred from this smaller or unattributed signal.'})
            if reasons:
                flags.append({'id': 'wave-v:' + name + ':' + key, 'case': name, 'metric': key,
                    'unit': 'ms' if key.endswith('_ms') else 'bytes', **comparison,
                    'review_triggers': reasons, 'status': 'open_release_owner_decision', 'decision': None,
                    'requires_release_owner_decision': True,
                    'observed_upper_range_envelope': {
                        'previous_observed_maximum': comparison['baseline']['range'][1],
                        'multiplier': 1 + REVIEW_PERCENT / 100,
                        'review_boundary': comparison['baseline']['range'][1] * (1 + REVIEW_PERCENT / 100),
                        'target_samples_above_envelope': [value for value in comparison['target']['samples']
                            if value > comparison['baseline']['range'][1] * (1 + REVIEW_PERCENT / 100)],
                        'statistical_limitation': 'This is an empirical envelope from five native measured samples, not a population outlier probability or confidence bound.'},
                    'builds': builds, 'environment': environment,
                    'configuration_sha256': configuration['configuration_sha256'], 'identity_scope': identity,
                    'measured_attribution': boundary or {'status': 'unknown',
                        'available_evidence': 'Per-phase wall times, function call counts/cumulative times and logical/physical storage tables are attached to this exact case.',
                        'limitation': 'Cumulative calls overlap; a correlation or a larger table is not an isolated causal measurement.'},
                    'proposed_mitigation': ('Profile the actual changed phases and storage writes, preserve scientific/evidence/resource obligations, and recapture the identical workload after any optimization. Absolute significance and any scoped acceptance require an explicit release-owner decision.'),
                    'reviewed_scope': 'Controlled local Linux unchanged one-shot retained workload; no managed publication/delivery or production SLA comparison.'})
        baseline_tables = set().union(*(set(sample['storage_' + phase]['ledger_sqlite']['rows'])
            for sample in measured['baseline'] for phase in ('before', 'after')))
        target_tables = set.intersection(*(set(sample['storage_' + phase]['ledger_sqlite']['rows'])
            for sample in measured['target'] for phase in ('before', 'after')))
        new_tables = sorted(target_tables - baseline_tables)
        floor = metrics['logical_ledger_pages_before_bytes']
        allocation_unit = baseline['storage_configuration']['ledger_sqlite']['page_size']
        if new_tables and floor['absolute_median_delta'] >= allocation_unit:
            flags.append({'id': 'wave-v:' + name + ':new-canonical-schema-floor', 'case': name,
                'metric': 'new_canonical_schema_floor_bytes', 'unit': 'bytes', **floor,
                'status': 'open_release_owner_decision', 'requires_release_owner_decision': True,
                'decision': None, 'review_triggers': ['observed_new_canonical_tables_with_additional_allocated_pages'],
                'new_tables': new_tables, 'native_sqlite_allocation_unit_bytes': allocation_unit,
                'builds': builds, 'environment': environment,
                'configuration_sha256': configuration['configuration_sha256'], 'identity_scope': identity,
                'measured_attribution': {'status': 'new_canonical_structures_and_storage_floor_observed',
                    'owner': 'canonical SQLite ledger',
                    'observation': 'These table names are absent from every baseline native database and present in every target native database; the target setup floor additionally allocates at least one complete native SQLite page.',
                    'limitation': 'The recorded delta is the whole ledger setup floor. Native reports do not isolate page allocation per table or attribute all incremental bytes to one table.'},
                'proposed_mitigation': 'Review the measured canonical schema floor and distinct structure obligations; preserve correctness while investigating avoidable initialization cost.',
                'reviewed_scope': 'A measured new canonical structure boundary, distinct from a small byte delta in an unchanged structure.'})
        rows.append({'case': name, 'fixture': expected_fixture(name), 'warmups_per_variant': 1,
            'measured_samples_per_variant': 5, 'identity_comparison': identity, 'metrics': metrics,
            'phase_and_call_distributions': {label: phase_and_counter_distributions(items) for label, items in measured.items()},
            'logical_and_physical_storage_detail': {label: storage_details(items) for label, items in measured.items()}})
    if configuration['target_only_defaults']:
        observations.append({'id': 'wave-v:additive-resource-controls', 'case': 'all_paired_one_shot_cases',
            'status': 'review_observation', 'requires_release_owner_decision': False,
            'target_only_defaults': configuration['target_only_defaults'],
            'builds': builds, 'environment': environment,
            'interpretation': 'Added declared controls are disclosed. Their presence alone is not a measured cost boundary; actual canonical populations and allocated schema pages are evaluated separately.'})
    return rows, flags, observations, {'settings': configuration, 'environment': environment,
        'actual_sqlite_configuration': baseline['storage_configuration'],
        'instrumentation': {'identical_harness_sha256': baseline['harness']['sha256'],
            'allocation_tracking': True, 'tracemalloc_frames': 1, 'notes_equal': True,
            'counter_values_are_measurements_not_an_identity_requirement': True},
        'native_full_value_comparator': True}


def build_report(args):
    work = Path(args.work).resolve()
    baseline_path = Path(args.baseline_report or work / 'baseline/comparable-costs.json')
    target_path = Path(args.target_report or work / 'verification/comparable-costs.json')
    decision_path = Path(args.historical_decision or work.parent.parent / 'release-0-32/wave-iv/final-decision.json')
    handoff_path = Path(args.handoff or work / 'baseline/cost-and-real-input-handoff.json')
    report = {'schema': 'stratbox.wave-v-paired-cost-comparison/1', 'status': 'running',
        'qualification_status': 'incomplete', 'created_at': datetime.now(timezone.utc).isoformat(),
        'analysis_script': {'path': str(Path(__file__).resolve()), 'sha256': digest(__file__)},
        'review_threshold_percent': REVIEW_PERCENT, 'release_owner_decisions': [],
        'required_flag_rules': [
            'Comparable median increase strictly above 15 percent.',
            'Observed target maximum strictly above 115 percent of the previous native maximum; five-sample statistical limits remain explicit.',
            'Positive-zero bytes tied to a new native canonical record/object population, or new canonical tables accompanied by at least one additional observed SQLite allocation page.',
            'All five inherited Wave IV flags remain open independently of the current pair.',
        ],
        'measurement_issues': [], 'rows': [], 'flags': [], 'review_observations': [], 'inherited_wave_iv_flags': [],
        'interpretation': 'status describes measurement validity only. qualification_status remains incomplete while any cost decision or measurement issue is open.',
        'limitations': [
            'This compares the current target to the pinned 0.32 baseline, not to the pre-Wave-IV implementation. Five earlier flags are preserved separately.',
            'A 15 percent increase is a review threshold, not an automatic waiver or a production latency/capacity SLA.',
            'Every numeric delta and range remains visible. Smaller storage/range signals are review observations, not required approvals or waivers; a zero baseline has no finite relative ratio.',
            'A positive-zero byte cost becomes a required boundary flag only with a newly populated native canonical record/object owner. A new canonical table boundary additionally requires at least one whole observed SQLite page of setup-floor growth.',
            'Upper-range signals describe these five observed samples, not a population outlier probability or a p99 guarantee.',
            'RSS is the native process high-water mark; tracemalloc measures Python allocations. Neither is silently substituted for the other.',
            'Physical file bytes/WAL are separate from logical rows, encoded cell bytes, object bytes and SQLite page allocation. End-state bytes are not peak disk usage.',
            'Only native captured environment fields are compared; no CPU-governor, hidden concurrency or hardware-equivalence measurement is invented.',
            'No independent per-process PID is captured; the exact unchanged subprocess harness plus distinct native store identities establish the fresh-process protocol.',
            'New managed product/publication/delivery obligations require their separate native cost matrix and are not compared as equivalent one-shot work.',
        ]}
    captures = {}
    try:
        report['inherited_wave_iv_flags'], report['historical_evidence'] = inherited_flags(decision_path, handoff_path)
    except (EvidenceError, KeyError, ValueError, OSError) as error:
        report['measurement_issues'].append({'scope': 'inherited_flags', 'code': getattr(error, 'code', type(error).__name__), 'detail': str(error)})
    for variant, path, override in (('baseline', baseline_path, args.baseline_repository), ('target', target_path, args.target_repository)):
        try:
            captures[variant] = validate_capture(path, variant, override)
        except (EvidenceError, KeyError, ValueError, OSError, subprocess.SubprocessError) as error:
            report['measurement_issues'].append({'scope': variant, 'path': str(path),
                'code': getattr(error, 'code', type(error).__name__), 'detail': str(error)})
    report['captures'] = {label: {key: capture[key] for key in ('artifact', 'manifest_artifact', 'repository',
        'build', 'harness', 'storage_configuration', 'native_artifacts', 'fresh_process_evidence')} for label, capture in captures.items()}
    if set(captures) == {'baseline', 'target'}:
        try:
            report['rows'], report['flags'], report['review_observations'], report['comparability'] = compare_captures(captures['baseline'], captures['target'])
        except (EvidenceError, KeyError, ValueError) as error:
            report['measurement_issues'].append({'scope': 'paired', 'code': getattr(error, 'code', type(error).__name__), 'detail': str(error)})
    for label, capture in captures.items():
        try:
            require(executable_tree(Path(capture['repository'])) == capture['build']['executable_tree_sha256'],
                    'evidence.source_changed_during_analysis', label)
            artifacts = [capture['artifact'], capture['manifest_artifact'], capture['harness'],
                *capture['native_artifacts'], *[item['log'] for item in capture['native_artifacts']]]
            for artifact in artifacts:
                require(digest(artifact['path']) == artifact['sha256'],
                        'evidence.input_changed_during_analysis', artifact['path'])
        except (EvidenceError, OSError, subprocess.SubprocessError) as error:
            report['measurement_issues'].append({'scope': label,
                'code': getattr(error, 'code', type(error).__name__), 'detail': str(error)})
    report['status'] = 'failed' if report['measurement_issues'] else 'passed'
    report['open_cost_decision_count'] = len(report['flags']) + len(report['inherited_wave_iv_flags'])
    report['qualification_status'] = ('incomplete' if report['measurement_issues'] or report['open_cost_decision_count'] else 'passed')
    report['completed_at'] = datetime.now(timezone.utc).isoformat()
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--work', type=Path, default=Path(__file__).resolve().parent)
    parser.add_argument('--baseline-report', type=Path)
    parser.add_argument('--target-report', type=Path)
    parser.add_argument('--baseline-repository', type=Path)
    parser.add_argument('--target-repository', type=Path)
    parser.add_argument('--historical-decision', type=Path)
    parser.add_argument('--handoff', type=Path)
    parser.add_argument('--output', type=Path)
    args = parser.parse_args()
    output = Path(args.output or args.work / 'verification/cost-comparison.json').resolve()
    require(not output.exists(), 'evidence.output_exists', str(output))
    report = build_report(args)
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open('x', encoding='utf-8') as stream:
        json.dump(report, stream, indent=2, sort_keys=True, allow_nan=False)
        stream.write('\n')
    print(json.dumps({'status': report['status'], 'qualification_status': report['qualification_status'],
        'paired_cases': len(report['rows']), 'new_flags': len(report['flags']),
        'inherited_flags': len(report['inherited_wave_iv_flags']), 'review_observations': len(report['review_observations']),
        'measurement_issues': report['measurement_issues'],
        'output': str(output)}))
    return 0 if report['status'] == 'passed' else 1


if __name__ == '__main__':
    raise SystemExit(main())
