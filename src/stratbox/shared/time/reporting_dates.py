"""Translate explicitly qualified source dates to reporting axes."""

from calendar import monthrange
from datetime import date, timedelta
from typing import Literal

from stratbox.shared.time.periods import period_points

DateBasis = Literal['month_end', 'next_month_start', 'same_month_tenth', 'snapshot']


def month_end(value: date) -> date:
    return value.replace(day=monthrange(value.year, value.month)[1])


def reporting_date(value: date, basis: DateBasis) -> date:
    if basis == 'snapshot':
        return value
    if basis == 'month_end' and value == month_end(value):
        return value
    if basis == 'next_month_start' and value.day == 1 and value > date.min:
        return value - timedelta(days=1)
    if basis == 'same_month_tenth' and value.day == 10:
        return month_end(value)
    raise ValueError(f'Source date {value.isoformat()} is incompatible with {basis!r}.')


def reporting_axes(lower: date, upper: date) -> dict[str, tuple[date, ...]]:
    monthly = tuple(period_points('M', lower, upper, anchor='end'))
    return {
        'monthly': monthly,
        'quarterly': tuple(value for value in monthly if value.month % 3 == 0),
        'annual': tuple(value for value in monthly if value.month == 12),
    }
