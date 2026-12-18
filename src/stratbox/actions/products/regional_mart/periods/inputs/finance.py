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
from stratbox.domains.cbr.common.regional_finance import territory_note
from stratbox.domains.cbr.methods.interpretation.measurement import (
    FinancialMeasurement, MeasurementError, parse_header, parse_period, qualify_measurement,
)
from stratbox.domains.cbr.methods.tables.corporate_lending.observations import normalize_text
from stratbox.domains.cbr.series.regional_finance import FINANCIAL_TABLES
from stratbox.shared.data.observations import PeriodRef
from stratbox.shared.identity import ByteIdentity
from stratbox.shared.time.reporting_dates import reporting_date

from ..catalog import CORP, sheets_for
from ..evidence import UnsupportedLayout
from .finance_industry import INDUSTRY, extract_industry
from .finance_rules import CurrencyCheck, differences, document, qualified_row


def _bindings():
    """Only active lending and funding series enter the regional input plan."""
    result = {}
    for spec in sheets_for():
        metric = spec.metric_id
        if not metric.startswith(('credit.', 'funding.')):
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


@lru_cache(maxsize=256)
def _metric(target, title):
    """The unsuffixed household overdue tab represents all currencies."""
    key = re.sub(r'[\s.*]+', '', normalize_text(title).lower())
    prefix = _PREFIXES.get(target)
    if prefix:
        key = key.removeprefix(prefix)
    bindings = _BINDINGS[target]
    if ('debt', 'total') in bindings:
        measure = 'debt'
        for part, candidate in (
            ('втчпросроченная', 'overdue'), ('втчпросроч', 'overdue'), ('втчпроср', 'overdue'),
        ):
            if key.startswith(part):
                measure, key = candidate, key[len(part):]
                if not key and candidate == 'overdue' and target.startswith('cbr.household_lending.'):
                    key = 'итого'
                break
    else:
        measure = next(iter(bindings))[0]
    return bindings.get((measure, _CURRENCY.get(key)))


def _flow(metric):
    return '.issued.' in metric


def _axis(measurement: FinancialMeasurement):
    """Project accepted publisher dates onto this product's month-end calendar."""
    if measurement.kind == 'flow':
        return measurement.end, measurement.end.replace(day=1)
    day = measurement.end
    return reporting_date(day, 'next_month_start' if day.day == 1 else 'month_end'), day


def _in_range(month, metric, sink):
    lower = sink.months[0]
    if _flow(metric):
        lower = lower.replace(month=1, day=1)
    return lower <= month <= sink.months[-1]


def _value(value, status=None):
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
    if not number.is_finite() or abs(number.adjusted()) > 99 or len(number.as_tuple().digits) > 256:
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


def _publish(sink, metric, rows, basis, notes, currencies):
    """Apply identical evidence, time and territory rules to originals and records."""
    roles = _territory_roles(rows)
    cumulative = basis == 'year_to_date'
    for label, cells in rows.items():
        sink.checkpoint()
        name, role = qualified_row(sink, metric, label, notes, cells) or (label, roles.get(label, ''))
        readings = differences(cells, _value) if cumulative else cells
        for (month, day), coordinate, value, status, raw in readings:
            row_id = sink.row(name, role=role, as_of=day)
            if row_id:
                number, state = (value, status) if cumulative else _value(value, status)
                sink.emit(metric, row_id, month, number, coordinate=coordinate, source_date=day,
                          status=state, method='difference' if cumulative else 'direct',
                          raw='' if raw is None else str(raw))
                if number is not None and (not _flow(metric) or number >= 0):
                    currencies.observe(metric, row_id, month, number)


def _read_sheet(sheet, metric, sink, currencies, revision):
    from openpyxl.utils import get_column_letter

    axis = {}
    rows = {}
    headers, notes = [], []
    flow = _flow(metric)
    table = FINANCIAL_TABLES[sink.source.target]
    for index, physical in groupby(sheet.cells, key=lambda cell: cell.row):
        row = {cell.column: cell for cell in physical}
        if not axis:
            if index > 8:
                break
            periods = {col: period for col, cell in row.items()
                       if col > 1 and (period := parse_period(
                           cell.value, number_format=cell.number_format,
                           period_basis='source_interval' if flow else 'as_of'))}
            headers.extend(c.value for col, c in row.items() if col not in periods and isinstance(c.value, str))
            if not periods:
                continue
            header = parse_header(table, sheet.name, ' '.join(headers), revision=revision,
                                  expected_kind='flow' if flow else 'stock')
            # All cells below one column inherit its exact header and period.
            for col, period in periods.items():
                cell = row[col]
                measurement = qualify_measurement(header, period, coordinate=f'{sheet.name}!{cell.coordinate}',
                                                  raw_token=cell.value)
                axis[col] = _axis(measurement)
            if len({month for month, _ in axis.values()}) != len(axis):
                raise ValueError(f'Duplicate CBR month on {sheet.name}.')
            document(sink, metric, header)
            axis = {col: point for col, point in axis.items() if _in_range(point[0], metric, sink)}
            if not axis:
                return
            continue
        if 1 in row and territory_note(row[1].value):
            notes.append(row[1].value.strip())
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
        raise UnsupportedLayout('regional_history_missing')
    _publish(sink, metric, rows, header.basis, tuple(notes), currencies)


