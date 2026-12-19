"""Bounded CSV exchange for qualified source observations.

A text value is never guessed to be a number. Runs of scalar tags distinguish
missing fields, empty text, nulls and lexical representations of typed values.
"""
import csv
from collections.abc import Mapping
from datetime import date, datetime
from decimal import Decimal
from io import BytesIO, TextIOWrapper
from itertools import repeat
import json
import math
import re

SCHEMA = 'source-observations.v1'
WRITER = 'observations.csv.2'
MAX_ROWS = 5_000_000
MAX_COLUMNS = 1024
MAX_FIELD = 128 * 1024


def _literal(value):
    if isinstance(value, Mapping):
        return {key: _literal(item) for key, item in value.items()}
    if isinstance(value, (tuple, list)):
        return [_literal(item) for item in value]
    if isinstance(value, (Decimal, date)):
        return str(value)
    return value


def encode_cell(value):
    if value is None:
        return 'null', ''
    if isinstance(value, (Mapping, tuple, list)):
        return 'json', json.dumps(_literal(value), ensure_ascii=False, sort_keys=True,
                                  separators=(',', ':'), allow_nan=False)
    if isinstance(value, Decimal) and not value.is_finite() or isinstance(value, float) and not math.isfinite(value):
        raise ValueError('records.nonfinite')
    tags = {str: 'text', Decimal: 'decimal', bool: 'bool', int: 'int', float: 'float',
            datetime: 'datetime', date: 'date'}
    if type(value) not in tags:
        raise ValueError('records.unsupported_scalar')
    return tags[type(value)], str(value)


def _decode(tag, token):
    if tag in {'missing', 'null'} and not token:
        return None
    if tag == 'bool' and token in {'True', 'False'}:
        return token == 'True'
    decoder = {'decimal': Decimal, 'int': int, 'float': float, 'text': str,
               'date': date.fromisoformat, 'datetime': datetime.fromisoformat, 'json': json.loads}.get(tag)
    if decoder is None:
        raise ValueError('records.invalid_scalar')
    value = decoder(token)
    if encode_cell(value) != (tag, token):
        raise ValueError('records.noncanonical_scalar')
    return value


def empty_selection(meta):
    accepted = meta.get('forms_accepted')
    return (meta.get('selection_status') == 'no_selected_subjects' and bool(meta.get('subjects'))
            and bool(meta.get('forms_signature')) and isinstance(accepted, Mapping)
            and bool(accepted.get('value_identity')) and accepted['value_identity'] == meta.get('identity'))


def verify_claim(material, claim):
    count = claim['row_count']
    if (claim['schema'] != SCHEMA or claim['writer'] != WRITER
            or not claim['target'] or material.source_id != claim['target']
            or not isinstance(claim['issue'], str)
            or not re.fullmatch('[a-f0-9]{64}', claim['source_sha256'])
            or material.identity.sha256 != claim['sha256']
            or not all(material.metadata.get(key) == claim[key]
                       for key in ('issue', 'source_sha256', 'schema'))
            or type(count) is not int or count < 0 or count == 0 and not empty_selection(claim)
            or type(claim['max_rows']) is not int or not 1 <= claim['max_rows'] <= MAX_ROWS
            or count > claim['max_rows']):
        raise ValueError('records.claim_invalid')


def _tags(runs, count):
    total = 0
    for tag, size in runs:
        if type(size) is not int or not 1 <= size <= count - total:
            raise ValueError('records.invalid_type_run')
        yield from repeat(tag, size)
        total += size
    if total != count:
        raise ValueError('records.invalid_type_count')


def _validate(row, claim):
    period = row.get('period')
    if isinstance(period, (tuple, list)):
        if len(period) != 2 or date.fromisoformat(str(period[0])) > date.fromisoformat(str(period[1])):
            raise ValueError('records.interval_invalid')
    selection = claim.get('period_selection')
    if selection and str(period[0] if isinstance(period, (tuple, list)) else period) not in selection:
        if not isinstance(period, (tuple, list)) or str(period[0])[:7] not in selection:
            raise ValueError('records.period_not_selected')
    if 'annotations' in row and not isinstance(row['annotations'], Mapping):
        raise ValueError('records.annotations_invalid')
    if 'dimensions' in row:
        dimensions = row['dimensions']
        if not isinstance(dimensions, (tuple, list, Mapping)) or len(dict(dimensions)) != len(dimensions):
            raise ValueError('records.dimensions_invalid')
    if 'value_status' in row and not row['value_status']:
        raise ValueError('records.status_required')
    if 'scale' in row and row['scale'] is not None and Decimal(str(row['scale'])) <= 0:
        raise ValueError('records.invalid_scale')


def decoded_csv(data, *, max_rows):
    """External CSV yields attributed text without granting semantic authority."""
    with TextIOWrapper(BytesIO(data), encoding='utf-8-sig', newline='') as stream:
        parsed = csv.reader(stream, strict=True)
        fields = tuple(next(parsed, ()))
        if (not fields or len(fields) > MAX_COLUMNS or len(set(fields)) != len(fields)
                or any(not name.strip() for name in fields)):
            raise ValueError('universe.header_invalid')
        yield fields
        for index, record in enumerate(parsed, 1):
            if index > max_rows:
                raise ValueError('universe.row_limit')
            if len(record) != len(fields) or any(len(token) > MAX_FIELD for token in record):
                raise ValueError('universe.record_invalid')
            yield record


def decode_rows(data, claim, *, lexical=False):
    parsed = decoded_csv(data, max_rows=claim['max_rows'])
    fields = next(parsed)
    runs = claim['types']
    if fields != tuple(claim['columns']) or set(fields) != set(runs):
        raise ValueError('records.schema_mismatch')
    types = {name: _tags(runs[name], claim['row_count']) for name in fields}
    count = 0
    for count, values in enumerate(parsed, 1):
        row = {}
        for name, token in zip(fields, values):
            tag = next(types[name], None)
            value = _decode(tag, token)
            if tag != 'missing':
                row[name] = value
        _validate(row, claim)
        yield dict(zip(fields, values)) if lexical else row
    if count != claim['row_count'] or any(next(stream, None) is not None for stream in types.values()):
        raise ValueError('universe.observation_count_mismatch')
