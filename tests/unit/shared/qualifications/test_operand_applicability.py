"""Method qualification uses actual economic operands and preserves unknowns."""
from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from stratbox.shared.data.codecs.canonical import canonical_tree
from stratbox.shared.data.codecs.portable import restore_tree
from stratbox.shared.data.observations import PeriodRef
from stratbox.shared.data.qualifications import OperandSemantics, assess_applicability, assess_comparability, operand_semantics


def operand(**kwargs):
    return OperandSemantics(**{
        'metric': 'balance', 'quantity_kind': 'stock', 'unit': 'RUB', 'scale': Decimal(1),
        'period': PeriodRef('as_of', as_of=date(2026, 1, 1)), 'frequency': 'monthly',
        'subject_namespace': 'bank', 'subject': '100', 'dimensions': {'currency': 'RUB'},
        'perimeter': 'individual', 'definition_identity': 'definition:1',
        'methodology_identity': 'method:1', 'reference_identity': 'banks:2026',
        'value_status': 'reported', 'coverage_status': 'complete', **kwargs})


def pair():
    first = operand()
    return first, replace(first, period=PeriodRef('as_of', as_of=date(2026, 2, 1)))


def test_known_change_is_applicable_and_serializable():
    decision = assess_applicability('change', pair())
    assert decision.applicable
    assert restore_tree(canonical_tree(decision)) == decision


@pytest.mark.parametrize('name,value', [
    ('quantity_kind', 'flow'), ('unit', 'USD'), ('scale', Decimal(1000)),
    ('subject_namespace', 'group'), ('subject', '101'), ('perimeter', 'consolidated'),
    ('definition_identity', 'different-definition'), ('methodology_identity', 'method:2'),
    ('reference_identity', 'banks:2025'), ('dimensions', {'currency': 'USD'}),
    ('value_status', 'withheld'),
])
def test_contradictory_operand_facts_refuse_economic_comparison(name, value):
    first, last = pair()
    result = assess_applicability('change', (first, replace(last, **{name: value})))
    assert result.outcome == 'fail'
    assert result.findings


@pytest.mark.parametrize('name', ['quantity_kind', 'unit', 'scale', 'subject_namespace', 'subject',
    'perimeter', 'definition_identity', 'methodology_identity', 'reference_identity', 'period'])
def test_missing_scientific_facts_remain_unknown(name):
    first, last = pair()
    result = assess_applicability('change', (first, replace(last, **{name: None})))
    assert result.outcome == 'unknown'
    assert not result.applicable


def test_numeric_profile_carries_no_economic_comparability():
    first, last = pair()
    unknown = replace(last, definition_identity=None, perimeter=None)
    assert assess_applicability('change', (first, unknown)).outcome == 'unknown'
    assert assess_applicability('change', (first, unknown), numeric_only=True).outcome == 'pass'


def test_conditional_assumptions_require_exact_permission_and_propagate():
    first, last = pair()
    conditional = replace(last, assumptions=('rounding-tolerance:1',))
    assert assess_applicability('change', (first, conditional)).outcome == 'fail'
    result = assess_applicability('change', (first, conditional), permitted_assumptions=('rounding-tolerance:1',))
    assert result.outcome == 'conditional' and result.assumptions == ('rounding-tolerance:1',)
    unknown = replace(conditional, reference_identity=None)
    result = assess_applicability('change', (first, unknown), permitted_assumptions=('rounding-tolerance:1',))
    assert result.outcome == 'unknown' and result.assumptions == ('rounding-tolerance:1',)


def test_ratio_allows_different_metrics_but_requires_matching_period_and_perimeter():
    first = operand()
    other = replace(first, metric='total', definition_identity='total-definition')
    assert assess_applicability('ratio', (first, other)).outcome == 'pass'
    assert assess_applicability('ratio', (first, replace(other, period=PeriodRef('as_of', as_of=date(2026, 2, 1))))).outcome == 'fail'


def test_overlap_is_not_disjoint_aggregation_proof():
    assert assess_applicability('aggregate', (operand(), operand())).outcome == 'unknown'


def test_known_accumulation_windows_and_order_remain_distinct():
    first = operand(quantity_kind='flow', basis='ytd', period=PeriodRef('interval', start=date(2025, 1, 1), end=date(2025, 6, 30)))
    last = replace(first, period=PeriodRef('interval', start=date(2026, 1, 1), end=date(2026, 6, 30)))
    assert assess_applicability('change', (first, last), same_window=True).outcome == 'pass'
    assert assess_applicability('change', (first, replace(last, period=PeriodRef('interval', start=date(2026, 1, 1), end=date(2026, 9, 30)))), same_window=True).outcome == 'fail'
    assert assess_applicability('change', (last, first)).outcome == 'fail'


def test_row_reader_never_invents_missing_definition_or_perimeter():
    value = operand_semantics({'metric': 'balance', 'period_kind': 'interval', 'period': '2024-02', 'value_status': 'reported'})
    assert value.period.end == date(2024, 2, 29)
    assert value.perimeter is None and value.definition_identity is None
    assert assess_comparability((value, value)).outcome == 'unknown'


def test_period_ref_without_real_dates_cannot_become_operand_semantics():
    with pytest.raises(ValueError, match='operand_period_invalid'):
        operand(period=PeriodRef('as_of', as_of='2026-01-01'))
