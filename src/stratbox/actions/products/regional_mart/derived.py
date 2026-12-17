"""Compute regional differences and complete year-to-date flows after revision selection."""

from calendar import monthrange
from datetime import date
from decimal import Decimal
from functools import lru_cache


_MORTGAGE_MEASURES = ('debt', 'overdue', 'claims', 'debt_with_claims', 'count', 'issued')


@lru_cache(maxsize=240)
def _year(year):
    return tuple(date(year, month, monthrange(year, month)[1]) for month in range(1, 13))


def _plan(sheets):
    """The selected profile determines whether count YTD and its operands are available."""
    units = {sheet.metric_id: sheet.unit for sheet in sheets}
    differences, accumulations = [], []
    for measure in _MORTGAGE_MEASURES:
        keys = tuple(f'mortgage.{group}.{measure}.total' for group in ('non_ddu', 'all', 'ddu'))
        if all(key in units for key in keys):
            differences.append(keys)
    for result in units:
        if result.startswith(('credit.', 'mortgage.')) and (
                '.issued_ytd.' in result or '.count_ytd.' in result):
            source = result.replace('_ytd.', '.')
            if source in units:
                accumulations.append((result, source))
    for keys in (*differences, *accumulations):
        if len({units[key] for key in keys}) != 1:
            raise ValueError(f'Inconsistent units for regional calculation {keys[0]}.')
    return differences, accumulations


def _subtract(matrix, row, months, result, all_loans, ddu):
    total = matrix.facts(all_loans, row)
    if not total:
        return
    component = matrix.facts(ddu, row)
    if not component:
        return
    # Hidden months before the December opening point are operands for flow totals.
    first, last = months[0], months[-1]
    if '.issued.' in result or '.count.' in result:
        first = _year(first.year)[0]
    for day in sorted(total.keys() & component.keys()):
        if not (first <= day <= last) or day != _year(day.year)[day.month - 1]:
            continue
        left, right = total[day], component[day]
        if left is None or right is None:
            continue
        value = left - right
        if value < 0 or right < 0:
            matrix.warn(f'Несопоставимые значения ипотеки и ДДУ, {row}, {day}, {result}.')
            value = None
        matrix.calculate(result, row, day, value, method='all_minus_ddu',
                         inputs=((all_loans, day), (ddu, day)))


def _accumulate(matrix, row, months, result, source):
    observations = matrix.facts(source, row)
    if not observations:
        return
    for year in range(months[0].year, months[-1].year + 1):
        inputs = []
        total = Decimal(0)
        for day in _year(year):
            value = observations.get(day)
            if day > months[-1] or value is None:
                # A missing month blocks this year's remaining columns, including December.
                break
            inputs.append((source, day))
            if value < 0:
                matrix.warn(f'Отрицательные выдачи, {row}, {day}, {source}.')
                matrix.calculate(result, row, day, None, method='sum_from_january', inputs=tuple(inputs))
                break
            total += value
            if day >= months[0]:
                matrix.calculate(result, row, day, total, method='sum_from_january', inputs=tuple(inputs))


def derive(matrix):
    """Enforce identical territory, perimeter, currency, unit and actual month for each operand."""
    months = matrix.axes['monthly']
    if not months:
        return
    differences, accumulations = _plan(matrix.sheets)
    for territory in matrix.territories:
        matrix.checkpoint()
        for rule in differences:
            _subtract(matrix, territory.row_id, months, *rule)
        for rule in accumulations:
            _accumulate(matrix, territory.row_id, months, *rule)
