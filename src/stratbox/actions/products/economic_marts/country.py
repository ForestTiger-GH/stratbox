"""Read the resolved country rows of this run. No territorial or calendar rollups."""
from __future__ import annotations

from calendar import monthrange
from collections import Counter
from datetime import date
from decimal import Decimal
import gzip
from hashlib import sha256
from io import BytesIO
import json

from stratbox.domains.russia.cbr.common.escrow import MONTHLY_BASIS, REVEALED_INDICATORS
from stratbox.shared.data.harmonisation.evaluate import convert
from stratbox.shared.reference.geography import ROWS
from ..regional_mart.contracts import DEFAULT_PROFILE
from ..regional_mart.periods.catalog import OPENING, calendar, sheets_for
from ..regional_mart.periods.evidence import _BLANK, _NUMERIC, _applicable, _period
from .catalogue import COUNTRY_POLICY
from .snapshot import TARGET, fiscal

COUNTRY, = (r for r in ROWS if r.kind == 'country' and r.geo_id == 'sb-ru:ru'
            and r.perimeter_id == 'source-declared')
_SPECS = {s.metric_id: s for s in sheets_for()}
_OBS = 'observations.jsonl.gz'
_GAPS = 'gaps.jsonl.gz'
_BASES = {
    'industrial_production.mom': 'previous_month',
    'industrial_production.yoy': 'same_month_previous_year',
    'industrial_production.ytd': 'same_year_to_date_previous_year',
    **{'project_finance.' + code: MONTHLY_BASIS for code in REVEALED_INDICATORS},
}


def ledger_digests(evidence):
    if set(evidence) != {_OBS, _GAPS} or not all(type(data) is bytes and data for data in evidence.values()):
        raise ValueError('Missing regional projection evidence.')
    return {key: sha256(data).hexdigest() for key, data in evidence.items()}


def _country_lines(data, checkpoint):
    # The internal JSONL producer writes canonical UTF-8 IDs. Skip decoding other territories.
    needle = json.dumps(COUNTRY.row_id).encode()
    with gzip.GzipFile(fileobj=BytesIO(data), mode='rb') as stream:
        for i, line in enumerate(stream):
            if i % 2048 == 0:
                checkpoint()
            if needle in line:
                yield json.loads(line)


def _read(evidence, sources, axes, checkpoint):
    cells, gaps = {}, {}
    for entry in _country_lines(evidence[_OBS], checkpoint):
        if entry['row_id'] != COUNTRY.row_id:
            continue
        key, role, day = entry['metric_id'], entry['frequency'], date.fromisoformat(entry['period'])
        cell = key, role, day
        if key not in _SPECS or cell in cells:
            raise ValueError(f'Unexpected or competing country observation: {cell}')
        status = entry['status']
        if (status not in _NUMERIC | _BLANK | {'incomplete'}
                or (entry['value'] is not None) != (status in _NUMERIC)):
            raise ValueError(f'Invalid country status: {cell}')
        if entry['value'] is not None:
            value = Decimal(entry['value'])
            if not value.is_finite() or (status == 'structural_zero' and value != 0):
                raise ValueError(f'Invalid country value: {cell}')
        if role in ('monthly', 'year_to_date'):
            index = entry['source_index']
            if (type(index) is not int or not 0 <= index < len(sources)
                    or sources[index]['target'] not in _SPECS[key].targets or not entry['coordinate']
                    or not entry['method'] or not entry['source_date']):
                raise ValueError(f'Unbound country source: {cell}')
            if (role == 'year_to_date') != (key == 'industrial_production.ytd'):
                raise ValueError(f'Unexpected comparison basis: {cell}')
            if status in _NUMERIC and key in _BASES and entry['method'] != _BASES[key]:
                raise ValueError(f'Unexpected country method: {cell}')
            if day not in axes['monthly'] and not (day.year == OPENING.year and day < OPENING
                                                   and day.day == monthrange(day.year, day.month)[1]):
                raise ValueError(f'Country observation outside the calendar: {cell}')
        elif role not in axes or day not in axes[role] or entry['method'] != _SPECS[key].rule.value:
            raise ValueError(f'Unexpected country interval: {cell}')
        start = {'monthly': day.month, 'quarterly': day.month - 2}.get(role, 1)
        if entry['period_start'] != date(day.year, start, 1).isoformat():
            raise ValueError(f'Inconsistent country period start: {cell}')
        cells[cell] = entry
    for role, name, key, group, rows, stamp, reason, _ in _country_lines(evidence[_GAPS], checkpoint):
        cell = key, role, date.fromisoformat(stamp)
        if group != COUNTRY.row_id or rows != [COUNTRY.row_id] or cell in gaps or not reason:
            raise ValueError(f'Inconsistent country gap: {cell}')
        gaps[cell] = reason
    return cells, gaps


