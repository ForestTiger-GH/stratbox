"""Reviewed measurement and territory qualifications of rolling regional workbooks."""
from collections import Counter
from datetime import date
from decimal import localcontext
from functools import lru_cache
import re

from stratbox.domains.cbr.common.regional_finance import FUNDING, YEAR_START
from stratbox.domains.cbr.methods.interpretation.statistics import _units
from stratbox.domains.cbr.methods.tables.corporate_lending.observations import normalize_text
from stratbox.shared.time.aggregation import Frequency, PeriodRule, aggregate_period


UNIT = ('RUB', 1_000_000)

_CUMULATIVE = re.compile(r'нарастающ|накоплен|накопительн|с начала|с января|\bytd\b|cumulativ')
_OTHER_BASIS = re.compile(
    r'\b(?:квартал\w*|полугоди\w*|с начала (?:месяца|квартала)|с момента|прирост\w*|'
    r'темп\w* роста|среднемесяч\w*|среднегод\w*|начислен\w* процентов)\b')
_INCOMPATIBLE_UNIT = re.compile(r'\b(?:шт|штук\w*|количество|кол-во|млрд|трлн|тыс|тысяч\w*)\b|₽')


def measurement(sheet, header, flow):
    """Admit one amount basis before assigning numbers to calendar months."""
    text = normalize_text(header).lower()
    if _units(text) != {UNIT} or _INCOMPATIBLE_UNIT.search(text):
        raise ValueError(f'Unexpected CBR unit or scale on {sheet}: {header[:320]}')
    annual = bool(YEAR_START.search(text))
    if (_OTHER_BASIS.search(text) or _CUMULATIVE.search(text) and not (flow and annual)
            or annual and re.search(r'\bза (?:отчетный )?месяц\b|ежемесяч|помесяч', text)
            or flow and re.search(r'задолженност|остат(?:ок|к)|на конец|по состоянию', text)):
        raise ValueError(f'Incompatible CBR period basis on {sheet}: {header[:320]}')
    return 'year_to_date' if annual else 'monthly_flow' if flow else 'closing_stock'


def document(sink, metric, sheet, header, basis):
    sink.qualify(kind='financial_header', metric=metric, sheet=sheet, header=header,
                 unit=UNIT[0], scale=UNIT[1], basis=basis, frequency='monthly',
                 reset='01-01' if basis == 'year_to_date' else None)


# These five layouts include starred district aggregates. The changes to their
# composition predate the first eligible stock in the standard comparison.
_STARRED = FUNDING - {'cbr.funding.dep_ind_no_escrow', 'cbr.funding.escrow_accounts'}
_DISTRICTS = {
    'ЮЖНЫЙ ФЕДЕРАЛЬНЫЙ ОКРУГ*': '01.08.2016',
    'СИБИРСКИЙ ФЕДЕРАЛЬНЫЙ ОКРУГ*': '01.12.2018',
    'ДАЛЬНЕВОСТОЧНЫЙ ФЕДЕРАЛЬНЫЙ ОКРУГ*': '01.12.2018',
    'КРЫМСКИЙ ФЕДЕРАЛЬНЫЙ ОКРУГ*': '01.08.2016',
}


@lru_cache(maxsize=256)
def territory(target, label, notes):
    """Restrict short forms to the documented source columns and survey history."""
    if target in FUNDING and label == 'ЗА ПРЕДЕЛАМИ РФ':
        return 'За рубежом', 'legacy', ''
    if target not in _STARRED or label not in _DISTRICTS:
        return None
    changed = _DISTRICTS[label]
    if notes and (not any(changed in note for note in notes)
                  or any(not note.casefold().startswith(('начиная с 01.04.2014', 'начиная с 01.08.2016',
                                                        'начиная с 01.12.2018', 'начиная с 01.05.2019'))
                         for note in notes)):
        return None
    return label[:-1], 'legacy' if label.startswith('КРЫМСКИЙ') else 'federal_district', changed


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
                         unit=UNIT[0], scale=UNIT[1], checked=sum(self.counts.values()),
                         residuals=dict(self.counts))
