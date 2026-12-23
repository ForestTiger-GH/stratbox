"""A fiscal calculation is a new table with its own grain and input identity."""
from __future__ import annotations

import csv
from datetime import date
from decimal import Decimal
from io import StringIO

from stratbox.shared.data.datasets.models import DerivedDataset, SourceDataset
from stratbox.shared.data.datasets.derivation import derivation_assessment

FLOW = 'minfin.budget.period_flows'
RESIDUAL = 'minfin.nwf.liquid_assets'
COLUMNS = ('metric', 'perimeter', 'frequency', 'start', 'end', 'unit', 'scale', 'value')


def combine(reported, flows):
    if (not isinstance(reported, SourceDataset) or not isinstance(flows, DerivedDataset)
            or flows.source_id != reported.source_id or flows.issue_id != reported.issue_id
            or reported.identity not in flows.lineage
            or flows.semantics.get('derivation_operation') != 'period_flow'
            or any(row.get('value_basis') != 'period_flow' for row in flows.rows)):
        raise ValueError('records.incompatible_fiscal_inputs')
    return SourceDataset(reported.source_id, reported.rows + flows.rows,
                         {'bases': ('ytd', 'period_flow')}, reported.issue_id,
                         (*reported.lineage, reported.identity, flows.identity),
                         derivation_assessment(reported, flows), source_uses=reported.source_uses)


def _check(target, series, row):
    if target == FLOW:
        if (not series.startswith(('minfin.fedbud.', 'minfin.conbud.', 'minfin.subbud.'))
                or row.get('value_basis') != 'period_flow'
                or row['frequency'] not in ('monthly', 'quarterly')):
            raise ValueError('records.invalid_period_flow')
    elif target != RESIDUAL or series != 'minfin.nwf.flows' or row['metric'] != 'nwf.liquid':
        raise ValueError('records.invalid_liquidity_residual')
    if not Decimal(str(row['value'])).is_finite() or not Decimal(str(row['scale'])) > 0:
        raise ValueError('records.invalid_fiscal_number')


def encode(target, dataset):
    if not isinstance(dataset, DerivedDataset) or not dataset.rows:
        raise ValueError('records.derived_table_required')
    out = StringIO(newline='')
    writer = csv.writer(out, lineterminator='\n')
    writer.writerow(COLUMNS)
    for row in dataset.rows:
        _check(target, dataset.source_id, row)
        begin = row['period_start'] if target == FLOW else ''
        end = row['period_end'] if target == FLOW else row['period']
        writer.writerow((row['metric'], row['perimeter'], row['frequency'], begin, end,
                         row['unit'], row['scale'], row['value']))
    return out.getvalue().encode('utf-8')


def decode(target, series, data, *, issue, basis, assessment):
    reader = csv.reader(StringIO(data.decode('utf-8'), newline=''), strict=True)
    if tuple(next(reader, ())) != COLUMNS:
        raise ValueError('records.fiscal_header')
    seen, rows = set(), []
    for metric, perimeter, frequency, start, end, unit, scale, value in reader:
        key = metric, perimeter, frequency, start, end
        if key in seen or not all((metric, perimeter, unit, frequency)):
            raise ValueError('records.duplicate_fiscal_coordinate')
        seen.add(key)
        date.fromisoformat(end)
        row = dict(metric=metric, perimeter=perimeter, frequency=frequency, unit=unit,
                   subject='RU', subject_namespace='geography', value_status='derived',
                   scale=Decimal(scale), value=Decimal(value))
        if target == FLOW:
            if date.fromisoformat(start) > date.fromisoformat(end):
                raise ValueError('records.fiscal_interval')
            row.update(period=(start, end), period_start=start, period_end=end, period_kind='interval',
                       measure_kind='flow', value_basis='period_flow')
        elif start:
            raise ValueError('records.fiscal_stock')
        else:
            row.update(period=end, period_kind='as_of', measure_kind='stock', value_basis='stock')
        _check(target, series, row)
        rows.append(row)
    result = DerivedDataset(series, tuple(rows), {'calculation': target, 'projection': 'reported_values'},
                            issue, (basis,), assessment)
    if encode(target, result) != data:
        raise ValueError('records.noncanonical_fiscal_data')
    return result
