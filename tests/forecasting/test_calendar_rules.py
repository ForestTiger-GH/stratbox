from dataclasses import replace
from decimal import Decimal, localcontext

import pytest

from stratbox.forecasting.evaluate import evaluate
from stratbox.sdk.forecasting import (CellKey, ForecastDocument, ForecastRule, ForecastRuleSet,
    ForecastScenario, IndicatorBinding, parse_period, subperiods)


def k(indicator, period):
    return CellKey(indicator, 'base', parse_period(period))


def document(indicators, rules, values):
    return ForecastDocument('example', 'Example', indicators, (ForecastScenario('base', 'Base'),),
                            ForecastRuleSet('2026/1', rules), entered={key: Decimal(value) for key, value in values.items()})


def test_calendar_leap_and_mixed_complete_flow():
    year = parse_period('2028')
    months = subperiods(year, 'M')
    assert months[1].end.isoformat() == '2028-02-29'
    assert months[11].shift(1) == parse_period('2029-01')
    assert months[0].shift(-1) == parse_period('2027-12')
    with pytest.raises(ValueError, match='forecast.period_invalid'):
        parse_period('1/2/2028')
    out = k('flow', '2028')
    parts = tuple(k('flow', period) for period in ('2028-Q1', '2028-Q2', '2028-Q3', '2028-10', '2028-11', '2028-12'))
    rule = ForecastRule('flow.year', 'sum', out, parts, required=True)
    doc = document((IndicatorBinding('flow', 'Flow', 'RUB', 'flow'),), (rule,), {part: '2' for part in parts})
    assert evaluate(doc).cells[out].value == 12
    partial = replace(doc, entered={key: value for key, value in doc.entered.items() if key != parts[-1]})
    result = evaluate(partial, previous=evaluate(doc))
    assert out not in result.cells and not result.can_seal
    finding, = result.findings
    assert finding.code == 'forecast.missing_base' and finding.present_inputs == parts[:-1]
    bad = replace(doc, rules=ForecastRuleSet('bad', (replace(rule, inputs=parts[:-1]),)))
    assert evaluate(bad).findings[0].code == 'forecast.rule_period_invalid'


def test_rules_units_zero_denominator_weighted_average_and_growth():
    indicators = (IndicatorBinding('value', 'Value', 'RUB', 'average'), IndicatorBinding('weight', 'Weight', 'days', 'flow'),
                  IndicatorBinding('growth', 'Growth', '1', 'growth'), IndicatorBinding('usd', 'Dollars', 'USD', 'stock'),
                  IndicatorBinding('rate', 'Rate', 'EUR/USD', 'ratio'), IndicatorBinding('converted', 'Converted', 'RUB', 'formula'))
    quarter = '2028-Q1'
    pairs = tuple(value for month in ('2028-01', '2028-02', '2028-03')
                  for value in (k('value', month), k('weight', month)))
    annual = k('growth', '2028')
    rates = tuple(k('growth', period) for period in ('2028-Q1', '2028-Q2', '2028-Q3', '2028-Q4'))
    average = k('value', quarter)
    translated = k('converted', quarter)
    rules = (ForecastRule('average', 'weighted_average', average, pairs),
             ForecastRule('growth', 'compound', annual, rates),
             ForecastRule('fx', 'fx_total', translated, (average, k('usd', quarter), k('rate', quarter))))
    inputs = {**dict(zip(pairs, (10, 1, 20, 2, 30, 3))), **{key: '.1' for key in rates},
              k('usd', quarter): '2', k('rate', quarter): '90'}
    doc = document(indicators, rules, inputs)
    with localcontext() as context:
        context.prec = 3
        result = evaluate(doc)
    assert result.cells[annual].value == Decimal('0.4641')
    assert str(result.cells[average].value).startswith('23.3333333333')
    assert 'forecast.unit_mismatch' in {item.code for item in result.findings}
    zero = replace(doc, entered={**doc.entered, **{key: Decimal(0) for key in pairs[1::2]}})
    assert 'forecast.zero_denominator' in {item.code for item in evaluate(zero).findings}


def test_comparing_annual_and_detail_preserves_both_inputs_and_explicit_authority():
    stock = IndicatorBinding('stock', 'Stock', 'RUB', 'stock')
    year, december = k('stock', '2028'), k('stock', '2028-12')
    rule = ForecastRule('stock.close', 'close', year, (december,), absolute_tolerance=Decimal('.1'))
    doc = document((stock,), (rule,), {year: '100', december: '105'})
    result = evaluate(doc)
    assert result.cells[year].value == 100 and result.cells[year].alternate == 105 and not result.can_seal
    decision = replace(doc, rules=ForecastRuleSet('decision', (replace(rule, authority='derived'),)))
    resolved = evaluate(decision, previous=result)
    assert resolved.can_seal and resolved.cells[year].value == 105 and resolved.cells[year].alternate == 100
    assert resolved.findings[0].difference == -5


def test_cyclic_rule_graph_is_blocked_where_an_independent_calculation_is_available():
    indicators = (IndicatorBinding('a', 'A', '1', 'ratio'), IndicatorBinding('b', 'B', '1', 'ratio'),
                  IndicatorBinding('provided', 'Provided', '1', 'ratio'), IndicatorBinding('standalone', 'Standalone', '1', 'ratio'))
    a, b, provided, independent = (k(name, '2028') for name in ('a', 'b', 'provided', 'standalone'))
    rules = (ForecastRule('a', 'ratio', a, (b, provided)), ForecastRule('b', 'ratio', b, (a, provided)),
             ForecastRule('independent', 'ratio', independent, (provided, provided)))
    result = evaluate(document(indicators, rules, {provided: '2'}))
    assert result.cells[independent].value == 1
    assert {item.cell_key for item in result.findings if item.code == 'forecast.cycle'} == {a, b}
    assert not result.can_seal