def _original(source, sink, currencies):
    def selected(names):
        matches = tuple(name for name in names if _metric(source.target, name))
        if not matches:
            raise UnsupportedLayout('regional_measure_missing')
        return matches

    selector = WorkbookSheetSelector('regional_finance', lambda names: selected(names)[0],
                                     lambda first, names: selected(names))
    data = source.data()
    identity = ByteIdentity.of(data)
    book = read_workbook_cells_stream(BytesIO(data), identity,
                                      selector=selector, checkpoint=sink.checkpoint)
    found = set()
    for sheet in book.sheets:
        metric = _metric(source.target, sheet.name)
        if metric in found:
            raise ValueError(f'Ambiguous CBR worksheet for {metric}.')
        found.add(metric)
        _read_sheet(sheet, metric, sink, currencies, identity.sha256)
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


def _record_period(row):
    """Decode the retained value without coercing it to the requested reporting basis."""
    if row['period_kind'] == 'as_of':
        if row.get('period_start') or row.get('period_end'):
            raise ValueError('Unexpected interval on a CBR point date.')
        return PeriodRef('as_of', as_of=date.fromisoformat(row['period']))
    if row['period_kind'] == 'interval':
        dates = json.loads(row['period'])
        if not isinstance(dates, list) or len(dates) != 2 or not all(isinstance(d, str) for d in dates):
            raise ValueError('Invalid CBR measurement interval.')
        start, end = dates
        if row.get('period_start', start) != start or row.get('period_end', end) != end:
            raise ValueError('Contradictory CBR period boundaries.')
        return PeriodRef('interval', start=date.fromisoformat(start), end=date.fromisoformat(end))
    raise ValueError('Unexpected CBR measurement interval.')


def _history(source, sink, currencies):
    grouped, rules, notes = {}, {}, {}
    table = FINANCIAL_TABLES[source.target]
    revision = source.source_sha256 or None
    for row, dimensions in _records(source):
        name = dimensions.get('source_sheet', '')
        metric = _metric(source.target, name)
        if not metric:
            continue
        rows = grouped.setdefault(metric, {})
        label = dimensions.get('source_hierarchy', '').rsplit(' / ', 1)[-1]
        coordinate = row['evidence_ref']
        flow = _flow(metric)
        expected = 'flow' if flow else 'stock'
        kind = row.get('measure_kind')
        if kind and kind != expected:
            raise ValueError(f'Unexpected CBR measure kind at {coordinate}.')
        if not label or not coordinate:
            raise ValueError('Unqualified regional CBR record.')
        annotations = json.loads(row.get('annotations') or '{}')
        if not isinstance(annotations, dict):
            raise ValueError('Unexpected regional CBR record annotations.')
        text = annotations.get('source_measurement_header', '')
        digest, _, cell = coordinate.partition(':')
        if (not kind or not row['unit'] or not row['scale'] or not dimensions.get('source_series')
                or not re.fullmatch(r'[0-9a-f]{64}', digest)):
            if not flow:
                raise UnsupportedLayout('regional_stock_evidence_missing')
            raise ValueError('Unqualified regional CBR record.')
        if revision is None:
            revision = digest
        if revision != digest or not cell.startswith(name + '!') or not cell[len(name) + 1:]:
            raise ValueError('Inconsistent CBR source revision or coordinate.')
        if metric not in rules:
            try:
                header = parse_header(table, name, text, revision=revision, expected_kind=expected,
                                      retained=True)
            except MeasurementError as exc:
                if exc.reason == 'flow_header_missing':
                    raise UnsupportedLayout('regional_flow_header_missing') from exc
                raise
            rules[metric] = header
            document(sink, metric, header)
        header = rules[metric]
        if (header.sheet, header.text or '') != (name, text):
            raise ValueError('Inconsistent regional CBR measurement header.')
        if annotations.get('source_territory_notes'):
            note = tuple(annotations['source_territory_notes'].splitlines())
            if notes.setdefault(metric, note) != note:
                raise ValueError('Conflicting regional CBR footnotes.')
        measurement = qualify_measurement(
            header, _record_period(row), coordinate=coordinate, raw_token=row.get('raw_token', row['value']),
            retained_kind=kind, retained_unit=row['unit'], retained_scale=Decimal(row['scale']))
        point = _axis(measurement)
        if not _in_range(point[0], metric, sink):
            continue
        rows.setdefault(label, []).append((point, measurement.coordinate, row['value'], row['value_status'],
                                           measurement.raw_token))
    for metric, rows in grouped.items():
        _publish(sink, metric, rows, rules[metric].basis, notes.get(metric, ()), currencies)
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
        currencies = CurrencyCheck()
        extract_history = _history if source.role == 'records' else _original
        found = extract_history(source, sink, currencies)
        currencies.report(sink)
    except InvalidOperation:
        raise ValueError('Invalid decimal in CBR regional records.') from None
    if not found:
        raise ValueError('No matching CBR regional measure.')
    missing = sorted(set(_BINDINGS[source.target].values()) - found)
    if missing:
        sink.warn('Missing CBR worksheet measures: ' + ', '.join(missing))
