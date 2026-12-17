"""Reproducible, single-grain conversions between calendar frequencies."""
from __future__ import annotations

import re
from calendar import monthrange
from dataclasses import dataclass
from datetime import date
from decimal import Decimal
from typing import Literal

from stratbox.shared.data.assessment import Assessment
from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.data.timeseries import TimeSeries
from stratbox.shared.errors.failures import ExecutionFailure
from stratbox.shared.time.aggregation import Frequency, PeriodRule, PeriodValue, aggregate_period
from stratbox.shared.time.periods import period_points


@dataclass(frozen=True)
class PeriodConversion:
    """Explicit target and rule. Optional bounds select closed target endpoints."""
    __semantic_type_id__ = 'data.period_conversion'
    frequency: Literal['monthly', 'quarterly', 'annual']
    rule: Literal['sum', 'end', 'ratio', 'direct', 'year_to_date', 'difference']
    first: date | None = None
    last: date | None = None

    def __post_init__(self):
        # Store portable tokens even if the caller supplied enum constants.
        frequency = Frequency(self.frequency)
        object.__setattr__(self, 'frequency', frequency.value)
        object.__setattr__(self, 'rule', PeriodRule(self.rule).value)
        for day in (self.first, self.last):
            if day is not None and (type(day) is not date or not period_points(
                    frequency.code, day, day, anchor='end')):
                raise ValueError('Bounds must be closed target period ends.')
        if self.first and self.last and self.first > self.last:
            raise ValueError('Reversed period bounds.')


_KINDS = {
    PeriodRule.SUM: {'flow'},
    PeriodRule.END: {'stock', 'rate_as_of', 'as_of'},
    PeriodRule.RATIO: {'ratio', 'index', 'rate'},
    PeriodRule.YEAR_TO_DATE: {'index_ytd', 'ratio_ytd', 'flow_ytd'},
    PeriodRule.DIFFERENCE: {'flow_ytd'},
}


def _day(label, source: Frequency) -> date:
    if type(label) is date:
        day = label
    elif isinstance(label, str):
        if source is Frequency.MONTHLY and re.fullmatch(r'[0-9]{4}-[0-9]{2}', label):
            first = date.fromisoformat(label + '-01')
            return first.replace(day=monthrange(first.year, first.month)[1])
        if source is Frequency.QUARTERLY and re.fullmatch(r'[0-9]{4}-Q[1-4]', label):
            year, month = int(label[:4]), int(label[-1]) * 3
            return date(year, month, monthrange(year, month)[1])
        if source is Frequency.ANNUAL and re.fullmatch(r'[0-9]{4}', label):
            return date(int(label), 12, 31)
        day = date.fromisoformat(label)
    else:
        raise ValueError('Expected a calendar label or closing date.')
    if day.month % source.months or day.day != monthrange(day.year, day.month)[1]:
        raise ValueError('Misaligned source period.')
    return day


def convert_series(series: TimeSeries, conversion: PeriodConversion, *, checkpoint=lambda: None
                   ) -> tuple[TimeSeries, tuple[PeriodValue, ...]]:
    """Emit closed calendar periods, including holes, never a partial sum."""
    rule = PeriodRule(conversion.rule)
    target = Frequency(conversion.frequency)
    if not series.unit or not series.measure_kind or (
            rule in _KINDS and series.measure_kind not in _KINDS[rule]):
        raise ExecutionFailure('timeseries.semantics_required')
    if not series.periods:
        raise ExecutionFailure('timeseries.insufficient_history')
    try:
        source = Frequency(series.frequency)
        points = {}
        for label, number in zip(series.periods, series.values, strict=True):
            day = _day(label, source)
            if day in points or (number is not None and not (
                    type(number) is int or isinstance(number, Decimal) and number.is_finite())):
                raise ValueError('Duplicate period or invalid number.')
            points[day] = number
        lower = conversion.first or min(points)
        upper = conversion.last or max(points)
        ends = period_points(target.code, lower, upper, anchor='end')
        if not ends:
            raise ExecutionFailure('timeseries.insufficient_history')
        results = []
        for end in ends:
            checkpoint()
            results.append(aggregate_period(points, end=end, frequency=target,
                                            source_frequency=source, rule=rule))
    except (ValueError, TypeError, ArithmeticError) as error:
        raise ExecutionFailure('timeseries.invalid_periods') from error

    missing = any(row.missing for row in results)
    kind = (series.measure_kind.removesuffix('_ytd') if rule in (
        PeriodRule.YEAR_TO_DATE, PeriodRule.DIFFERENCE) else series.measure_kind)
    coordinates = dict(series.coordinates)
    coordinates.update(frequency=target.value, measure_kind=kind)
    status = series.assessment.status
    if status == 'complete' and not series.assessment.complete:
        status = 'partial'
    if missing and status in {'complete', 'unknown', 'conditional'}:
        status = 'partial'
    assessment = Assessment(status, series.assessment.findings,
        expected=tuple(d.isoformat() for d in ends),
        observed=tuple(r.end.isoformat() for r in results if not r.missing),
        qualifications=series.assessment.qualifications)
    converted = TimeSeries(coordinates, tuple(ends), tuple(r.value for r in results),
        series.unit, target.value, kind, (*series.lineage, fingerprint(series), conversion),
        assessment, series.source_uses)
    return converted, tuple(results)
