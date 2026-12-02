"""Derived metrics author new meanings while retaining exact operand meanings."""
from decimal import Decimal

from stratbox.shared.data.assessment import Assessment
from stratbox.shared.data.codecs.canonical import canonical_tree
from stratbox.shared.data.codecs.portable import restore_tree
from stratbox.shared.data.datasets.calculations import calculate_change, calculate_ratio, calculate_flow
from stratbox.shared.data.datasets.models import SourceDataset
from stratbox.shared.data.qualifications import operand_semantics


def row(value, period='2026-01-01', **extra):
    return {'metric': 'balance', 'quantity_kind': 'stock', 'measure_kind': 'stock',
        'unit': 'RUB', 'scale': Decimal(1), 'period': period, 'period_kind': 'as_of',
        'frequency': 'monthly', 'subject_namespace': 'bank', 'subject': '100',
        'dimensions': {}, 'perimeter': 'individual', 'definition_identity': 'balance-definition',
        'methodology_identity': 'publisher-method', 'reference_identity': 'banks-2026',
        'value_status': 'reported', 'value': Decimal(value), **extra}


def dataset(*rows):
    return SourceDataset('fixture', rows, assessment=Assessment('complete'))


def test_change_and_growth_have_distinct_meaning_and_keep_exact_operand_basis():
    source = dataset(row(100), row(120, '2026-02-01'))
    settings = {'semantic_profile': 'scientific'}
    absolute = calculate_change({'observations': source}, settings, {})['dataset']
    growth = calculate_change({'observations': source}, {**settings, 'mode': 'percent'}, {})['dataset']
    a, b = absolute.rows[0], growth.rows[0]
    assert a['definition_identity'] != 'balance-definition'
    assert b['definition_identity'] not in {a['definition_identity'], 'balance-definition'}
    assert a['methodology_identity'] != 'publisher-method'
    basis = a['derivation_basis']
    assert basis['operation'] == 'change'
    assert tuple(value['operand_identity'] for value in basis['operands']) == tuple(
        operand_semantics(value, source.semantics).identity for value in source.rows)
    assert {value['definition_identity'] for value in basis['operands']} == {'balance-definition'}
    assert {value['methodology_identity'] for value in basis['operands']} == {'publisher-method'}
    assert source.identity in absolute.lineage
    assert absolute.semantics['definition_identity'] == a['definition_identity']
    assert calculate_change({'observations': source}, settings, {})['dataset'] == absolute
    assert restore_tree(canonical_tree(absolute)) == absolute


def test_unknown_operand_definition_stays_unknown_for_following_consumers():
    source = dataset(row(100, definition_identity=None), row(120, '2026-02-01', definition_identity=None))
    result = calculate_change({'observations': source}, {}, {})['dataset']
    assert result.rows[0]['definition_identity'] is None
    assert 'definition_identity' not in result.semantics
    assert operand_semantics(result.rows[0], result.semantics).definition_identity is None
    assert result.semantics['applicability_outcome'] == 'unknown'
    assert not result.assessment.complete


def test_ratio_meaning_depends_on_both_operand_definitions():
    numerator = dataset(row(10))
    results = []
    for definition in ('total-definition-a', 'total-definition-b'):
        denominator = dataset(row(100, metric='total', definition_identity=definition))
        result = calculate_ratio({'numerator': numerator, 'denominator': denominator},
            {'semantic_profile': 'scientific'}, {})['dataset']
        results.append(result)
        assert result.rows[0]['derivation_basis']['operands'][1]['definition_identity'] == definition
        assert denominator.identity in result.lineage
    assert results[0].rows[0]['value'] == results[1].rows[0]['value']
    assert results[0].rows[0]['definition_identity'] != results[1].rows[0]['definition_identity']


def test_first_and_following_month_flows_share_the_same_definition():
    common = dict(measure_kind='flow', quantity_kind='flow', basis='ytd', period_kind='interval',
        period_start='2026-01-01')
    source = dataset(row(100, ('2026-01-01', '2026-01-31'), period_end='2026-01-31', **common),
        row(220, ('2026-01-01', '2026-02-28'), period_end='2026-02-28', **common))
    result = calculate_flow({'observations': source}, {'semantic_profile': 'scientific'}, {})['dataset']
    first, following = result.rows
    assert first['definition_identity'] == following['definition_identity']
    assert first['methodology_identity'] == following['methodology_identity']
    assert len(first['derivation_basis']['operands']) == 1
    assert len(following['derivation_basis']['operands']) == 2
    assert first['definition_identity'] != 'balance-definition'
