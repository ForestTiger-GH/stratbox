"""Calendar results are checked against known sums independent of the workbook renderer."""
from datetime import date
from decimal import Decimal, localcontext

import pytest

from stratbox.sdk import StrategyBox
from stratbox.shared.data.assessment import Assessment
from stratbox.shared.data.period_conversion import PeriodConversion, convert_series
from stratbox.shared.data.timeseries import TimeSeries
from stratbox.shared.errors.failures import ExecutionFailure
from stratbox.shared.time.aggregation import Frequency, PeriodRule, aggregate_period


def monthly(values, kind='flow', year=2020):
    return TimeSeries({'metric': 'issued', 'currency': 'RUB', 'subject': 'RU'},
                      tuple(f'{year}-{m:02}' for m in range(1, len(values)+1)), tuple(values),
                      'million_rubles', 'monthly', kind, assessment=Assessment('complete'))


def test_native_operation_quarters_chain_to_the_same_year_and_keep_lineage():
    original = monthly(range(1, 13))
    spec = PeriodConversion(Frequency.QUARTERLY, PeriodRule.SUM)
    with StrategyBox() as box:
        result = box.invoke('operation.timeseries.aggregate',
                            inputs={'series': original, 'conversion': spec})
        assert result.outcome == 'succeeded', result.diagnostics
        quarters = result.output('series')
        assert quarters.values == (6, 15, 24, 33)
        assert quarters.lineage[-1] == spec and quarters.coordinates['currency'] == 'RUB'
        assert quarters.coordinates['frequency'] == 'quarterly'
        assert result.output('assessment').complete
        first = result.output('periods')[0]
        assert first.inputs[1] == date(2020, 2, 29)
        assert first.start == date(2020, 1, 1) and first.end == date(2020, 3, 31)
        assert not first.missing
        for series in (original, quarters):
            annual = box.invoke('command.timeseries.aggregate', inputs={
                'series': series, 'conversion': PeriodConversion('annual', 'sum')})
            assert annual.output('series').values == (78,)
            operands = annual.output('periods')[0].inputs
            if series is quarters:
                assert operands == tuple(row.end for row in result.output('periods'))
            else:
                assert len(operands) == 12


def test_missing_month_is_local_and_never_acts_as_zero():
    values = list(range(1, 13))
    values[1] = None
    data = monthly(values)
    result, info = convert_series(data, PeriodConversion('quarterly', 'sum'))
    assert result.values == (None, 15, 24, 33)
    assert result.assessment.status == 'partial'
    assert info[0].missing == (date(2020, 2, 29),)
    assert convert_series(data, PeriodConversion('annual', 'sum'))[0].values == (None,)
    values[1] = 0
    assert convert_series(monthly(values), PeriodConversion('annual', 'sum'))[0].values == (76,)
    values[-1] = None
    stocks = monthly(values, 'stock')
    assert convert_series(stocks, PeriodConversion('quarterly', 'end'))[0].values == (3, 6, 9, None)


def test_difference_resets_and_yearly_index_cannot_be_a_monthly_ratio():
    totals = monthly([1, 3, 6, 10, 15, 21, 28, 36, 45, 55, 66, 78], 'flow_ytd')
    quarters, proof = convert_series(totals, PeriodConversion('quarterly', 'difference'))
    assert quarters.values == (6, 15, 24, 33) and quarters.measure_kind == 'flow'
    assert proof[0].inputs == (date(2020, 3, 31),)
    assert proof[1].inputs == (date(2020, 6, 30), date(2020, 3, 31))
    index = monthly([None]*11+[Decimal('101.1')], 'index_ytd')
    year, _ = convert_series(index, PeriodConversion('annual', 'year_to_date'))
    assert year.values == (Decimal('101.1'),) and year.measure_kind == 'index'
    for kind, method in [('stock','sum'), ('rate','sum'), ('index','ratio'), ('flow','end'),
                         ('flow','year_to_date'), ('index_ytd','difference')]:
        with pytest.raises(ExecutionFailure):
            convert_series(monthly(range(12), kind), PeriodConversion('annual', method))


def test_calendar_gaps_and_misaligned_inputs():
    series = TimeSeries({}, ('2019-Q4','2020-Q4'), (17, 8), 'count', 'quarterly', 'stock')
    result, _ = convert_series(series, PeriodConversion('quarterly','end'))
    assert result.values == (17, None, None, None, 8)
    with pytest.raises(ExecutionFailure):
        convert_series(series, PeriodConversion('monthly', 'end'))
    with pytest.raises(ValueError):
        PeriodConversion('quarterly', 'sum', last=date(2020, 2, 29))
    for dates in [('2020-03', date(2020, 3, 31)), ('2020-02', '2020-03-01')]:
        with pytest.raises(ExecutionFailure):
            convert_series(TimeSeries({}, dates, (1, 2), 'count', 'monthly', 'flow'),
                           PeriodConversion('quarterly', 'sum'))


def test_decimal_precision_and_explicit_empty_end():
    with localcontext() as ctx:
        ctx.prec = 3
        numbers = monthly([Decimal('99999999999.09'), Decimal('.01'), 1])
        result, info = convert_series(numbers, PeriodConversion(
            'quarterly', 'sum', last=date(2020, 6, 30)))
        assert result.values == (Decimal('100000000000.10'), None)
        assert len(info[1].missing) == 3
    with pytest.raises(ValueError):
        aggregate_period({}, end=date(2020, 2, 29), rule=PeriodRule.SUM,
                         frequency=Frequency.QUARTERLY)
