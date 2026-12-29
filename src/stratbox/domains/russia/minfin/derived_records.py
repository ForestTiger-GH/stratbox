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
RATIO = 'minfin.budget.ratios'
BUDGET_CHANGE = 'minfin.budget.changes'
FUND_CHANGE = 'minfin.nwf.changes'
TABLES = {FLOW: 'period-flows', RESIDUAL: 'fund-residual', RATIO: 'budget-ratios',
          BUDGET_CHANGE: 'budget-changes', FUND_CHANGE: 'fund-changes'}
COLUMNS = ('metric', 'perimeter', 'frequency', 'start', 'end', 'unit', 'scale', 'value')


def operands(target, values):
    """Leave arithmetic to the registered scientific calculation."""
    if target not in TABLES:
        raise ValueError('goals.unregistered_calculation')
    for dataset in values.values():
        if not isinstance(dataset, SourceDataset) or not dataset.rows:
            raise ValueError('goals.incompatible_fiscal_inputs')
        if target in (FUND_CHANGE, RESIDUAL):
            if dataset.source_id != 'minfin.nwf.flows':
                raise ValueError('goals.incompatible_fund')
            if target == FUND_CHANGE and any(r['value_basis'] != 'stock' for r in dataset.rows):
                raise ValueError('goals.closing_stock_required')
        elif not dataset.source_id.startswith(('minfin.fedbud.', 'minfin.conbud.', 'minfin.subbud.')):
            raise ValueError('goals.incompatible_budget')
    if target in (RATIO, RESIDUAL):
        return values
    return {'observations': values['dataset']}


def _columns(target):
    if target == RATIO:
        return (*COLUMNS, 'numerator', 'denominator', 'status', 'basis')
    if target in (FUND_CHANGE, BUDGET_CHANGE):
        return (*COLUMNS, 'previous_start', 'previous_end', 'basis')
    return COLUMNS


def _window(period):
    return tuple(period) if isinstance(period, tuple) else ('', period)


def combine(reported, flows=None, residual=None):
    if residual is not None:
        if (flows is not None or not isinstance(reported, SourceDataset)
                or reported.source_id != 'minfin.nwf.flows' or not isinstance(residual, DerivedDataset)
                or reported.source_id != residual.source_id or reported.issue_id != residual.issue_id
                or reported.identity not in residual.lineage or not residual.rows
                or residual.semantics.get('derivation_operation') != 'formula'
                or any(row['metric'] != 'nwf.liquid' for row in residual.rows)):
            raise ValueError('records.incompatible_fiscal_inputs')
        extra = tuple({**r, 'value_basis': 'calculated_residual'} for r in residual.rows)
        return SourceDataset(reported.source_id, reported.rows + extra, {'bases': ('native', 'calculated_residual')},
                             reported.issue_id, (*reported.lineage, reported.identity, residual.identity),
                             derivation_assessment(reported, residual), source_uses=reported.source_uses)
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
    if target not in TABLES or not Decimal(str(row['scale'])).is_finite() or Decimal(str(row['scale'])) <= 0:
        raise ValueError('records.invalid_fiscal_number')
    if target in (RATIO, BUDGET_CHANGE, FUND_CHANGE):
        if (target == FUND_CHANGE and series != 'minfin.nwf.flows'
                or target != FUND_CHANGE and not series.startswith(('minfin.fedbud.', 'minfin.conbud.', 'minfin.subbud.'))):
            raise ValueError('records.invalid_fiscal_series')
        if target == RATIO:
            if row['unit'] != 'ratio' or row['scale'] != 1 or row['value_status'] not in ('derived', 'undefined'):
                raise ValueError('records.invalid_fiscal_ratio')
            if row['value_status'] == 'undefined':
                if row['value'] is not None:
                    raise ValueError('records.invalid_fiscal_ratio')
                return
    elif target == FLOW:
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
    writer.writerow(_columns(target))
    for row in dataset.rows:
        _check(target, dataset.source_id, row)
        begin, end = _window(row['period'])
        extra = ()
        if target == RATIO:
            names = tuple(o['metric'] for o in row['derivation_basis']['operands'])
            if len(names) != 2 or not all(names):
                raise ValueError('records.invalid_fiscal_ratio')
            extra = (*names, row['value_status'], row['value_basis'])
        elif target in (BUDGET_CHANGE, FUND_CHANGE):
            extra = (*_window(row['comparison_period']), row['value_basis'])
        writer.writerow((row['metric'], row['perimeter'], row['frequency'], begin, end,
                         row['unit'], row['scale'], row['value'], *extra))
    return out.getvalue().encode('utf-8')


def decode(target, series, data, *, issue, basis, assessment, parents=()):
    reader = csv.reader(StringIO(data.decode('utf-8'), newline=''), strict=True)
    if tuple(next(reader, ())) != _columns(target):
        raise ValueError('records.fiscal_header')
    seen, rows = set(), []
    for metric, perimeter, frequency, start, end, unit, scale, value, *extra in reader:
        key = metric, perimeter, frequency, start, end
        if key in seen or not all((metric, perimeter, unit, frequency)):
            raise ValueError('records.duplicate_fiscal_coordinate')
        seen.add(key)
        date.fromisoformat(end)
        row = dict(metric=metric, perimeter=perimeter, frequency=frequency, unit=unit,
                   subject='RU', subject_namespace='geography', value_status='derived',
                   scale=Decimal(scale), value=Decimal(value) if value else None)
        if target in (BUDGET_CHANGE, FUND_CHANGE, RATIO):
            if date.fromisoformat(start) > date.fromisoformat(end):
                raise ValueError('records.fiscal_interval')
            row.update(period=(start, end), period_start=start, period_end=end, period_kind='interval')
            if target == RATIO:
                numerator, denominator, status, value_basis = extra
                row.update(value_status=status, measure_kind='ratio', denominator_metric=denominator,
                           value_basis=value_basis,
                           derivation_basis={'operands': ({'metric': numerator}, {'metric': denominator})})
            else:
                previous, until, value_basis = extra
                if date.fromisoformat(until) >= date.fromisoformat(end) or (
                        previous and date.fromisoformat(previous) > date.fromisoformat(until)):
                    raise ValueError('records.invalid_comparison_period')
                row.update(comparison_period=(previous, until) if previous else until, value_basis=value_basis,
                           measure_kind='difference' if target == BUDGET_CHANGE else 'net_change')
        elif target == FLOW:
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
    method = {RATIO: 'ratio', FLOW: 'period_flow', RESIDUAL: 'formula'}.get(target, 'change')
    result = DerivedDataset(series, tuple(rows), {'calculation': target, 'projection': 'calculated_values',
                            'derivation_operation': method}, issue, (*parents, basis), assessment)
    if encode(target, result) != data:
        raise ValueError('records.noncanonical_fiscal_data')
    return result
