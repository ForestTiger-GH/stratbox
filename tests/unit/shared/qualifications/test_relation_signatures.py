"""Dimensional relations use exact roles without loosening temporal science."""
from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from stratbox.shared.data.assessment import Assessment
from stratbox.shared.data.codecs.canonical import canonical_tree
from stratbox.shared.data.codecs.portable import restore_tree
from stratbox.shared.data.datasets.calculations import calculate_ratio, calculate_flow
from stratbox.shared.data.datasets.models import SourceDataset
from stratbox.shared.data.observations import PeriodRef
from stratbox.shared.data.qualifications import (
    OperandRole, RatioSignature, OperandSemantics, assess_ratio, assess_applicability,
)
from stratbox.shared.errors.failures import ExecutionFailure


def signature():
    return RatioSignature('loan-per-borrower', OperandRole('loans', 'stock', 'RUB', Decimal(1000)),
        OperandRole('borrowers', 'count', 'person'), 'RUB/person')


def operands():
    common = dict(period=PeriodRef('as_of', as_of=date(2026, 1, 1)), frequency='monthly',
        subject_namespace='region', subject='RU-01', dimensions={}, perimeter='residents',
        methodology_identity='same-publisher-method', reference_identity='regions-2026',
        value_status='reported', coverage_status='complete')
    return (OperandSemantics(metric='loans', quantity_kind='stock', unit='RUB', scale=Decimal(1000),
                definition_identity='loans-definition', **common),
            OperandSemantics(metric='borrowers', quantity_kind='count', unit='person', scale=Decimal(1),
                definition_identity='borrowers-definition', **common))


def dataset(operand, value):
    facts = {name: getattr(operand, name) for name in operand.__dataclass_fields__
        if name not in {'assumptions', 'coverage_status'}}
    facts.update(measure_kind=operand.quantity_kind, value=Decimal(value))
    return SourceDataset('fixture', (facts,), assessment=Assessment('complete'))


def test_dimensional_ratio_requires_exact_roles_and_keeps_original_evidence_identity():
    relation, values = signature(), operands()
    assert assess_applicability('ratio', values).outcome == 'fail'
    accepted = assess_ratio(relation, values)
    assert accepted.outcome == 'pass'
    assert accepted.operand_identities == tuple(value.identity for value in values)
    assert restore_tree(canonical_tree(relation)) == relation
    assert restore_tree(canonical_tree(accepted)) == accepted
    assert assess_ratio(relation, values[::-1]).outcome == 'fail'
    assert assess_ratio(relation, (values[0], replace(values[1], reference_identity='different'))).outcome == 'fail'
    assert assess_ratio(relation, (values[0], replace(values[1], definition_identity=None))).outcome == 'unknown'


def test_ratio_applies_scale_conversion_and_preserves_partial_science():
    left, right = operands()
    inputs = {'numerator': dataset(left, 100), 'denominator': dataset(right, 20)}
    result = calculate_ratio(inputs, {'relation_signature': signature(), 'semantic_profile': 'scientific'}, {})['dataset']
    assert result.rows[0]['value'] == Decimal(5000)
    assert result.rows[0]['unit'] == 'RUB/person'
    assert result.semantics['applicability_outcome'] == 'pass' and result.assessment.complete
    unknown = {**inputs, 'denominator': dataset(replace(right, definition_identity=None), 20)}
    result = calculate_ratio(unknown, {'relation_signature': signature()}, {})['dataset']
    assert result.semantics['applicability_outcome'] == 'unknown'
    assert not result.assessment.complete
    with pytest.raises(ExecutionFailure, match='applicability_unproven'):
        calculate_ratio(unknown, {'relation_signature': signature(), 'semantic_profile': 'scientific'}, {})


def test_ytd_flow_requires_the_same_explicit_accumulation_start():
    first = replace(operands()[0], quantity_kind='flow', scale=Decimal(1), basis='ytd',
        period=PeriodRef('interval', start=date(2026, 1, 1), end=date(2026, 1, 31)))
    second = replace(first, period=PeriodRef('interval', start=date(2026, 2, 1), end=date(2026, 2, 28)))
    assert assess_applicability('flow', (first, second)).outcome == 'fail'
    proper = replace(second, period=PeriodRef('interval', start=date(2026, 1, 1), end=date(2026, 2, 28)))
    assert assess_applicability('flow', (first, proper)).outcome == 'pass'
    current = replace(first, period=PeriodRef('interval', start=date(2027, 1, 1), end=date(2027, 1, 31)))
    assert assess_applicability('flow', (proper, current)).outcome == 'fail'


def test_year_reset_can_start_new_ytd_sequence_without_cross_year_subtraction():
    base = replace(operands()[0], quantity_kind='flow', scale=Decimal(1), basis='ytd')
    entries = []
    for year, value in ((2026, 100), (2027, 120)):
        item = replace(base, period=PeriodRef('interval', start=date(year, 1, 1), end=date(year, 1, 31)))
        entries.extend(dataset(item, value).rows)
    source = SourceDataset('fixture', tuple(entries), assessment=Assessment('complete'))
    result = calculate_flow({'observations': source}, {'semantic_profile': 'scientific'}, {})['dataset']
    assert [row['value'] for row in result.rows] == [Decimal(100), Decimal(120)]
    assert result.semantics['applicability_outcome'] == 'pass'


def test_lifetime_cumulative_value_cannot_become_first_month_flow():
    value = replace(operands()[0], quantity_kind='flow', scale=Decimal(1), basis='cumulative',
        period=PeriodRef('interval', start=date(2025, 1, 1), end=date(2026, 1, 31)))
    with pytest.raises(ExecutionFailure, match='preceding_ytd_required'):
        calculate_flow({'observations': dataset(value, 100)}, {'semantic_profile': 'scientific'}, {})
