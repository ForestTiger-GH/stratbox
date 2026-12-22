"""Check the exact content and authority of a machine-readable representation."""
import csv
from dataclasses import replace
from io import StringIO
from itertools import zip_longest
import json

from stratbox.shared.data.configuration import field_value, parameter
from stratbox.shared.data.datasets.models import SourceDataset
from stratbox.shared.errors import StratboxValueError


def _matches(rows, product, fmt, settings):
    payload = product.data.decode('utf-8')
    if fmt == 'csv' and product.media_type == 'text/csv':
        columns = tuple(field_value(settings, 'columns', ())) or tuple(sorted({k for row in rows for k in row}))
        reader = csv.reader(StringIO(payload, newline=''), strict=True)
        if not columns or next(reader, None) != list(columns) or len(set(columns)) != len(columns):
            return False
        for line, row in zip_longest(reader, rows):
            if line is None or row is None or line != [
                    '' if row.get(key) is None else str(row[key]) for key in columns]:
                return False
        return True
    if fmt == 'json' and product.media_type == 'application/json':
        actual = json.loads(payload)
    elif fmt == 'jsonl' and product.media_type == 'application/x-ndjson':
        actual = [json.loads(line) for line in payload.split('\n')]
    else:
        return False
    expected = [dict(row) for row in rows]
    return json.dumps(actual, sort_keys=True) == json.dumps(expected, sort_keys=True, default=str)


def verify(inputs, settings, parameters):
    view, product = inputs['view'], inputs['product']
    if (view.assessment is None or product.assessment != view.assessment
            or view.assessment.status in {'conflicted', 'failed', 'indeterminate'}):
        raise StratboxValueError('product.assessment_required')
    if field_value(settings, 'view_profiles'):
        from stratbox.core.rendering.statistics import validate_projection
        validate_projection(view, settings, parameters)
    if (not view.lineage or product.lineage != view.lineage or product.source_uses != view.source_uses
            or type(product.data) is not bytes or not product.data):
        raise StratboxValueError('qualification.authority_required')
    rows = view.value.rows if isinstance(view.value, SourceDataset) else view.value
    try:
        valid = bool(rows) and _matches(rows, product, parameter(parameters, settings, 'format', 'csv'), settings)
    except (ValueError, TypeError, AttributeError, csv.Error):
        valid = False
    if not valid:
        raise StratboxValueError('qualification.authority_required')
    if field_value(settings, 'view_profiles'):
        descriptor = {'product_id': settings['product_id'], 'profile': view.settings['view_profile'],
                      'sha256': product.identity.sha256, 'rows': len(rows)}
        if product.descriptor and product.descriptor != descriptor:
            raise StratboxValueError('qualification.authority_required')
        product = replace(product, descriptor=descriptor)
    return {'representation': product, 'assessment': product.assessment}
