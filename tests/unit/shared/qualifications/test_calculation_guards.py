"""Executable arithmetic preserves exact values and conservative qualification."""
from datetime import date
from decimal import Decimal
from dataclasses import replace

import pytest

from stratbox.shared.data.assessment import Assessment
from stratbox.shared.data.datasets.calculations import calculate_change, calculate_ratio
from stratbox.shared.data.datasets.models import SourceDataset
from stratbox.shared.errors.failures import ExecutionFailure


def row(value, *, period='2026-01-01', **extra):
    return {'metric': 'balance', 'quantity_kind': 'stock', 'measure_kind': 'stock', 'unit': 'RUB',
        'scale': Decimal(1), 'period': period, 'period_kind': 'as_of', 'frequency': 'monthly',
        'subject_namespace': 'bank', 'subject': '100', 'dimensions': {}, 'perimeter': 'individual',
        'definition_identity': 'definition:1', 'methodology_identity': 'method:1',
        'reference_identity': 'banks:2026', 'value_status': 'reported', 'value': Decimal(value), **extra}


def test_scientific_change_checks_operands_and_preserves_exact_decimal():
    source = SourceDataset('fixture', (row('100.0001'), row('100.0003', period='2026-02-01')), assessment=Assessment('complete'))
    result = calculate_change({'observations': source}, {'semantic_profile': 'scientific'}, {})['dataset']
    assert result.rows[0]['value'] == Decimal('.0002')
    assert result.semantics['applicability_outcome'] == 'pass'
    assert result.assessment.complete


def test_coarse_join_cannot_hide_semantic_break():
    source = SourceDataset('fixture', (row(100), row(110, period='2026-02-01', perimeter='consolidated')))
    with pytest.raises(ExecutionFailure, match='semantic_mismatch'):
        calculate_change({'observations': source}, {'group_by': ('metric',)}, {})


def test_missing_science_remains_inspectable_numeric_result_without_qualification():
    source = SourceDataset('fixture', (row(100), row(110, period='2026-02-01', reference_identity=None)))
    result = calculate_change({'observations': source}, {}, {})['dataset']
    assert result.rows[0]['value'] == 10
    assert result.semantics['applicability_outcome'] == 'unknown'
    assert not result.assessment.complete
    with pytest.raises(ExecutionFailure, match='applicability_unproven'):
        calculate_change({'observations': source}, {'semantic_profile': 'scientific'}, {})


def test_conditional_assumptions_propagate_to_following_calculation():
    source = SourceDataset('fixture', (row(100), row(110, period='2026-02-01', assumptions=('tolerance:1',))), assessment=Assessment('complete'))
    with pytest.raises(ExecutionFailure, match='semantic_mismatch'):
        calculate_change({'observations': source}, {}, {})
    result = calculate_change({'observations': source}, {'semantic_profile': 'scientific', 'permitted_assumptions': ('tolerance:1',)}, {})['dataset']
    assert result.semantics['applicability_outcome'] == 'conditional'
    assert result.semantics['assumptions'] == ('tolerance:1',)
    assert not result.assessment.complete
    # A new consumer needs the same explicit permission even though the
    # preceding arithmetic has already produced a finite exact value.
    denominator = replace(result, rows=tuple({**item, 'metric': 'total'} for item in result.rows))
    with pytest.raises(ExecutionFailure, match='semantic_mismatch'):
        calculate_ratio({'numerator': result, 'denominator': denominator}, {}, {})


def test_diagnostic_comparison_marks_unqualified_delta_and_detects_method_break():
    from stratbox.shared.data.datasets.calculations import observations_compare
    before = SourceDataset('fixture', (row(100),), assessment=Assessment('complete'))
    after = replace(before, rows=(row(110, reference_identity=None),))
    result = observations_compare({'before': before, 'after': after}, {}, {})
    assert result['changes'][0]['delta'] == 10
    assert result['changes'][0]['delta_qualification'] == 'unqualified'
    assert not result['assessment'].complete
    changed_definition = replace(before, rows=(row(100, methodology_identity='different'),))
    result = observations_compare({'before': before, 'after': changed_definition}, {}, {})
    assert result['changes'][0]['comparability'].outcome == 'fail'
    assert result['changes'][0]['delta'] is None


def test_applicability_budget_refuses_before_emitting_unbounded_proof():
    source = SourceDataset('fixture', (row(100), row(110, period='2026-02-01'), row(120, period='2026-03-01')))
    with pytest.raises(ExecutionFailure, match='applicability_limit'):
        calculate_change({'observations': source}, {'max_applicability_assessments': 1}, {})