def _check_inputs(entry, cells):
    # Reference the finished value. Check the exact input dates without calculating it again.
    role, key, stamp = entry['frequency'], entry['metric_id'], entry['period']
    if role == 'monthly':
        return
    base = 'year_to_date' if entry['method'] == 'year_to_date' else 'monthly'
    end = date.fromisoformat(stamp)
    dates = [end]
    if entry['method'] == 'sum':
        width = 3 if role == 'quarterly' else 12
        dates = [date(end.year, month, monthrange(end.year, month)[1])
                 for month in range(end.month-width+1, end.month+1)]
    if entry['missing'] or entry['inputs'] != [d.isoformat() for d in dates] or any(
            cells.get((key, base, d), {}).get('value') is None for d in dates):
        raise ValueError(f'Incomplete lineage for {key} {role} {stamp}')


def _coverage(spec, role, days, as_of, cells, gaps, facts):
    key = spec.metric_id
    reasons, counts = Counter(), Counter()
    latest = ''
    required = supplementary = zeros = 0
    for day in days:
        cell = key, role, day
        entry = cells.get(cell)
        planned = _applicable(spec, COUNTRY) and _period(spec, day, role, as_of=as_of)
        required += planned
        if not entry or entry['value'] is None:
            if planned:
                if cell not in gaps:
                    raise ValueError(f'Missing evidence for country slot: {cell}')
                reasons[gaps.pop(cell)] += 1
            continue
        _check_inputs(entry, cells)
        value = convert(Decimal(entry['value']), spec.native_unit, spec.native_scale,
                        spec.native_unit, spec.output_scale)
        facts[cell] = (value, entry['status'])
        entry['display_value'] = str(value)
        latest = day.isoformat()
        counts[entry['status']] += 1
        supplementary += not planned
        zeros += value == 0
    satisfied = sum(counts.values()) - supplementary
    if required != satisfied + sum(reasons.values()):
        raise ValueError(f'Country coverage mismatch for {key}/{role}')
    return dict(required=required, satisfied=satisfied, missing=sum(reasons.values()), reasons=dict(reasons),
                observed=counts['observed'] + counts['structural_zero'], calculated=counts['calculated'],
                supplementary=supplementary, zeros=zeros, latest=latest, statuses=dict(counts + reasons),
                native_unit=spec.native_unit, native_scale=spec.native_scale,
                output_scale=spec.output_scale, display_unit=spec.unit)


def project(tables, through, as_of, audit, evidence, checkpoint):
    """Select the union of visible numeric series and preserve country-level evidence."""
    index = {t['path']: t for t in tables if t['target'] != TARGET and t['target'] not in fiscal.TARGETS}
    sources = []
    for path, issue, digest in audit['sources']:
        item = index.pop(path, None)
        if not item or (item['issue'], item['sha256']) != (issue, digest):
            raise ValueError('Regional source differs from the selected records.')
        sources.append(dict(path=path, issue=issue, sha256=digest, target=item['target']))
    if index:
        raise ValueError('Regional evidence omits selected records.')
    axes = calendar(through)
    cells, gaps = _read(evidence, sources, axes, checkpoint)
    facts, excluded = {}, {}
    coverage = {role: {} for role in axes}
    for indicator in COUNTRY_POLICY:
        checkpoint()
        key = indicator.key
        spec = _SPECS[key]
        measures = {role: _coverage(spec, role, days if role in indicator.roles else (), as_of, cells, gaps, facts)
                    for role, days in axes.items()}
        if not any(m['latest'] for m in measures.values()):
            excluded[key] = dict(reason='no_country_value' if _applicable(spec, COUNTRY) else 'outside_country_scope',
                                 gaps={role: m['reasons'] for role, m in measures.items() if m['missing']})
            continue
        for role, measure in measures.items():
            coverage[role][key] = measure
    visible = {cell for cell, entry in cells.items() if entry['value'] is not None
               and cell[1] in axes and cell[2] >= OPENING}
    if gaps or visible != facts.keys():
        raise ValueError('Regional country observations or gaps were left unaccounted for.')
    trace = dict(row_id=COUNTRY.row_id, profile=DEFAULT_PROFILE, excluded=excluded, sources=sources,
                 observations=list(cells.values()), evidence_sha256=ledger_digests(evidence))
    return facts, coverage, trace
