"""Parent-observed process exits qualify native benchmark JSON without rewriting it."""
from dataclasses import asdict
import importlib.util
import json
from pathlib import Path
import sys
from types import SimpleNamespace

import pytest


@pytest.fixture
def matrix(tmp_path, monkeypatch):
    script = Path(__file__).resolve().parents[2] / 'scripts' / 'benchmark_state_evidence.py'
    spec = importlib.util.spec_from_file_location('fixture_parent_exit_matrix', script)
    module = importlib.util.module_from_spec(spec)
    monkeypatch.setitem(sys.modules, spec.name, module)
    spec.loader.exec_module(module)
    case = module.Case('fixture-process-exit', 'fixture', 1, 1, repetitions=1, warmups=0)
    monkeypatch.setattr(module, 'cases', lambda quick=False: (case,))
    monkeypatch.setattr(module, '_revision', lambda repository: 'frozen-revision')
    monkeypatch.setattr(module, '_tree_identity', lambda repository: 'frozen-tree')

    def run(exit_codes, *, baseline_outcome='passed'):
        raw_bytes = {}
        outcomes = {'target': 'passed', 'baseline': baseline_outcome}

        def child(command, **options):
            variant = command[command.index('--variant') + 1]
            output = Path(command[command.index('--output') + 1])
            native = {'schema': 'stratbox.state-evidence-sample/1',
                'fixture': asdict(case), 'variant': variant, 'outcome': outcomes[variant],
                'process_returncode': 0, 'elapsed_wall_ms': 10., 'core_pipeline_wall_ms': 8.,
                'peak_rss_bytes': 1024, 'phase_ms': {'fixture': 1.},
                'value_identity': 'same-exact-scientific-fixture',
                'executable_tree_sha256': 'frozen-tree',
                'error': {'message': 'native diagnostic remains exact'}}
            body = (json.dumps(native, sort_keys=True) + '\n').encode()
            output.write_bytes(body)
            raw_bytes[output] = body
            return SimpleNamespace(returncode=exit_codes[variant])

        monkeypatch.setattr(module.subprocess, 'run', child)
        output = tmp_path / 'matrix.json'
        args = SimpleNamespace(baseline=tmp_path / 'baseline' if 'baseline' in exit_codes else None,
            variants=None, quick=False, case=None, output=output, no_allocations=True)
        code = module.orchestrate(args)
        report = json.loads(output.read_text())
        for path, body in raw_bytes.items():
            assert path.read_bytes() == body
        return code, report, raw_bytes

    return run


@pytest.mark.parametrize('actual_exit', (2, 127, -9))
def test_native_pass_cannot_hide_a_nonzero_parent_observed_target_exit(matrix, actual_exit):
    code, report, raw = matrix({'target': actual_exit})
    assert code == 1 and report['status'] == 'failed'
    assert report['source_trees_unchanged'] is True
    sample, = report['samples']
    assert sample['outcome'] == 'passed'
    assert sample['error'] == {'message': 'native diagnostic remains exact'}
    assert sample['process_returncode'] == actual_exit
    assert json.loads(next(iter(raw.values())))['process_returncode'] == 0


def test_zero_exit_with_native_pass_remains_admitted(matrix):
    code, report, _ = matrix({'target': 0})
    assert code == 0 and report['status'] == 'passed'
    sample, = report['samples']
    assert sample['outcome'] == 'passed' and sample['process_returncode'] == 0


@pytest.mark.parametrize('target_exit,baseline_exit', ((3, 0), (0, 4), (3, 4)))
def test_timing_comparison_requires_zero_exits_for_both_compared_processes(
        matrix, target_exit, baseline_exit):
    code, report, _ = matrix({'target': target_exit, 'baseline': baseline_exit})
    assert code == 1 and report['status'] == 'failed'
    assert {sample['variant']: sample['process_returncode'] for sample in report['samples']} == {
        'target': target_exit, 'baseline': baseline_exit}
    comparison, = report['comparisons']
    assert comparison['scientific_fixture_identity_equal'] is True
    assert comparison['same_successful_outcome'] is False
    assert comparison['relative_timing_comparable'] is False
    assert 'target_to_baseline_median_wall_ratio' not in comparison
    assert 'target_to_baseline_median_core_pipeline_ratio' not in comparison


def test_successful_pair_with_zero_exits_retains_exact_timing_comparison(matrix):
    code, report, _ = matrix({'target': 0, 'baseline': 0})
    assert code == 0 and report['status'] == 'passed'
    comparison, = report['comparisons']
    assert comparison['same_successful_outcome'] is True
    assert comparison['relative_timing_comparable'] is True
    assert comparison['target_to_baseline_median_wall_ratio'] == 1.
    assert comparison['target_to_baseline_median_core_pipeline_ratio'] == 1.


@pytest.mark.parametrize('baseline_exit', (0, 4))
def test_baseline_refusal_is_admitted_only_after_a_zero_process_exit(matrix, baseline_exit):
    code, report, _ = matrix({'target': 0, 'baseline': baseline_exit}, baseline_outcome='refused')
    assert code == int(baseline_exit != 0)
    assert report['status'] == ('passed' if baseline_exit == 0 else 'failed')
    comparison, = report['comparisons']
    assert comparison['relative_timing_comparable'] is False
    assert next(sample for sample in report['samples'] if sample['variant'] == 'baseline')['outcome'] == 'refused'
