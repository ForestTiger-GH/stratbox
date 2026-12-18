"""Align CBR territorial counts and bank snapshots without borrowing observations across dates."""
from __future__ import annotations

import csv
from dataclasses import dataclass
from datetime import date
from io import StringIO
import re
from typing import TYPE_CHECKING

from stratbox.domains.cbr.common.csv import csv_rows
from stratbox.domains.cbr.methods.tables.service_network.bank_offices.parser import MAX_HTML, extract_records
from stratbox.domains.cbr.methods.tables.service_network.bank_offices.representation import validate_csv_bytes
from stratbox.domains.cbr.methods.tables.service_network.territorial_offices.parser import convert_xlsx
from stratbox.domains.cbr.methods.tables.service_network.territorial_offices.representation import validate_csv
from stratbox.shared.reference.geography.regional import ROWS, resolve_region
from stratbox.shared.time.reporting_dates import reporting_date

from ..catalog import BANK, BANK_NUMBERS, SECTOR

if TYPE_CHECKING:
    from ..evidence import Sink, Source

_RECLASSIFIED = date(2022, 4, 1)
_MOBILE_CHANGE = date(2023, 10, 1)
_STATIONARY = ('головной офис', 'филиалы', 'дополнительные офисы')
_HISTORICAL = ('операционные кассы вне кассового узла', 'кредитно-кассовые офисы', 'операционные офисы')
_CASH_POINTS = 'передвижные пункты кассовых операций'
_MOBILE = 'мобильные офисы'
_TERRITORY = {'регион', 'территория', 'наименование территории'}
_SECTOR_FIELDS = {*_STATIONARY, *_HISTORICAL, _CASH_POINTS, _MOBILE}
_BANK_TOTAL = 'всего подразделений'


@dataclass(frozen=True, slots=True)
class _Count:
    value: int | None
    status: str
    token: str
    coordinate: str


def _count(token, coordinate, sink):
    if re.fullmatch(r'[0-9]{1,18}(?:[.,]0{1,10})?', token):
        return _Count(int(re.split('[.,]', token)[0]), 'observed', token, coordinate)
    if token in {'', '-', '–', '—'}:
        return _Count(None, 'suppressed' if token else 'unavailable', token, coordinate)
    # A footnote on one value (e.g. 4**) must not suppress the rest of the column.
    sink.warn(f'Требует проверки число офисов в {coordinate} ({token[:60]!r}).')
    return _Count(None, 'parse_error', token, coordinate)


def _sum(operands):
    missing = {part.status for part in operands if part.value is None}
    status = next((s for s in ('parse_error', 'suppressed', 'unavailable') if s in missing), 'calculated')
    value = sum(part.value for part in operands) if not missing else None
    return _Count(value, status, ' + '.join(part.token for part in operands),
                  ' + '.join(part.coordinate for part in operands))


def _field(header):
    key = header.split(' / ')[-1].casefold().strip()
    key = re.sub(r'\s*\(ед\.?\)$', '', key).strip()
    # The 2022 transition marks this particular category with a numeric footnote.
    return {'головные офисы': 'головной офис', 'дополнительные офисы1': 'дополнительные офисы',
            'мобильные офисы*': _MOBILE, 'допофисы': 'дополнительные офисы'}.get(key, key)


def _columns(headers, allowed):
    result = {}
    for index, header in enumerate(headers):
        key = _field(header)
        if key in allowed:
            if key in result:
                raise ValueError(f'Ambiguous office column: {header}.')
            result[key] = index
    return result


def _sector_wide(source, data, sink):
    sheet, defective = '', set()
    if source.name.lower().endswith('.xlsx'):
        evidence = {}
        data, formulas = convert_xlsx(data, expected_date=source.day, return_formula_lineage=True,
                                      evidence=evidence)
        sheet = evidence['sheet'] + '!'
        order = evidence['column_order']
        defective = {(row, index + 2) for row, fields in formulas.items()
                     for index, column in enumerate(order)
                     if (item := fields.get(str(column))) and (item.get('cache_missing') or item.get('error_value'))}
    validate_csv(data, minimum_rows=1)
    header, *rows = csv_rows(data)
    columns = _columns(header, _SECTOR_FIELDS)
    regions = _columns(header, _TERRITORY)
    if not columns or len(regions) != 1:
        raise ValueError('Unrecognized territorial office table.')
    territory = next(iter(regions.values()))
    for row in rows:
        counts = {}
        for field, column in columns.items():
            coordinate = f'{sheet}row:{row[0]}:{header[column]}'
            if (row[0], column) in defective:
                sink.warn(f'Unresolved formula at {coordinate}.')
                counts[field] = _Count(None, 'parse_error', row[column], coordinate)
            else:
                counts[field] = _count(row[column], coordinate, sink)
        yield row[territory], counts


