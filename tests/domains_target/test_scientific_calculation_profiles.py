"""Domain calculation profiles refuse absent or conflicting economic facts."""
from dataclasses import replace
from decimal import Decimal
from types import SimpleNamespace

import pytest

from stratbox.actions.catalog.domains import load_domains
from stratbox.shared.data.datasets.models import SourceDataset
from stratbox.shared.errors.failures import ExecutionFailure
from stratbox.shared.data.datasets import calculations


def row(metric, value, period, *, kind='stock', unit='count', basis=None):
    interval = isinstance(period, tuple)
    return {
        'metric': metric, 'value': Decimal(value), 'value_status': 'reported',
        'measure_kind': kind, 'unit': unit, 'scale': Decimal(1),
        'period': period, 'period_kind': 'interval' if interval else 'as_of',
        'frequency': 'monthly', 'basis': basis,
        'subject': 'RU', 'subject_namespace': 'geography',
        'perimeter': 'explicit_reviewed_population', 'dimensions': (),
        'definition_identity': 'reviewed-definition:' + metric,
        'methodology_identity': 'reviewed-methodology',
        'reference_identity': 'reviewed-native-reference',
    }


def settings(domain, identifier, action):
    record = load_domains((domain,)).domains[domain].calculations[identifier]
    assert record.lifecycle.applicability_mode == 'scientific'
    value = record.commands[action].settings
    assert value['semantic_profile'] == 'scientific'
    return value


@pytest.mark.parametrize('domain,identifier,kind,unit,basis,periods', (
    ('fns', 'fns.stock_change', 'stock', 'count', None, ('2026-01-31', '2026-02-28')),
    ('minfin', 'minfin.nwf.changes', 'stock', 'RUB', None, ('2026-01-31', '2026-02-28')),
    ('minfin', 'minfin.budget.changes', 'flow', 'RUB', 'ytd',
        (('2025-01-01', '2025-02-28'), ('2026-01-01', '2026-02-28'))),
))
def test_changes_require_complete_compatible_operand_basis(domain, identifier, kind, unit, basis, periods):
    spec = settings(domain, identifier, 'command.calculate.change')
    values = SourceDataset('reviewed-source', tuple(row('amount', amount, period,
        kind=kind, unit=unit, basis=basis) for amount, period in zip((10, 14), periods)))
    derived = calculations.calculate_change({'observations': values}, spec, {})['dataset']
    assert derived.rows[0]['value'] == 4
    assert derived.semantics['applicability_outcome'] == 'pass'
    unknown = replace(values, rows=tuple({k: v for k, v in item.items()
        if k != 'methodology_identity'} for item in values.rows))
    with pytest.raises(ExecutionFailure, match='applicability_unproven'):
        calculations.calculate_change({'observations': unknown}, spec, {})
    conflict = replace(values, rows=(values.rows[0], {**values.rows[1], 'perimeter': 'different'}))
    with pytest.raises(ExecutionFailure):
        calculations.calculate_change({'observations': conflict}, spec, {})


def test_fiscal_deaccumulation_requires_known_basis_and_consecutive_periods():
    spec = settings('minfin', 'minfin.budget.period_flows', 'command.calculate.flow')
    values = SourceDataset('reviewed-source', (
        row('revenue', 10, ('2026-01-01', '2026-01-31'), kind='flow', unit='RUB', basis='ytd'),
        row('revenue', 25, ('2026-01-01', '2026-02-28'), kind='flow', unit='RUB', basis='ytd')))
    derived = calculations.calculate_flow({'observations': values}, spec, {})['dataset']
    assert tuple(item['value'] for item in derived.rows) == (10, 15)
    assert derived.rows[1]['period'] == ('2026-02-01', '2026-02-28')
    unknown = replace(values, rows=tuple({**item, 'reference_identity': None} for item in values.rows))
    with pytest.raises(ExecutionFailure, match='applicability_unproven'):
        calculations.calculate_flow({'observations': unknown}, spec, {})


@pytest.mark.parametrize('domain,identifier,kind,unit,basis,period', (
    ('fns', 'fns.stock_share', 'stock', 'count', None, '2026-01-31'),
    ('minfin', 'minfin.budget.ratios', 'flow', 'RUB', 'ytd', ('2026-01-01', '2026-01-31')),
))
def test_generic_valued_ratios_preserve_scope_and_refuse_unknown_definitions(domain, identifier, kind, unit, basis, period):
    spec = settings(domain, identifier, 'command.calculate.ratio')
    a = SourceDataset('source', (row('numerator', 2, period, kind=kind, unit=unit, basis=basis),))
    b = SourceDataset('source', (row('denominator', 8, period, kind=kind, unit=unit, basis=basis),))
    result = calculations.calculate_ratio({'numerator': a, 'denominator': b}, spec, {})['dataset']
    assert result.rows[0]['value'] == Decimal('0.25')
    assert result.rows[0]['measure_kind'] == 'ratio'
    unknown = replace(b, rows=({**b.rows[0], 'definition_identity': None},))
    with pytest.raises(ExecutionFailure, match='applicability_unproven'):
        calculations.calculate_ratio({'numerator': a, 'denominator': unknown}, spec, {})
    wrong_unit = replace(b, rows=({**b.rows[0], 'unit': 'person'},))
    with pytest.raises(ExecutionFailure):
        calculations.calculate_ratio({'numerator': a, 'denominator': wrong_unit}, spec, {})


def test_rosstat_native_index_base_remains_attached_to_growth():
    spec = settings('rosstat', 'rosstat.index_growth', 'command.calculate.index')
    value = row('production.yoy_index', 105, ('2026-01-01', '2026-01-31'),
        kind='index', unit='percent', basis='same_month_previous_year')
    value['dimensions'] = (('comparison_base', 'same_month_previous_year'),)
    values = SourceDataset('reviewed-source', (value,))
    result = calculations.calculate_index({'observations': values}, spec, {})['dataset']
    assert result.rows[0]['value'] == 5
    assert result.rows[0]['dimensions'] == value['dimensions']
    assert result.rows[0]['basis'] == 'same_month_previous_year'
    with pytest.raises(ExecutionFailure, match='applicability_unproven'):
        calculations.calculate_index({'observations': replace(values, rows=({**value,
            'definition_identity': None},))}, spec, {})


def test_rosstat_growth_binding_requires_native_percent_units_and_scale():
    from stratbox.domains.russia.rosstat.calculations.methods.index_growth import percent_index_growth
    spec = settings('rosstat', 'rosstat.index_growth', 'command.calculate.index')
    context = SimpleNamespace(parameters={}, checkpoint=lambda: None)
    value = row('production.yoy_index', 105, ('2026-01-01', '2026-01-31'),
        kind='index', unit='percent', basis='same_month_previous_year')
    values = SourceDataset('reviewed-source', (value,))
    assert percent_index_growth({'observations': values}, spec, context)['dataset'].rows[0]['value'] == 5
    for alteration in ({'unit': 'ratio'}, {'scale': Decimal(100)}):
        with pytest.raises(ValueError, match='index_unit_invalid'):
            percent_index_growth({'observations': replace(values, rows=({**value, **alteration},))}, spec, context)
