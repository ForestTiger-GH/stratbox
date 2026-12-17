"""Regional CBR histories. Bind by publication and named measure before reading any values."""

from __future__ import annotations

import csv
from datetime import date
from decimal import Decimal, InvalidOperation
from functools import lru_cache
from io import BytesIO, StringIO
from itertools import groupby
import json
import re

from stratbox.core.formats.spreadsheets.cells import WorkbookSheetSelector, read_workbook_cells_stream
from stratbox.domains.cbr.methods.interpretation.statistics import _direct_period, _units
from stratbox.domains.cbr.methods.tables.corporate_lending.observations import normalize_text
from stratbox.shared.identity import ByteIdentity
from stratbox.shared.time.reporting_dates import month_end, reporting_date

from .catalog import CORP, sheets_for
from .finance_industry import INDUSTRY, extract_industry


def _bindings():
    """Only direct measures. Subtractions and accumulations follow revision selection."""
    result = {}
    for spec in sheets_for():
        metric = spec.metric_id
        if not metric.startswith(('credit.', 'mortgage.', 'funding.')) or '_ytd.' in metric:
            continue
        if len(spec.targets) != 1:
            continue
        target, = spec.targets
        measure, currency = metric.split('.')[-2:]
        if metric.startswith('funding.'):
            measure = 'balance'
        result.setdefault(target, {})[measure, currency] = metric
    return result


_BINDINGS = _bindings()
TARGETS = frozenset(_BINDINGS)
_CURRENCY = {
    'итого': 'total', 'врублях': 'rub', 'винвалюте': 'source_fx',
    'ввалюте': 'source_fx', 'виностраннойвалюте': 'source_fx',
}
_PREFIXES = {
    CORP + 'sme_debt_subj_f': 'мсп', CORP + 'sme_new_loans_subj_f': 'мсп',
    CORP + 'sme_debt_subj_i': 'ип', CORP + 'sme_new_loans_subj_i': 'ип',
}
_MISSING = {
    'dash': 'suppressed', 'withheld': 'suppressed', 'missing': 'unavailable',
    'blank': 'unavailable', 'not_applicable': 'not_applicable', 'unparsed': 'parse_error',
}


def _split_mortgage(target, title):
    key = re.sub(r'[\s.*]+', '', normalize_text(title).lower())
    return (any(metric.startswith('mortgage.') for metric in _BINDINGS[target].values())
            and any(key.endswith(token) for token, scope in _CURRENCY.items() if scope != 'total'))


class _NoMortgageTotals(ValueError):
    pass


@lru_cache(maxsize=256)
def _metric(target, title):
    """The unsuffixed overdue tab is the published total in Mortgage 02_05/14/18."""
    key = re.sub(r'[\s.*]+', '', normalize_text(title).lower())
    prefix = _PREFIXES.get(target)
    if prefix:
        key = key.removeprefix(prefix)
    bindings = _BINDINGS[target]
    if ('debt', 'total') in bindings:
        measure = 'debt'
        for part, candidate in (
            ('втчпросроченная', 'overdue'), ('втчпросроч', 'overdue'), ('втчпроср', 'overdue'),
            ('поприобрправам', 'claims'), ('сучетомприобрправ', 'debt_with_claims'),
        ):
            if key.startswith(part):
                measure, key = candidate, key[len(part):]
                if not key and candidate == 'overdue' and target.startswith('cbr.household_lending.'):
                    key = 'итого'
                break
    else:
        measure = next(iter(bindings))[0]
    # The catalog has no currency-split mortgage keys. No RUB or FX values can
    # serve as a substitute for an absent total, even for the secondary measures.
    return bindings.get((measure, _CURRENCY.get(key)))


def _flow(metric):
    return '.issued.' in metric or '.count.' in metric


def _unit(metric):
    return ('count', 1) if '.count.' in metric else ('RUB', 1_000_000)


def _axis(value, flow):
    """Return display month and actual observation day. A flow belongs to its own month."""
    if isinstance(value, str):
        text = normalize_text(value).lower().rstrip('*').strip()
        text = text.removeprefix('за ') if flow else re.sub(r'^(?:по состоянию )?на ', '', text)
        text = re.sub(r'(?<=\d)\s*г(?:ода|\.)?$', '', text)
        match = re.fullmatch(r'(\d{4})-(\d{2})|(\d{1,2})[./](\d{4})', text)
        if flow and match:
            start = date(int(match[1] or match[4]), int(match[2] or match[3]), 1)
            return month_end(start), start
        value = text
    period = _direct_period(value)
    if period is None:
        return None
    if flow:
        start = period.start or period.as_of
        return month_end(start), start
    if not period.as_of:
        return None
    day = period.as_of
    return reporting_date(day, 'next_month_start' if day.day == 1 else 'month_end'), day