def _sector_records(source, data, sink):
    records = csv.DictReader(StringIO(data.decode('utf-8-sig'), newline=''), strict=True)
    fields = {'subject_namespace', 'subject', 'metric', 'period', 'period_kind', 'unit', 'scale',
              'value', 'value_status', 'raw_token', 'evidence_ref'}
    names = records.fieldnames or ()
    if len(set(names)) != len(names) or not fields.issubset(names):
        raise ValueError('Invalid territorial source observations.')
    grouped = {}
    for row in records:
        if (None in row or None in row.values() or row['subject_namespace'] != 'cbr.published_territory'
                or row['period_kind'] != 'as_of' or row['period'] != source.day.isoformat()
                or row['unit'] != 'count' or row['scale'] not in {'', '1'} or not row['evidence_ref']):
            raise ValueError(f'Incompatible office observation at line {records.line_num}.')
        field = _field(row['metric'])
        if field not in _SECTOR_FIELDS:
            continue
        counts = grouped.setdefault(row['subject'], {})
        if field in counts:
            raise ValueError(f'Duplicate office component at line {records.line_num}.')
        count = _count(row['raw_token'], row['evidence_ref'] + ':' + field, sink)
        if row['value_status'] == 'reported':
            if count.value is None or _count(row['value'], count.coordinate, sink).value != count.value:
                raise ValueError(f'Inconsistent reported count at line {records.line_num}.')
        elif row['value_status'] not in {'dash', 'blank'} or row['value'] or count.value is not None:
            raise ValueError(f'Inconsistent office status at line {records.line_num}.')
        counts[field] = count
    if not grouped:
        raise ValueError('No recognized territorial office observations.')
    yield from grouped.items()


def _roles(labels, day):
    """Only the sector layout identifies a parent, its autonomous areas and its remainder."""
    children = {'sb-ru:arkhangelsk': {'sb-ru:nenets'},
                'sb-ru:tyumen': {'sb-ru:khanty-mansi', 'sb-ru:yamal-nenets'}}
    matches = {label: resolve_region(label, source=SECTOR, as_of=day) for label in labels}
    observed = {m.geo_id for m in matches.values() if m.row_id}
    remainders = {m.geo_id for m in matches.values() if 'без ' in m.normalized_name
                  and resolve_region(m.raw_name, source=SECTOR, as_of=day, role='exclusive').row_id}
    for label, match in matches.items():
        if match.geo_id not in children:
            continue
        if 'без ' in match.normalized_name:
            yield label, 'exclusive'
        elif match.geo_id in remainders and children[match.geo_id] <= observed:
            yield label, 'inclusive'


def _reconcile(rows, sink, day):
    """Compare official components to an exhaustive disjoint reporting set, never replace them."""
    national = next((row.row_id for row in ROWS if row.kind == 'country'), None)
    if national not in rows:
        return
    disjoint = {row.row_id for row in ROWS if row.map_0105a}
    additional = {row.row_id for row in ROWS if row.kind == 'subject' and not row.display_parent_id}
    if additional.intersection(rows):
        disjoint.update(additional)
    if not disjoint.issubset(rows):
        return
    for field, total in rows[national].items():
        if total.value is None or not all(field in rows[r] and rows[r][field].value is not None for r in disjoint):
            continue
        difference = total.value - sum(rows[r][field].value for r in disjoint)
        if difference:
            sink.warn(f'{day:%d.%m.%Y} · {field}. Итог РФ минус сумма по {len(disjoint)} '
                      f'территориям составляет {difference:+d}. Сохранён итог ЦБ.')


