"""Lossless prepared CSV contract. A profile still owns dates and territorial scope."""
from dataclasses import dataclass
import csv
from decimal import Decimal, InvalidOperation
from io import StringIO

FIELDS = frozenset({'geo_id', 'metric_id', 'unit', 'perimeter_id', 'value', 'status', 'source_coordinate'})
PRESENT = frozenset({'observed', 'structural_zero'})
ABSENT = frozenset({'suppressed', 'unavailable', 'not_applicable', 'unresolved_geography', 'parse_error'})


@dataclass(frozen=True, slots=True)
class PreparedObservation:
    geo_id: str
    metric_id: str
    unit: str
    perimeter_id: str
    status: str
    source_coordinate: str
    value: Decimal | None
    raw: str
    input_row: int


def _number(raw, status, unit):
    if status in ABSENT:
        if raw:
            raise ValueError('A nonnumeric regional status has a value.')
        return None
    if not raw or len(raw) > 80:
        raise ValueError('Invalid prepared regional number.')
    try:
        value = Decimal(raw)
    except InvalidOperation:
        raise ValueError('Malformed prepared regional value.') from None
    if (not value.is_finite() or value < 0 or value.adjusted() > 99
            or value and value.adjusted() < -99
            or unit == 'count' and value != value.to_integral_value()
            or status == 'structural_zero' and value != 0):
        raise ValueError('Invalid prepared regional number.')
    return value


def read_prepared(data: bytes):
    reader = csv.DictReader(StringIO(data.decode('utf-8-sig'), newline=''), strict=True)
    if not reader.fieldnames or len(reader.fieldnames) != len(FIELDS) or set(reader.fieldnames) != FIELDS:
        raise ValueError('Invalid prepared regional columns.')
    for row in reader:
        if (None in row or None in row.values() or row['status'] not in PRESENT | ABSENT
                or len(row['source_coordinate']) > 1024
                or any(not row[key].strip() for key in ('geo_id', 'metric_id', 'unit', 'perimeter_id', 'source_coordinate'))):
            raise ValueError(f'Invalid prepared regional row {reader.line_num}.')
        raw = row.pop('value')
        yield PreparedObservation(**row, value=_number(raw, row['status'], row['unit']),
                                  raw=raw, input_row=reader.line_num)