def _in_range(month, metric, sink):
    lower = sink.months[0]
    if _flow(metric):
        lower = lower.replace(month=1, day=1)
    return lower <= month <= sink.months[-1]


def _value(value, count, status=None):
    if status in _MISSING:
        if value not in (None, ''):
            raise ValueError('CBR missing observation carries a number.')
        return None, _MISSING[status]
    if status not in (None, 'reported'):
        raise ValueError('Unknown CBR numeric status.')
    raw = '' if value is None else str(value)
    clean = re.sub(r'\s+', '', raw).rstrip('*').lower()
    if clean in ('-', '–', '—', 'х', 'x'):
        return None, 'suppressed'
    if clean in ('', '...', '…', 'н/д', 'н.д.', 'н.д'):
        return None, 'unavailable' if not status else 'parse_error'
    try:
        number = Decimal(clean.replace(',', '.'))
    except InvalidOperation:
        return None, 'parse_error'
    if not number.is_finite() or (count and (number < 0 or number != number.to_integral_value())):
        return None, 'parse_error'
    return number, 'observed'


def _territory_roles(labels):
    """Disambiguate the two oblasts only if this table shows their explicit breakdown."""
    roles = {}
    forms = {label: normalize_text(label).casefold().rstrip(' *:') for label in labels}
    for province, districts in (('архангельская область', (r'ненецк|\bнао\b',)),
                                 ('тюменская область', ('ханты|хмао', 'ямало|янао'))):
        exclusive = [label for label, text in forms.items()
                     if text.startswith(province) and 'без' in text
                     and all(re.search(part, text) for part in districts)]
        for label in exclusive:
            roles[label] = 'exclusive'
        children = [label for label, text in forms.items() if not text.startswith(province)
                    and any(re.search(part, text) for part in districts)]
        if exclusive or all(any(re.search(part, forms[k]) and 'в том числе' in forms[k]
                                for k in children) for part in districts):
            for label, text in forms.items():
                if text == province:
                    roles[label] = 'inclusive'
            for label in children:
                if forms[label].startswith('в том числе'):
                    roles[label] = 'included_autonomous_area'
    if forms and next(iter(forms.values())) == 'итого':
        roles[next(iter(forms))] = 'rf_total'
    return roles


def _publish(sink, metric, rows):
    """The same row semantics apply to worksheet and persisted record coordinates."""
    roles = _territory_roles(rows)
    count = '.count.' in metric
    for label, cells in rows.items():
        sink.checkpoint()
        for (month, day), coordinate, value, status, raw in cells:
            row_id = sink.row(label, role=roles.get(label, ''), as_of=day)
            if row_id:
                number, state = _value(value, count, status)
                sink.emit(metric, row_id, month, number, coordinate=coordinate, source_date=day,
                          status=state, raw='' if raw is None else str(raw))


def _read_sheet(sheet, metric, sink):
    from openpyxl.utils import get_column_letter

    axis = {}
    rows = {}
    headers = []
    flow = _flow(metric)
    for index, physical in groupby(sheet.cells, key=lambda cell: cell.row):
        row = {cell.column: cell for cell in physical}
        if not axis:
            if index > 8:
                break
            headers.extend(c.value for c in row.values() if isinstance(c.value, str))
            axis = {col: period for col, cell in row.items()
                    if col > 1 and (period := _axis(cell.value, flow))}
            if not axis:
                continue
            if len({month for month, _ in axis.values()}) != len(axis):
                raise ValueError(f'Duplicate CBR month on {sheet.name}.')
            units = _units(' '.join(headers))
            if units and units != {_unit(metric)}:
                raise ValueError(f'Unexpected CBR unit or scale on {sheet.name}.')
            axis = {col: point for col, point in axis.items() if _in_range(point[0], metric, sink)}
            if not axis:
                return
            continue
        if 1 not in row or not isinstance(row[1].value, str) or not any(col in row for col in axis):
            continue
        label = normalize_text(row[1].value)
        if not label or label.casefold().strip(': ') in ('в том числе', 'из них'):
            continue
        cells = rows.setdefault(label, [])
        for col, point in axis.items():
            value = row[col].value if col in row else None
            coord = f'{sheet.name}!{get_column_letter(col)}{index}'
            cells.append((point, coord, value, None, value))
    if not axis or not rows:
        raise ValueError(f'No CBR regional time series on {sheet.name}.')
    _publish(sink, metric, rows)