def _sector(source, data, sink):
    day = source.day
    period = reporting_date(day, 'next_month_start' if day.day == 1 else 'month_end')
    if period not in sink.months:
        return
    reader = _sector_records if source.schema == 'source-observations.v1' else _sector_wide
    items = list(reader(source, data, sink))
    roles = dict(_roles((label for label, _ in items), day))
    rows = {}
    for label, counts in items:
        row_id = sink.row(label, as_of=day, role=roles.get(label, ''))
        if row_id is None:
            continue
        if row_id in rows:
            raise ValueError(f'Duplicate territorial office row: {label}.')
        if _CASH_POINTS in counts and _MOBILE in counts:
            raise ValueError('Competing mobile count definitions.')
        rows[row_id] = counts
    _reconcile(rows, sink, day)
    stationary = _STATIONARY + (_HISTORICAL if day < _RECLASSIFIED else ())
    if rows:
        missing = {*stationary} - set().union(*(row.keys() for row in rows.values()))
        if missing:
            sink.warn(f'Missing stationary components for {day}: {", ".join(sorted(missing))}.')
    for row_id, counts in rows.items():
        fixed = [counts[field] for field in stationary if field in counts]
        mobile = counts.get(_MOBILE) or counts.get(_CASH_POINTS)
        if len(fixed) == len(stationary):
            value = _sum(fixed)
            sink.emit('offices.stationary', row_id, period, value.value, coordinate=value.coordinate,
                      raw=value.token, status=value.status, source_date=day, method=f'stationary_{len(fixed)}')
        if mobile is None:
            continue
        sink.emit('offices.mobile', row_id, period, mobile.value, coordinate=mobile.coordinate,
                  raw=mobile.token, status=mobile.status, source_date=day,
                  method='mobile_offices' if day >= _MOBILE_CHANGE else 'mobile_cash_points')
        if len(fixed) == len(stationary):
            value = _sum([*fixed, mobile])
            sink.emit('offices.total_service', row_id, period, value.value, coordinate=value.coordinate,
                      raw=value.token, status=value.status, source_date=day, method='stationary_plus_mobile')


def _bank(source, data, sink):
    if source.name.lower().endswith(('.htm', '.html')):
        if len(data) > MAX_HTML:
            raise ValueError('Bank office HTML exceeds the source limit.')
        table, _ = extract_records(data.decode('utf-8-sig'))
    else:
        validate_csv_bytes(data)
        table = csv_rows(data)
    header = table[0]
    columns = _columns(header, {*_STATIONARY, *_HISTORICAL, _BANK_TOTAL})
    if _BANK_TOTAL not in columns:
        raise ValueError('Missing published bank office total.')
    total = columns[_BANK_TOTAL]
    components = [columns[field] for field in (*_STATIONARY, *_HISTORICAL) if field in columns]
    seen = set()
    for row in table[1:]:
        number = row[4]
        if number not in BANK_NUMBERS:
            continue
        row_id = sink.row(row[2], as_of=source.day)
        if row_id is None:
            continue
        key = number, row_id
        if key in seen:
            raise ValueError(f'Duplicate bank and territory: {key}.')
        seen.add(key)
        coordinate = f'row:{row[0]}:{header[total]}'
        count = _count(row[total], coordinate, sink)
        if count.value is not None and len(components) == len(header) - 6 and components:
            # Empty source components carry no zero assertion. The total is independently reported.
            parts = [_count(row[i], f'row:{row[0]}:{header[i]}', sink) for i in components]
            if all(p.value is not None for p in parts) and count.value != sum(p.value for p in parts):
                sink.warn(f'Bank {number} component discrepancy at {coordinate}.')
        sink.emit(f'offices.bank.{number}.stationary', row_id, source.day, count.value, coordinate=coordinate,
                  source_date=source.day, status=count.status, raw=count.token,
                  method=f'bank_{source.basis or "snapshot"}')


def extract(source: Source, sink: Sink) -> None:
    """Emit the sector group on its boundary and peer observations on the actual snapshot date."""
    if source.day is None:
        raise ValueError('Office observations require a dated input.')
    if source.target == SECTOR:
        _sector(source, source.data(), sink)
    elif source.target == BANK:
        _bank(source, source.data(), sink)
    else:
        raise ValueError(f'Unsupported office source: {source.target}.')


def validate_archive(target, day, data):
    """Check the documented wide CSV variant before retaining it as regional evidence."""
    header = next(csv.reader(StringIO(data.decode('utf-8-sig'), newline=''), strict=True), ())
    if target == BANK:
        count, _ = validate_csv_bytes(data)
        if _BANK_TOTAL not in _columns(header, {_BANK_TOTAL}):
            raise ValueError('Missing published bank office total.')
        return count
    if target != SECTOR or day.day != 1:
        raise ValueError('Expected a first-day territorial office table.')
    count = validate_csv(data, minimum_rows=1)
    columns = _columns(header, _SECTOR_FIELDS)
    expected = _STATIONARY + (_HISTORICAL if day < _RECLASSIFIED else ())
    if (len(_columns(header, _TERRITORY)) != 1 or not set(expected).issubset(columns)
            or len({_CASH_POINTS, _MOBILE}.intersection(columns)) != 1):
        raise ValueError('Unrecognized territorial office archive layout.')
    return count
