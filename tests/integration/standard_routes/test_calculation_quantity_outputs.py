"""Derived quantity metadata describes the exact accepted arithmetic result."""
from decimal import Decimal

import pytest

from stratbox.sdk import StrategyBox
from stratbox.shared.data.datasets.models import SourceDataset
from stratbox.shared.data.qualifications import operand_semantics


def _dataset(*, kind='stock', unit='RUB', values=('100.0001', '100.0003'), metric='balance'):
    common = {'metric': metric, 'measure_kind': kind, 'quantity_kind': kind, 'unit': unit,
        'scale': Decimal(1), 'period_kind': 'as_of', 'frequency': 'monthly',
        'subject_namespace': 'bank', 'subject': '100', 'dimensions': {}, 'perimeter': 'individual',
        'definition_identity': 'definition:1', 'methodology_identity': 'method:1',
        'reference_identity': 'banks:2026', 'value_status': 'reported'}
    rows = tuple({**common, 'period': '2026-0' + str(ordinal + 1) + '-01', 'value': Decimal(value)}
        for ordinal, value in enumerate(values))
    semantics = {name: common[name] for name in ('measure_kind', 'quantity_kind', 'unit', 'scale', 'period_kind')}
    return SourceDataset('fixture.quantity', rows, semantics)


@pytest.mark.parametrize('action,denominator,kind,unit,value', (
    ('change', None, 'net_change', 'RUB', Decimal('0.0002')),
    ('index', None, 'rate', 'percent', Decimal('5.2500')),
    ('ratio', '25', 'ratio', 'ratio', Decimal(4)),
    ('ratio', '0', 'ratio', 'ratio', None),
))
def test_standard_calculation_and_canonical_body_keep_output_quantity_consistent(action, denominator, kind, unit, value):
    if action == 'ratio':
        inputs = {'numerator': _dataset(values=('100',)), 'denominator': _dataset(values=(denominator,))}
    else:
        dataset = _dataset(kind='index', unit='percent', values=('105.2500',)) if action == 'index' else _dataset()
        inputs = {'observations': dataset}
    with StrategyBox() as box:
        result = box.invoke('command.calculate.' + action, inputs=inputs)
        assert result.outcome == 'succeeded', result.diagnostic_codes
        output = result.output('dataset')
        canonical = box.evidence.value(result.accepted_use('dataset'))
        assert canonical == output
        for actual in (output, canonical):
            row, = actual.rows
            assert row['value'] == value and (value is None or isinstance(row['value'], Decimal))
            assert row['measure_kind'] == row['quantity_kind'] == kind
            assert actual.semantics['measure_kind'] == actual.semantics['quantity_kind'] == kind
            assert row['unit'] == actual.semantics['unit'] == unit
            assert row['scale'] == actual.semantics['scale'] == 1
            assert row['period_kind'] == actual.semantics['period_kind'] == (
                'interval' if action == 'change' else 'as_of')
            assert operand_semantics(row, actual.semantics).quantity_kind == kind
            assert row['value_status'] == ('undefined' if value is None else 'derived')
        # Correct arithmetic metadata alone supplies no accepted science claim.
        assert not box.evidence.qualifications(result.accepted_use('dataset')).claims


def test_heterogeneous_change_rows_have_no_single_global_quantity_unit_or_period_kind():
    stock = _dataset()
    count = _dataset(kind='count', unit='person', values=('10', '12'), metric='count')
    mixed = SourceDataset(stock.source_id, (*stock.rows, *count.rows), stock.semantics)
    with StrategyBox() as box:
        result = box.invoke('command.calculate.change', inputs={'observations': mixed})
        assert result.outcome == 'succeeded', result.diagnostic_codes
        canonical = box.evidence.value(result.accepted_use('dataset'))
        assert canonical == result.output('dataset')
        assert {row['measure_kind'] for row in canonical.rows} == {'net_change', 'difference'}
        assert all(row['quantity_kind'] == row['measure_kind'] for row in canonical.rows)
        assert {row['value'] for row in canonical.rows} == {Decimal('0.0002'), Decimal(2)}
        for name in ('measure_kind', 'quantity_kind', 'unit', 'period_kind', 'period'):
            assert name not in canonical.semantics


def test_period_flow_replaces_cumulative_dataset_defaults():
    source = _dataset(kind='flow', values=('10', '25'))
    ends = ('2026-01-31', '2026-02-28')
    rows = tuple({**row, 'basis': 'ytd', 'value_basis': 'ytd', 'period_kind': 'interval',
        'period': ('2026-01-01', end), 'period_start': '2026-01-01', 'period_end': end}
        for row, end in zip(source.rows, ends))
    cumulative = SourceDataset(source.source_id, rows, {**source.semantics, 'basis': 'ytd',
        'value_basis': 'ytd', 'period_kind': 'interval', 'period': ('2026-01-01', ends[-1]),
        'period_start': '2026-01-01', 'period_end': ends[-1]})
    with StrategyBox() as box:
        result = box.invoke('command.calculate.flow', inputs={'observations': cumulative})
        assert result.outcome == 'succeeded', result.diagnostic_codes
        canonical = box.evidence.value(result.accepted_use('dataset'))
        assert canonical == result.output('dataset')
        assert tuple(row['value'] for row in canonical.rows) == (Decimal(10), Decimal(15))
        assert canonical.semantics['basis'] == canonical.semantics['value_basis'] == 'period_flow'
        assert canonical.semantics['measure_kind'] == canonical.semantics['quantity_kind'] == 'flow'
        for name in ('period', 'period_start', 'period_end'):
            assert name not in canonical.semantics
