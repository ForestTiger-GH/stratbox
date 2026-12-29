"""Checks on native observations. A caption cannot authorize a statistical mapping."""
from collections import defaultdict
from datetime import date
import re

from stratbox.domains.russia.cbr.common.survey_roles import vintage
from stratbox.domains.russia.cbr.methods.tables.statistics.matching import keys


def _reference(role, row):
    dims = dict(row['dimensions'])
    label = keys(dims['source_hierarchy'])[0].replace('ё', 'е')
    unit = row['unit']
    if role == 'shares':
        if unit != 'percent':
            raise ValueError('cbr.survey.share_unit')
        return dict(reference_basis='weight')
    if unit.startswith('RUB_per_'):
        currency = unit.removeprefix('RUB_per_')
        if currency not in {'USD', 'EUR', 'CNY'} or row['scale'] != 1:
            raise ValueError('cbr.survey.quote_direction')
        endpoint = 'на конец' in label
        average = 'в среднем' in label or 'средн' in label
        if endpoint == average or endpoint != (row['period_kind'] == 'as_of'):
            raise ValueError('cbr.survey.quote_basis')
        return dict(reference_basis='endpoint' if endpoint else 'average',
                    quote_currency='RUB', base_currency=currency, denominator=1)
    if unit != 'percent':
        raise ValueError('cbr.survey.exchange_measurement')
    return dict(reference_basis=dims['measure_basis'])


def _maturity(label):
    remaining = 'оставш' in label or 'остаточн' in label or 'до погашения' in label
    original = 'первоначальн' in label or 'исходн' in label
    if remaining != original:
        return 'remaining' if remaining else 'original'
    return 'source_only'


def _frequency(role):
    return {'monthly': 'monthly', 'quarterly': 'quarterly', 'shares': 'annual',
            'growth.mom': 'monthly', 'growth.yoy': 'monthly', 'growth.ytd': 'monthly',
            'nominal.monthly': 'monthly', 'market.monthly': 'monthly',
            'nominal.quarterly': 'quarterly', 'market.quarterly': 'quarterly'}.get(role, 'source')


def qualifiers(series, role, row):
    dims = dict(row['dimensions'])
    annotations = row['annotations']
    if (dims['source_series'] != series or not dims['source_hierarchy']
            or row['scale'] is None or row['unit'].startswith('source_')):
        raise ValueError('cbr.survey.unspecified_measure')
    sa = 'adjusted' if role.endswith('.sa') else 'unadjusted'
    if dims['seasonal_adjustment'] != sa:
        raise ValueError('cbr.survey.adjustment_conflict')
    values = row['period'] if isinstance(row['period'], tuple) else (row['period'],)
    days = tuple(date.fromisoformat(str(v)) for v in values)
    if (days[0] > days[-1] or row['period_kind'] != ('as_of' if len(days) == 1 else 'interval')
            or len(days) == 2 and (row['period_start'], row['period_end']) != values):
        raise ValueError('cbr.survey.period')
    info = dict(worksheet_role=role, reporting_frequency=_frequency(role))
    if role.startswith('growth.'):
        if (row['unit'] != 'percent' or row['measure_kind'] not in {'ratio', 'index'}
                or dims['measure_basis'] != 'reported_growth_' + role.split('.')[1]):
            raise ValueError('cbr.survey.growth_basis')
        info['comparison_horizon'] = role.split('.')[1]
    if role.startswith('transactions') and row['measure_kind'] != 'flow':
        raise ValueError('cbr.survey.transaction_basis')
    if row['unit'] == 'percent':
        pattern = re.sub(r'"[^"]*"|\\.', '', annotations.get('source_number_format', ''))
        info['percentage_multiplier'] = 100 if '%' in pattern else 1
    if series.startswith('cbr.exchange_rates.'):
        info.update(_reference(role, row))
    elif series.startswith('cbr.external_debt.'):
        first, last = vintage(role)
        # A first-of-January closing boundary is possible in the adjacent vintage.
        if not date(first, 1, 1) <= days[0] <= days[-1] <= date(last + 1, 1, 1):
            raise ValueError('cbr.survey.vintage_period')
        label = keys(dims['source_hierarchy'] + ' ' + annotations['source_measurement_header'])[0]
        info.update(layout_vintage=role[8:], maturity_basis=_maturity(label))
    elif series.startswith('cbr.securities.'):
        basis = role.split('.')[0]
        title = keys(annotations['source_measurement_header'])[0]
        if (basis == 'nominal' and 'рыночн' in title or basis == 'market' and 'номинальн' in title):
            raise ValueError('cbr.survey.valuation_conflict')
        if role.endswith('.quarterly'):
            day = days[-1]
            if day.month % 3 and not (day.month % 3 == 1 and day.day == 1):
                raise ValueError('cbr.survey.quarter_conflict')
        info['valuation_basis'] = basis
    elif series.startswith('cbr.monetary_statistics.'):
        info['survey_perimeter'] = {
            'survey_cb': 'central_bank', 'survey_dc_new': 'depository_corporations',
            'annex_survey_dc': 'depository_corporations', 'survey_odc': 'credit_institutions',
            'balance_odc': 'credit_institutions', 'monetary_agg': 'monetary_aggregates',
        }[series.rsplit('.', 1)[1]]
    return info


