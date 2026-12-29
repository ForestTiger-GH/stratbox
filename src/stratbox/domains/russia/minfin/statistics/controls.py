"""Factual period checks. Never replace a signed balance with a recomputation."""
from decimal import Decimal, localcontext


HEADLINES = ('budget.revenue', 'budget.expenditure', 'budget.balance')


def balance(revenue, expenditure, reported, *, steps=None):
    """Classify a linear identity in native billion RUB, with optional rounding facts."""
    if None in (revenue, expenditure, reported):
        return 'not_testable', None
    with localcontext() as ctx:
        ctx.prec = max(64, max(Decimal(v).adjusted() for v in (revenue, expenditure, reported))
                       - min(Decimal(v).as_tuple().exponent for v in (revenue, expenditure, reported)) + 4)
        delta = reported - (revenue - expenditure)
        if not delta:
            return 'exact', delta
        if steps is None or len(steps) != 3 or any(step is None or step <= 0 for step in steps):
            return 'precision_unknown', delta
        return ('rounding_compatible' if abs(delta) <= sum(steps) / 2 else 'inconsistent'), delta


def checks(dataset):
    periods = {}
    for row in dataset.rows:
        periods.setdefault(row['period_id'], {})[row['metric']] = row
    if dataset.source_id == 'minfin.nwf.flows':
        previous = None
        for period, group in sorted(periods.items()):
            opening = group.get('nwf.opening', {}).get('value')
            closing = group.get('nwf.total', {}).get('value')
            index = int(period[:4]) * 12 + int(period[-2:])
            if previous and index == previous[0] + 1 and previous[1] is not None and opening is not None:
                delta = opening - previous[1]
                yield period, 'fund_continuity', 'inconsistent' if delta else 'exact', delta
            previous = index, closing
    else:
        for period, group in sorted(periods.items()):
            values = tuple(group.get(metric, {}).get('value') for metric in HEADLINES)
            # These annexes publish headline values to tenths of a billion.
            # Compare the native cache separately from its displayed rounding.
            step = Decimal('0.1')
            yield period, 'budget_native', *balance(*values, steps=(step,) * 3)
            if None not in values:
                with localcontext() as ctx:
                    ctx.prec = max(64, max(v.adjusted() for v in values) + 4)
                    shown = tuple(v.quantize(step) for v in values)
                yield period, 'budget_display', *balance(*shown, steps=(step,) * 3)


def compare_frequencies(left, right):
    """Compare only co-terminal reported headlines of one fiscal perimeter."""
    def index(dataset):
        return {(row['metric'], row['perimeter'], row['period_start'], row['period_end']): row['value']
                for row in dataset.rows if row['metric'] in HEADLINES
                and row['value_status'] == 'reported' and row['value_basis'] in {'ytd', 'annual'}}
    first, second = index(left), index(right)
    return tuple((key, first[key], second[key]) for key in sorted(first.keys() & second.keys())
                 if first[key] != second[key])
