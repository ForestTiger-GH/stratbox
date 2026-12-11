"""Named economic operations and explicit checks on their operands."""
from __future__ import annotations

from collections.abc import Mapping
from decimal import Decimal
from math import prod

from stratbox.forecasting.calendar import tiles
from stratbox.forecasting.models import ForecastRule, IndicatorBinding
from stratbox.shared.errors import StratboxValueError


def _previous(rule: ForecastRule, *, annual: bool = False) -> bool:
    prior, current = (item.period for item in rule.inputs)
    if prior.frequency != current.frequency or current != rule.output.period:
        return False
    step = {'Y': 1, 'Q': 4, 'M': 12}[current.frequency] if annual else 1
    try:
        return prior == current.shift(-step)
    except StratboxValueError:
        return False


def _calendar_ok(rule: ForecastRule) -> bool:
    period = rule.output.period
    inputs = rule.inputs
    periods = tuple(key.period for key in inputs)
    if any(key.scenario_id != rule.output.scenario_id for key in inputs):
        return False
    if rule.method in {'close', 'sum', 'weighted_average', 'compound'}:
        value_inputs = inputs[::2] if rule.method == 'weighted_average' else inputs
        if any(key.indicator_id != rule.output.indicator_id for key in value_inputs):
            return False
    if rule.method == 'close':
        return (len(periods) == 1 and period.start <= periods[0].start
                and periods[0].end == period.end and periods[0].frequency != period.frequency)
    if rule.method in {'sum', 'compound'}:
        # Compound growth must advance through chronological, consecutive intervals.
        return tiles(period, periods)
    if rule.method == 'weighted_average':
        return (len(periods) % 2 == 0 and periods[::2] == periods[1::2]
                and tiles(period, periods[::2]))
    if rule.method in {'growth', 'growth_yoy', 'level'}:
        if len(inputs) != 2 or not _previous(rule, annual=rule.method == 'growth_yoy'):
            return False
        if rule.method == 'level':
            return inputs[0].indicator_id == rule.output.indicator_id
        return inputs[0].indicator_id == inputs[1].indicator_id
    if rule.method == 'ratio':
        return len(periods) == 2 and all(value == period for value in periods)
    return len(periods) == 3 and all(value == period for value in periods)


def _expected_ratio(numerator: str, denominator: str) -> str:
    return '1' if numerator == denominator else f'{numerator}/{denominator}'


def _unit_ok(rule: ForecastRule, target: IndicatorBinding, operands: tuple[IndicatorBinding, ...]) -> bool:
    output = target.unit
    units = tuple(item.unit for item in operands)
    if rule.method in {'close', 'sum', 'weighted_average', 'compound'}:
        kind = {'close': 'stock', 'sum': 'flow', 'weighted_average': 'average', 'compound': 'growth'}[rule.method]
        if target.kind != kind:
            return False
    if rule.method in {'close', 'sum', 'compound'}:
        return all(unit == output for unit in units)
    if rule.method == 'weighted_average':
        return all(unit == output for unit in units[::2]) and len(set(units[1::2])) == 1
    if rule.method == 'ratio':
        return output == _expected_ratio(*units)
    if rule.method in {'growth', 'growth_yoy'}:
        return target.kind == 'growth' and units[0] == units[1]
    if rule.method == 'level':
        return units == (output, '1') and operands[1].kind == 'growth'
    local, foreign, rate = units
    return output == local and local != foreign and rate == f'{local}/{foreign}'


def validate_rule(rule: ForecastRule, indicators: Mapping[str, IndicatorBinding]) -> str | None:
    if not _calendar_ok(rule):
        return 'forecast.rule_period_invalid'
    if not _unit_ok(rule, indicators[rule.output.indicator_id], tuple(indicators[key.indicator_id] for key in rule.inputs)):
        return 'forecast.unit_mismatch'
    return None


def calculate(rule: ForecastRule, values: tuple[Decimal, ...]) -> Decimal:
    method = rule.method
    if method == 'close':
        return values[0]
    if method == 'sum':
        return sum(values, start=Decimal(0))
    if method == 'compound':
        # The order of authored input keys does not determine the accumulation window.
        ordered = tuple(value for _, value in sorted(zip(rule.inputs, values), key=lambda pair: pair[0].period))
        return prod((1 + value for value in ordered), start=Decimal(1)) - 1
    if method == 'weighted_average':
        pairs = tuple(zip(values[::2], values[1::2]))
        if any(weight < 0 for _, weight in pairs):
            raise StratboxValueError('forecast.weight_invalid')
        denominator = sum(weight for _, weight in pairs)
        numerator = sum(value * weight for value, weight in pairs)
    elif method in {'growth', 'growth_yoy'}:
        denominator, numerator = values
    elif method == 'ratio':
        numerator, denominator = values
    elif method == 'level':
        base, growth = values
        return base * (1 + growth)
    else:
        local, foreign, exchange_rate = values
        return local + foreign * exchange_rate
    if denominator == 0:
        raise StratboxValueError('forecast.zero_denominator')
    quotient = numerator / denominator
    return quotient - 1 if method in {'growth', 'growth_yoy'} else quotient