def pending(series, role, rows):
    """Source checks remain visible on reopening or narrowing to particular periods."""
    flags = {'independent_cell_review'}
    if any('period_qualification' in dict(r['dimensions']) for r in rows):
        flags.add('interval')
    if any(r['annotations'].get('source_formula') and r['value'] is None for r in rows):
        flags.add('formula_cache')
    if any(dict(r['dimensions']).get('maturity_basis') == 'source_only' for r in rows):
        flags.add('maturity_basis')
    if not (series.endswith('.balance_odc') and role == 'balances'):
        return tuple(sorted(flags))
    sides = {'активы': 'assets', 'всего активов': 'assets', 'итого активов': 'assets',
             'пассивы': 'liabilities', 'всего пассивов': 'liabilities', 'итого пассивов': 'liabilities'}
    pairs = defaultdict(dict)
    for row in rows:
        pair = pairs[row['period']]
        side = sides.get(keys(dict(row['dimensions'])['source_hierarchy'])[0].strip(':'))
        if side:
            if side in pair:
                raise ValueError('cbr.survey.ambiguous_balance')
            pair[side] = row
    for pair in pairs.values():
        if len(pair) != 2 or any(r['value'] is None for r in pair.values()):
            flags.add('balance_unavailable')
        else:
            left, right = pair['assets'], pair['liabilities']
            if any(left[k] != right[k] for k in ('unit', 'scale', 'value')):
                flags.add('balance_difference')
    return tuple(sorted(flags))


def reconcile(tables, *, choices=None):
    """Reconcile overlapping debt columns without choosing a revision by tab order.

    Keys in choices are (source hierarchy, period). Values are (edition, table).
    Each returned tuple carries the actual contributing source row and evidence.
    """
    from .surveys import verify
    tables = tuple(tables)
    choices = dict(choices or {})
    if len({t.series for t in tables}) != 1 or not tables[0].series.startswith('cbr.external_debt.'):
        raise ValueError('cbr.survey.debt_series')
    candidates = defaultdict(dict)
    for table in tables:
        verify(table)
        for row in table.rows:
            key = (dict(row['dimensions'])['source_hierarchy'], row['period'])
            source = table.edition, table.table
            if source in candidates[key]:
                raise ValueError('cbr.survey.duplicate_revision')
            candidates[key][source] = row
    output = []
    for key, group in sorted(candidates.items(), key=lambda item: str(item[0])):
        selected = choices.pop(key, None)
        signatures = {(r['value_status'], r['value'], r['unit'], r['scale'],
                       dict(r['dimensions'])['maturity_basis']) for r in group.values()}
        if selected is None and len(signatures) == 1:
            selected = min(group)
        if selected not in group:
            raise ValueError('cbr.survey.explicit_revision_required')
        output.append((selected, group[selected], tuple(sorted(group))))
    if choices:
        raise ValueError('cbr.survey.unused_revision')
    return tuple(output)
