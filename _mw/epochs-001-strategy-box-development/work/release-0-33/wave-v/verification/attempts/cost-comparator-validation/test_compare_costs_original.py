"""Qualification helper tests; these do not execute or invent benchmark samples."""
from copy import deepcopy
import importlib.util
import json
from pathlib import Path
import shutil
from types import SimpleNamespace

import pytest

spec = importlib.util.spec_from_file_location('wave_v_compare_costs', '/tmp/wave-v-compare-costs.py')
comparison = importlib.util.module_from_spec(spec)
spec.loader.exec_module(comparison)
WORK = Path('/workspace/scratch/b8e898e3e59c/stratbox/_mw/epochs-001-strategy-box-development/work/release-0-33/wave-v')
HISTORICAL = WORK.parent.parent/'release-0-32/wave-iv/final-decision.json'


@pytest.fixture(scope='module')
def actual_baseline():
    return comparison.validate_capture(WORK/'baseline/comparable-costs.json', 'baseline')


def test_actual_baseline_native_samples_match_raw_hashes_and_declared_policy(actual_baseline):
    assert len(actual_baseline['native_artifacts']) == 18
    assert actual_baseline['fresh_process_evidence']['distinct_store_streams'] == 18
    assert set(actual_baseline['grouped']) == set(comparison.CASES)
    assert actual_baseline['build']['current_tree_verified']


def test_five_inherited_flags_preserve_exact_historical_ranges_and_remain_open():
    flags, _ = comparison.inherited_flags(HISTORICAL, WORK/'baseline/cost-and-real-input-handoff.json')
    assert len(flags) == 5
    assert all(flag['status'] == 'open_release_owner_decision' and flag['decision'] is None for flag in flags)
    assert all(len(flag['baseline_range']) == len(flag['target_range']) == 2 for flag in flags)
    assert all(flag['current_pair_can_close_this_flag'] is False for flag in flags)


def test_numeric_review_keeps_absolute_and_relative_costs_distinct():
    steady = comparison.compare_numbers([100]*5, [110]*5)
    assert not comparison.cost_reasons('elapsed_wall_ms', steady)
    assert not comparison.cost_reasons('physical_total_after_bytes', steady)
    assert 'positive_storage_delta_visible_for_review' in comparison.review_observations(
        'physical_total_after_bytes', steady)
    increase = comparison.compare_numbers([100]*5, [116]*5)
    assert 'comparable_median_increase_over_15_percent' in comparison.cost_reasons('elapsed_wall_ms', increase)
    zero = comparison.compare_numbers([0]*5, [1]*5)
    assert zero['target_to_baseline_median_ratio'] is None
    assert not comparison.cost_reasons('physical_wal_growth_bytes', zero)
    assert 'positive_zero_cost_requires_attribution_before_boundary_classification' in comparison.review_observations(
        'physical_wal_growth_bytes', zero)
    outlier = comparison.compare_numbers([100]*5, [100, 100, 100, 100, 130])
    assert comparison.cost_reasons('elapsed_wall_ms', outlier) == ['observed_upper_range_increase_over_15_percent']


def test_additive_managed_controls_are_disclosed_but_cannot_change_existing_limits(actual_baseline):
    original = actual_baseline['invariant']['configuration']
    target = deepcopy(original)
    target['original_journal_defaults'].update(comparison.ADDITIVE_DEFAULTS)
    checked = comparison.settings_comparison(original, target)
    assert checked['explicit_settings_equal'] and checked['pre_existing_defaults_equal']
    assert checked['full_configuration_equal'] is False
    assert checked['target_only_defaults'] == comparison.ADDITIVE_DEFAULTS
    target['execution']['max_plan_bytes'] *= 2
    with pytest.raises(comparison.EvidenceError, match='execution'):
        comparison.settings_comparison(original, target)
    target = deepcopy(original)
    target['original_journal_defaults']['max_payload_validation_bytes'] *= 2
    with pytest.raises(comparison.EvidenceError, match='pre-existing'):
        comparison.settings_comparison(original, target)
    target = deepcopy(original)
    target['original_journal_defaults']['unreviewed_capacity'] = 1
    with pytest.raises(comparison.EvidenceError, match='unreviewed_capacity'):
        comparison.settings_comparison(original, target)


