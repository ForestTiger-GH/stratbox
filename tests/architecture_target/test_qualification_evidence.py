"""Readable qualification summaries retain verifiable complete evidence."""
from copy import deepcopy
import gzip
from hashlib import sha256
import json
from pathlib import Path

from scripts.qualification_evidence import (
    INVENTORY_OMISSIONS, PLAN_OMISSIONS, canonical_json,
    inventory_summary, plan_summary, write_evidence,
)


def _restored(output, summary):
    reference = summary['full_evidence']
    assert Path(reference['path']).name == reference['path']
    assert reference['path'] == output.stem + '.full.json.gz'
    compressed = (output.parent / reference['path']).read_bytes()
    payload = gzip.decompress(compressed)
    assert compressed[4:8] == b'\0\0\0\0'
    assert reference['sha256'] == sha256(compressed).hexdigest()
    assert reference['uncompressed_sha256'] == sha256(payload).hexdigest()
    assert reference['compressed_size'] == len(compressed)
    assert reference['uncompressed_size'] == len(payload)
    assert json.loads(output.read_text()) == summary
    return json.loads(payload), compressed


def test_inventory_summary_roundtrips_all_sections_and_has_deterministic_hashes(tmp_path):
    report = {
        'schema': 'stratbox.qualification-inventory/1',
        'source': {'commit': 'fixture-commit', 'unchanged': True},
        'counts': {'actions': 1, 'error_sites': 2, 'violations': 1},
        'files_scanned': 7,
        'violations': {'unknown_error_refs': ['fixture.unknown']},
        'limits': ['Static classification cannot prove arbitrary control flow.'],
        'actions': [{'id': 'command.fixture', 'kind': 'command', 'contract': {'fields': ['a', 'b']}}],
        'domains': {'fixture': {'metadata': {'label': 'Reference \u2116 1'}}},
        'portable_types': [{'type_id': 'fixture.value', 'fields': {'number': 'int'}}],
        'locator_qualification': [{'locator': 'operator:neg', 'status': 'resolved', 'signature': '(a, /)'}],
        'error_sites': [
            {'site_kind': 'raise', 'classification': 'builtin_or_external',
             'path': 'fixture.py', 'line': 10, 'scope': 'construct', 'factory': 'ValueError',
             'disposition': {'kind': 'constructor_guard', 'status': 'native_constructor_validation'},
             'conditions': [{'expression': 'value < 0', 'branch': 'true'}]},
            {'site_kind': 'factory', 'classification': 'dynamic_adapter',
             'path': 'fixture.py', 'line': 20, 'scope': 'establish', 'factory': 'diagnostic_for',
             'code_expression': 'selected.code',
             'disposition': {'kind': 'catalog_occurrence_factory', 'status': 'runtime_checked_reference'}},
        ],
        'error_definitions': [{'code': 'fixture.failure', 'context_schema': {'count': {'minimum': 0}}}],
        'domain_bindings': [{'path': 'fixture.commands.decode', 'direct_errors': ['fixture.failure']}],
        'non_error_findings': [{'role': 'assessment', 'text': 'Source \u00e9vidence'}],
        'imports': [{'module': 'operator', 'retired': False}],
    }
    original = deepcopy(report)
    output = tmp_path / 'inventory.json'
    summary = write_evidence(output, report, inventory_summary(report), omissions=INVENTORY_OMISSIONS)
    restored, compressed = _restored(output, summary)
    assert restored == original == report
    for field in ('counts', 'source', 'violations', 'limits', 'locator_qualification'):
        assert summary[field] == report[field]
    assert summary['actions'] == [{'id': 'command.fixture', 'kind': 'command'}]
    assert summary['portable_type_ids'] == ['fixture.value']
    assert summary['native_boundaries'][0]['sites'][0]['line'] == 10
    assert summary['dynamic_adapters'][0]['code_expression'] == 'selected.code'
    assert summary['omissions'] == list(INVENTORY_OMISSIONS)
    assert 'error_definitions' not in summary and 'domain_bindings' not in summary
    reversed_report = dict(reversed(list(report.items())))
    other = tmp_path / 'second' / 'inventory.json'
    second = write_evidence(other, reversed_report, inventory_summary(reversed_report), omissions=INVENTORY_OMISSIONS)
    assert _restored(other, second)[1] == compressed


