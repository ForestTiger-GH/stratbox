"""Canonical month, quarter and year coordinates for forecasts."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import date
import re
from typing import Literal

from stratbox.shared.errors import StratboxValueError
from stratbox.shared.time.periods import PeriodSpec, period_spec_points

Frequency = Literal['Y', 'Q', 'M']
_FREQUENCIES = {'Y': 12, 'Q': 3, 'M': 1}


@dataclass(frozen=True, order=True, slots=True)
class ForecastPeriod:
    start: date
    frequency: Frequency

    def __post_init__(self) -> None:
        if (type(self.start) is not date or self.frequency not in _FREQUENCIES
                or not period_spec_points(PeriodSpec(self.frequency), self.start, self.start)):
            raise StratboxValueError('forecast.period_invalid')

    @property
    def end(self) -> date:
        end_month = self.start.month + _FREQUENCIES[self.frequency] - 1
        boundary = date(self.start.year, end_month, 1)
        return period_spec_points(PeriodSpec(self.frequency, 'end'), boundary,
                                  date(self.start.year, 12, 31))[0]

    @property
    def label(self) -> str:
        year = f'{self.start.year:04d}'
        if self.frequency == 'Y':
            return year
        if self.frequency == 'Q':
            return f'{year}-Q{(self.start.month - 1) // 3 + 1}'
        return f'{year}-{self.start.month:02d}'

    def shift(self, steps: int) -> ForecastPeriod:
        month = self.start.year * 12 + self.start.month - 1 + steps * _FREQUENCIES[self.frequency]
        year, month = divmod(month, 12)
        if not 1 <= year <= 9999:
            raise StratboxValueError('forecast.period_invalid')
        return ForecastPeriod(date(year, month + 1, 1), self.frequency)


def parse_period(label: str) -> ForecastPeriod:
    match = re.fullmatch(r'([0-9]{4})(?:-(?:Q([1-4])|(0[1-9]|1[0-2])))?', label.strip(), re.IGNORECASE)
    if match is None or match[1] == '0000':
        raise StratboxValueError('forecast.period_invalid')
    year = int(match[1])
    if match[2]:
        return ForecastPeriod(date(year, (int(match[2]) - 1) * 3 + 1, 1), 'Q')
    if match[3]:
        return ForecastPeriod(date(year, int(match[3]), 1), 'M')
    return ForecastPeriod(date(year, 1, 1), 'Y')


def subperiods(period: ForecastPeriod, frequency: Frequency) -> tuple[ForecastPeriod, ...]:
    if frequency not in _FREQUENCIES or _FREQUENCIES[frequency] >= _FREQUENCIES[period.frequency]:
        raise StratboxValueError('forecast.period_invalid')
    return tuple(ForecastPeriod(start, frequency) for start in period_spec_points(
        PeriodSpec(frequency), period.start, period.end))


def tiles(period: ForecastPeriod, components: tuple[ForecastPeriod, ...]) -> bool:
    """Accept only a complete disjoint partition, with mixed finer frequencies allowed."""
    month = period.start.month
    for item in sorted(components):
        if (item.start.year != period.start.year or item.start.month != month
                or _FREQUENCIES[item.frequency] >= _FREQUENCIES[period.frequency]):
            return False
        month += _FREQUENCIES[item.frequency]
    return month == period.end.month + 1