def test_metric_accounting_keeps_logical_pages_physical_databases_and_wal_distinct(actual_baseline):
    sample = actual_baseline['grouped']['W01-small'][1]
    values = comparison.metric_values(sample)
    state = sample['storage_after']
    assert values['logical_ledger_pages_after_bytes'] == state['ledger_sqlite']['pages']*state['ledger_sqlite']['page_size']
    assert values['physical_wal_after_bytes'] == state['physical_bytes']['wal']
    assert values['physical_ledger_wal_after_bytes'] + values['physical_source_wal_after_bytes'] == state['physical_bytes']['wal']
    assert values['physical_total_growth_bytes'] == state['total_physical_bytes']-sample['storage_before']['total_physical_bytes']


def test_full_value_or_source_identity_mismatch_never_becomes_a_speed_comparison(actual_baseline):
    target = deepcopy(actual_baseline)
    target['grouped']['W01-small'][0]['value_identity'] = '0'*64
    with pytest.raises(comparison.EvidenceError, match='full_value_identity_equal'):
        comparison.compare_captures(actual_baseline, target)
    target = deepcopy(actual_baseline)
    target['grouped']['W01-small'][0]['source_use_sequence_identity'] = '0'*64
    with pytest.raises(comparison.EvidenceError, match='source_use_sequence_identity_equal'):
        comparison.compare_captures(actual_baseline, target)


def test_measurement_validity_cannot_silently_close_old_costs(monkeypatch, actual_baseline):
    # Deliberately controlled in-memory inputs test report semantics only.
    # They are not written as native measurements or paired-cost artifacts.
    target = deepcopy(actual_baseline)
    for items in target['grouped'].values():
        for item in items:
            item['core_pipeline_wall_ms'] *= .8
            item['elapsed_wall_ms'] *= .8
    monkeypatch.setattr(comparison, 'validate_capture', lambda path, variant, override:
        actual_baseline if variant == 'baseline' else target)
    args = SimpleNamespace(work=WORK, baseline_report=None, target_report=None,
        historical_decision=None, handoff=None, baseline_repository=None, target_repository=None)
    report = comparison.build_report(args)
    assert report['status'] == 'passed' and report['qualification_status'] == 'incomplete'
    assert len(report['inherited_wave_iv_flags']) == report['open_cost_decision_count'] == 5
    assert report['release_owner_decisions'] == []


def copied_capture(tmp_path):
    original = WORK/'baseline/comparable-costs.json'
    report = json.loads(original.read_text())
    raw = tmp_path/'native'
    shutil.copytree(Path(report['raw_directory']), raw)
    report['raw_directory'] = str(raw)
    path = tmp_path/'capture.json'
    path.write_text(json.dumps(report))
    return path, report, raw