def test_plan_summary_retains_all_53_comparisons_and_resolves_every_collapsed_value(tmp_path):
    large_before = {'steps': [{'id': 'step', 'value': 'before-' + 'x' * 5000}]}
    large_after = {'steps': [{'id': 'step', 'value': 'after-' + 'y' * 5000}]}
    comparisons = []
    fixtures = []
    for index in range(53):
        identity = f'fixture-{index:02d}'
        fixtures.append({'fixture': identity, 'action': 'operation.fixture', 'status': 'prepared',
            'binding_qualification': {'status': 'admitted', 'target': identity},
            'plan': {'nodes': [{'id': identity, 'contract': {'effects': ['write']}}]},
            'comparable_plan': {'nodes': [{'id': identity, 'required_effects': ['save']}]}})
        comparisons.append({'fixture': identity, 'before_status': 'prepared', 'after_status': 'prepared',
            'equivalent_execution_structure': index != 17,
            'unexplained_differences': 0,
            'differences': ([{'path': '/nodes', 'before': large_before, 'after': large_after,
                'disposition': 'Reviewed contract enrichment'},
                {'path': '/guard', 'before': False, 'after': True,
                 'disposition': 'Reviewed acceptance requirement'}] if index == 17 else [])})
    capture = {'model': 'actions', 'package_version': '0.29.0',
        'source_before_sha256': 'f' * 64, 'source_after_sha256': 'f' * 64,
        'normalization': {'identity_fields': ['fingerprint']}, 'fixtures': fixtures}
    report = {'schema': 'stratbox.prepared-plan-comparison/1',
        'baseline': {'repository': '/fixture/baseline', **deepcopy(capture)},
        'current': {'repository': '/fixture/current', **deepcopy(capture)},
        'baseline_ref_verification': {'matched': True, 'commit': 'qualified-baseline'},
        'source_unchanged': True, 'counts': {'fixtures': 53, 'unexplained_differences': 0},
        'composite_coverage': {'baseline': [{'action_id': 'operation.fixture', 'status': 'prepared'}],
                               'current': [{'action_id': 'operation.fixture', 'status': 'prepared'}]},
        'limits': ['Plan comparison does not establish execution equality.'], 'comparison': comparisons}
    original = deepcopy(report)
    output = tmp_path / 'prepared-plans.json'
    summary = write_evidence(output, report, plan_summary(report), omissions=PLAN_OMISSIONS)
    restored, _ = _restored(output, summary)
    assert restored == original == report
    assert len(summary['comparison']) == 53
    assert [item['fixture'] for item in summary['comparison']] == [item['fixture'] for item in comparisons]
    for field in ('counts', 'limits', 'baseline_ref_verification', 'composite_coverage', 'source_unchanged'):
        assert summary[field] == report[field]
    for side in ('baseline', 'current'):
        assert len(summary[side]['fixtures']) == 53
        assert summary[side]['source_before_sha256'] == report[side]['source_before_sha256']
        assert summary[side]['normalization'] == report[side]['normalization']
        for observed, original_fixture in zip(summary[side]['fixtures'], report[side]['fixtures'], strict=True):
            assert observed == {key: value for key, value in original_fixture.items() if key not in {'plan', 'comparable_plan'}}
    for observed, original_comparison in zip(summary['comparison'], comparisons, strict=True):
        assert {k: v for k, v in observed.items() if k != 'differences'} == {k: v for k, v in original_comparison.items() if k != 'differences'}
        assert len(observed['differences']) == len(original_comparison['differences'])
        for difference in observed['differences']:
            for side in ('before', 'after'):
                reference = difference[side]
                if not isinstance(reference, dict) or 'full_evidence_pointer' not in reference:
                    continue
                value = restored
                for part in reference['full_evidence_pointer'].strip('/').split('/'):
                    value = value[int(part)] if isinstance(value, list) else value[part]
                payload = canonical_json(value)
                assert reference['sha256'] == sha256(payload).hexdigest()
                assert reference['uncompressed_size'] == len(payload)
    assert summary['comparison'][17]['differences'][1] == comparisons[17]['differences'][1]
    assert summary['omissions'] == list(PLAN_OMISSIONS)