def _original(source, sink):
    # Admit the package, but materialize only the selected total mortgage tabs.
    def selected(names):
        matches = tuple(name for name in names if _metric(source.target, name))
        if not matches:
            if any(_split_mortgage(source.target, name) for name in names):
                raise _NoMortgageTotals
            raise ValueError('No matching CBR regional measure.')
        return matches

    selector = WorkbookSheetSelector('regional_finance', lambda names: selected(names)[0],
                                     lambda first, names: selected(names))
    data = source.data()
    book = read_workbook_cells_stream(BytesIO(data), ByteIdentity.of(data),
                                      selector=selector, checkpoint=sink.checkpoint)
    found = set()
    for sheet in book.sheets:
        metric = _metric(source.target, sheet.name)
        if metric in found:
            raise ValueError(f'Ambiguous CBR worksheet for {metric}.')
        found.add(metric)
        _read_sheet(sheet, metric, sink)
    return found


def _records(source):
    reader = csv.reader(StringIO(source.data().decode('utf-8-sig'), newline=''), strict=True)
    header = next(reader, [])
    required = {'dimensions', 'period', 'period_kind', 'value', 'value_status',
                'unit', 'scale', 'evidence_ref'}
    if source.target in INDUSTRY:
        required.update(('metric', 'subject', 'subject_namespace', 'subject_label', 'perimeter',
                         'reporting_date', 'reference_period', 'measure_kind'))
    if not required.issubset(header) or len(set(header)) != len(header):
        raise ValueError('Expected CBR source-observations.v1.')
    for values in reader:
        row = dict(zip(header, values, strict=True))
        try:
            dimensions = dict(json.loads(row['dimensions']))
        except (TypeError, ValueError):
            raise ValueError('Invalid CBR record dimensions.') from None
        if dimensions.get('source_series', source.target) != source.target:
            raise ValueError('CBR record belongs to a different source series.')
        yield row, dimensions


def _record_period(row, metric):
    if row['period_kind'] == 'as_of':
        day = date.fromisoformat(row['period'])
        return _axis(day, _flow(metric))
    if row['period_kind'] == 'interval' and _flow(metric):
        start, end = (date.fromisoformat(day) for day in json.loads(row['period']))
        if start.day == 1 and month_end(start) == end:
            return end, start
    raise ValueError('Unexpected CBR measurement interval.')


def _history(source, sink):
    grouped = {}
    split = False
    for row, dimensions in _records(source):
        name = dimensions.get('source_sheet', '')
        metric = _metric(source.target, name)
        if not metric:
            split = split or _split_mortgage(source.target, name)
            continue
        rows = grouped.setdefault(metric, {})
        point = _record_period(row, metric)
        if not _in_range(point[0], metric, sink):
            continue
        label = dimensions.get('source_hierarchy', '').rsplit(' / ', 1)[-1]
        coordinate = row['evidence_ref']
        unit, scale = _unit(metric)
        if (not label or not coordinate or row['unit'] != unit or row['scale'] == ''
                or Decimal(row['scale']) != scale):
            raise ValueError('Unqualified regional CBR record.')
        rows.setdefault(label, []).append((point, coordinate, row['value'], row['value_status'],
                                           row.get('raw_token', row['value'])))
    if not grouped and split:
        raise _NoMortgageTotals
    for metric, rows in grouped.items():
        _publish(sink, metric, rows)
    return set(grouped)


def extract(source, sink):
    """Project one registered original or its native records into month-end observations."""
    if source.target not in TARGETS:
        raise ValueError('Unsupported regional CBR finance source.')
    try:
        if source.target in INDUSTRY:
            records = _records(source) if source.role == 'records' else None
            extract_industry(source, sink, records)
            return
        found = _history(source, sink) if source.role == 'records' else _original(source, sink)
    except InvalidOperation:
        raise ValueError('Invalid decimal in CBR regional records.') from None
    except _NoMortgageTotals:
        sink.warn(f'{source.target}: no published totals. Currency-specific mortgage series excluded.')
        return
    if not found:
        raise ValueError('No matching CBR regional measure.')
    missing = sorted(set(_BINDINGS[source.target].values()) - found)
    if missing:
        sink.warn('Missing CBR worksheet measures: ' + ', '.join(missing))
