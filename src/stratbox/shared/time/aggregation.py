"""Calendar rollups for one homogeneous series, using actual closed period ends."""
from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from datetime import date, timedelta
from decimal import Decimal, localcontext
from enum import Enum
from functools import lru_cache

from stratbox.shared.time.periods import period_points


class Frequency(str, Enum):
    MONTHLY = 'monthly'
    QUARTERLY = 'quarterly'
    ANNUAL = 'annual'

    @property
    def months(self) -> int:
        return {Frequency.MONTHLY: 1, Frequency.QUARTERLY: 3, Frequency.ANNUAL: 12}[self]

    @property
    def code(self):
        return {Frequency.MONTHLY: 'M', Frequency.QUARTERLY: 'Q', Frequency.ANNUAL: 'Y'}[self]


class PeriodRule(str, Enum):
    SUM = 'sum'                       # non-overlapping flows
    END = 'end'                       # observed closing stock or point-in-time rate
    DIRECT = 'direct'                 # observation at its native frequency
    RATIO = 'ratio'                   # comparison interval must be identical
    YEAR_TO_DATE = 'year_to_date'     # December's full-year comparison
    DIFFERENCE = 'difference'         # comparable additive totals reset each January


@dataclass(frozen=True)
class PeriodValue:
    """Operand dates are in calculation order, including any unavailable ones."""
    __semantic_type_id__ = 'data.period_value'
    start: date
    end: date
    value: Decimal | None
    inputs: tuple[date, ...]
    missing: tuple[date, ...]


@lru_cache(maxsize=8192)
def _window(end: date, frequency: Frequency, source: Frequency, rule: PeriodRule):
    if (frequency.months < source.months or end.month % frequency.months
            or end not in period_points(frequency.code, end, end, anchor='end')):
        raise ValueError('A closed calendar end and equal or finer source frequency are required.')
    start = end.replace(month=end.month - frequency.months + 1, day=1)
    if rule in (PeriodRule.DIRECT, PeriodRule.RATIO) and source != frequency:
        raise ValueError('A direct value or index needs a matching interval.')
    if rule == PeriodRule.YEAR_TO_DATE and frequency != Frequency.ANNUAL:
        raise ValueError('Only a full calendar year can use a year-to-date comparison.')
    if rule == PeriodRule.SUM:
        dates = tuple(period_points(source.code, start, end, anchor='end'))
    elif rule == PeriodRule.DIFFERENCE and start.month != 1:
        dates = (end, start - timedelta(days=1))
    else:
        dates = (end,)
    return start, dates


def _combine(numbers, difference):
    # Decimal's ambient precision can vary between notebook sessions. Account
    # for the whole aligned mantissa and at most twelve operands.
    places = max(n.adjusted() for n in numbers) - min(n.as_tuple().exponent for n in numbers)
    if places > 100_000:
        raise ValueError('The aligned precision exceeds the period calculation limit.')
    with localcontext() as ctx:
        ctx.prec = max(places + 4, 28)
        if difference:
            return numbers[0] - numbers[1]
        return sum(numbers, Decimal(0))


def aggregate_period(values: Mapping[date, Decimal | None], *, end: date,
                     frequency: Frequency, rule: PeriodRule,
                     source_frequency: Frequency = Frequency.MONTHLY) -> PeriodValue:
    """Project one period. The caller selects comparable revisions and coordinates first.

    Only required endpoints are looked up. Missing values never stand for zero,
    and a missing closing stock cannot be replaced by an earlier observation.
    """
    if type(end) is not date or not isinstance(rule, PeriodRule) or not (
            isinstance(frequency, Frequency) and isinstance(source_frequency, Frequency)):
        raise TypeError('Expected a date, Frequency and PeriodRule.')
    start, dates = _window(end, frequency, source_frequency, rule)
    numbers, missing = [], []
    for day in dates:
        number = values.get(day)
        if number is None:
            missing.append(day)
            continue
        if type(number) is int:
            number = Decimal(number)
        if not isinstance(number, Decimal) or not number.is_finite():
            raise ValueError('Period observations must be finite decimals, integers or missing.')
        numbers.append(number)
    value = None
    if not missing:
        value = numbers[0] if len(numbers) == 1 else _combine(numbers, rule == PeriodRule.DIFFERENCE)
    return PeriodValue(start, end, value, dates, tuple(missing))
