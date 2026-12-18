"""Reconcile serialized periods to original observations without using the rollup code."""

from calendar import monthrange
from datetime import date
from decimal import Decimal, localcontext
from functools import lru_cache


@lru_cache(maxsize=4096)
def _months(end, width):
    return tuple(date(end.year, month, monthrange(end.year, month)[1])
                 for month in range(end.month-width+1, end.month+1))


def _total(facts, months):
    values = tuple(facts.get(day) for day in months)
    if None in values:
        return None
    with localcontext() as ctx:
        digits = max(v.adjusted() for v in values) - min(v.as_tuple().exponent for v in values)
        ctx.prec = max(28, digits + 4)
        return sum(values, Decimal(0))


def expected(matrix, metric, territory, role, axis):
    """Use source identities and complete civil intervals, independently of the sheet rule."""
    facts = matrix.facts(metric, territory)
    if not facts:
        return (None,) * len(axis)
    additive = '.issued.' in metric or metric in {
        'project_finance.revealed_escrow_accounts_count', 'project_finance.revealed_escrow_amount_mln_rub'}
    if role == 'monthly' or not additive:
        return tuple(facts.get(day) for day in axis)
    width = {'quarterly': 3, 'annual': 12}[role]
    return tuple(_total(facts, _months(day, width)) for day in axis)


def check_plan(matrix, role):
    months = matrix.axes['monthly']
    width = {'monthly': 1, 'quarterly': 3, 'annual': 12}[role]
    if (not months or months[0] != date(2019, 12, 31)
            or any(d.day != monthrange(d.year, d.month)[1] for d in months)
            or any((b.year-a.year)*12 + b.month-a.month != 1 for a, b in zip(months, months[1:]))
            or matrix.axes[role] != tuple(d for d in months if d.month % width == 0)):
        raise ValueError('Unexpected regional calendar.')
    for spec in matrix.plans[role]:
        metric = spec.metric_id
        if metric.startswith('industrial_production.'):
            allowed = {'monthly': {'mom', 'yoy'}, 'quarterly': set(), 'annual': {'ytd'}}
            if metric.split('.')[-1] not in allowed[role]:
                raise ValueError('Unexpected industrial comparison for this frequency.')