@pytest.mark.parametrize('defect,code', (
    ('native-body', 'evidence.native_body_mismatch'),
    ('duplicate-stream', 'evidence.store_reuse'),
    ('changed-build', 'evidence.sample_build_mismatch'),
    ('missing-warmup', 'evidence.sample_count'),
    ('changed-durability', 'evidence.storage_policy_changed_within_capture'),
))
def test_actual_native_validation_refuses_corruption_without_rewriting_originals(tmp_path, defect, code):
    path, report, raw = copied_capture(tmp_path)
    sample = report['samples'][1]
    native_path = raw/Path(sample['raw_path']).name
    native = json.loads(native_path.read_text())
    if defect == 'native-body':
        native['elapsed_wall_ms'] += 1
    elif defect == 'duplicate-stream':
        native['journal_checkpoint']['stream_id'] = report['samples'][0]['journal_checkpoint']['stream_id']
        sample['journal_checkpoint']['stream_id'] = native['journal_checkpoint']['stream_id']
    elif defect == 'changed-build':
        native['executable_tree_sha256'] = '0'*64
        sample['executable_tree_sha256'] = '0'*64
    elif defect == 'missing-warmup':
        report['samples'] = report['samples'][1:]
    elif defect == 'changed-durability':
        native['storage_after']['ledger_sqlite']['synchronous'] = 1
        sample['storage_after']['ledger_sqlite']['synchronous'] = 1
    native_path.write_text(json.dumps(native))
    path.write_text(json.dumps(report))
    with pytest.raises(comparison.EvidenceError) as error:
        comparison.validate_capture(path, 'baseline')
    assert error.value.code == code


def test_paired_costs_reject_changed_actual_sqlite_durability(actual_baseline):
    target = deepcopy(actual_baseline)
    target['storage_configuration']['ledger_sqlite']['synchronous'] = 1
    with pytest.raises(comparison.EvidenceError) as error:
        comparison.compare_captures(actual_baseline, target)
    assert error.value.code == 'evidence.paired_storage_policy_changed'


def test_one_byte_storage_change_is_an_observation_without_required_approval(actual_baseline):
    target = deepcopy(actual_baseline)
    for items in target['grouped'].values():
        for item in items:
            item['storage_after']['physical_bytes']['other'] += 1
            item['storage_after']['total_physical_bytes'] += 1
    rows, flags, observations, _ = comparison.compare_captures(actual_baseline, target)
    assert len(rows) == 3 and not flags
    assert observations and all(not item['requires_release_owner_decision'] for item in observations)
    assert any(item.get('metric') == 'physical_total_after_bytes' for item in observations)


def test_positive_zero_bytes_need_an_actual_new_canonical_population(actual_baseline):
    sample = actual_baseline['grouped']['W01-small'][1]
    target = deepcopy(sample)
    measured = {'baseline': [sample]*5, 'target': [target]*5}
    costs = comparison.compare_numbers([0]*5, [128]*5)
    assert comparison.canonical_boundary('physical_wal_growth_bytes', costs, measured) is None
    assert comparison.canonical_boundary('logical_proof_objects_before_bytes', costs, measured) is None
    target['storage_before']['canonical']['objects'] = 1
    boundary = comparison.canonical_boundary('logical_proof_objects_before_bytes', costs, measured)
    assert boundary['status'] == 'attributed_new_canonical_population'
    assert boundary['counter'] == 'objects'
    assert boundary['observed_counts']['baseline']['median'] == 0
    assert boundary['observed_counts']['target']['median'] == 1


def test_new_table_without_allocated_cost_is_not_a_required_boundary_flag(actual_baseline):
    target = deepcopy(actual_baseline)
    for items in target['grouped'].values():
        for item in items:
            for phase in ('before', 'after'):
                item['storage_' + phase]['ledger_sqlite']['rows']['new_canonical_owner'] = 0
    _, flags, _, _ = comparison.compare_captures(actual_baseline, target)
    assert not flags
    for items in target['grouped'].values():
        for item in items:
            for phase in ('before', 'after'):
                item['storage_' + phase]['ledger_sqlite']['pages'] += 1
    _, flags, _, _ = comparison.compare_captures(actual_baseline, target)
    boundaries = [flag for flag in flags if flag['metric'] == 'new_canonical_schema_floor_bytes']
    assert len(boundaries) == 3
    assert all(flag['new_tables'] == ['new_canonical_owner'] for flag in boundaries)
    assert all(flag['absolute_median_delta'] == flag['native_sqlite_allocation_unit_bytes'] for flag in boundaries)
    assert all(flag['measured_attribution']['status'] == 'new_canonical_structures_and_storage_floor_observed'
               for flag in boundaries)
