"""Reviewed measurement and territory qualifications of rolling regional workbooks."""
from collections import Counter
from datetime import date
from decimal import localcontext

from stratbox.domains.russia.cbr.common.regional_finance import territory
from stratbox.domains.russia.cbr.methods.interpretation.measurement import MILLION_RUBLES
from stratbox.shared.time.aggregation import Frequency, PeriodRule, aggregate_period


def document(sink, metric, header):
    sink.qualify(kind='financial_header', metric=metric, sheet=header.sheet, header=header.text,
                 unit=MILLION_RUBLES[0], scale=MILLION_RUBLES[1], basis=header.basis,
                 frequency='monthly', reset=header.reset, proof=header.proof, revision=header.revision)


def qualified_row(sink, metric, label, notes, cells):
    rule = territory(sink.source.target, label, notes)
    if not rule:
        return None
    name, qualified_role, changed = rule
    first = min(point[1] for point, *_ in cells)
    if first < date(2020, 1, 1):
        return None
    sink.qualify(kind='territory_footnote', metric=metric, label=label, marker='*' if changed else '',
                 role=qualified_role, resolved_name=name, change_date=changed or None, notes=notes,
                 source_coordinate=cells[0][1], first_date=first.isoformat())
    return name, qualified_role


def differences(cells, read):
    """Derive a month only from comparable nonnegative year-to-date observations."""
    values, records = {}, {}
    for (month, day), coordinate, value, status, raw in cells:
        if month in values:
            raise ValueError(f'Duplicate cumulative observation at {coordinate}.')
        number, state = read(value, status)
        if number is not None and number < 0:
            number, state = None, 'parse_error'
        values[month] = number
        records[month] = day, coordinate, state, raw
    for month, (day, coordinate, state, raw) in records.items():
        result = aggregate_period(values, end=month, frequency=Frequency.MONTHLY, rule=PeriodRule.DIFFERENCE)
        if result.value is not None:
            state = 'calculated'
        elif state == 'observed':
            state = 'unavailable'
        if len(result.inputs) == 2:
            previous = result.inputs[1]
            coordinate += ' - ' + (records[previous][1] if previous in records else f'missing({previous})')
        yield (month, day), coordinate, result.value, state, raw


class CurrencyCheck:
    """Retain the publisher totals and report the distribution of signed rounding residuals."""

    def __init__(self):
        self.groups = {}
        self.counts = Counter()

    def observe(self, metric, row, month, number):
        if number is None:
            return
        measure, currency = metric.rsplit('.', 1)
        key = measure, row, month
        values = self.groups.setdefault(key, {})
        values[currency] = number
        if values.keys() == {'total', 'rub', 'source_fx'}:
            with localcontext() as ctx:
                ctx.prec = max(28, 3 + max(v.adjusted() for v in values.values())
                               - min(v.as_tuple().exponent for v in values.values()))
                delta = values['total'] - values['rub'] - values['source_fx']
                self.counts[str(delta)] += 1
            del self.groups[key]

    def report(self, sink):
        if self.counts:
            sink.qualify(kind='currency_reconciliation', difference='total - rub - source_fx',
                         unit=MILLION_RUBLES[0], scale=MILLION_RUBLES[1], checked=sum(self.counts.values()),
                         residuals=dict(self.counts))
