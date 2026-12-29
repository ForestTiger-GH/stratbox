"""Normalise verified cells, preserving both requested fields and independent controls."""
from collections import defaultdict

from stratbox.domains.russia.fns.common.bindings import CHECKS, columns, default_profile, plan_fields
from stratbox.domains.russia.fns.common.calendars import day
from stratbox.domains.russia.fns.common.indicators import LEGAL, SME, USES
from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.data.datasets.coverage import StatisticalCoverage
from stratbox.shared.data.datasets.statistical import StatisticalTable
from stratbox.shared.data.space.statistical_csv import validate_table
from stratbox.shared.errors import StratboxValueError


def _cell(series, issue, row, pair):
    if (row['period'] != issue or row['unit'] != 'count' or row['scale'] != 1
            or row['value'] is not None and (type(row['value']) is not int or row['value'] < 0)):
        raise StratboxValueError('statistics.invalid_quantity')
    perimeter = row['perimeter']
    level = row.get('geographic_level', row.get('level',
        2 if perimeter == 'published_national' else 1 if perimeter == 'published_district' else 0))
    code = str(row.get('region_code') or (row.get('subject') if level == 0 else '') or '')
    label = row.get('region_name') or row.get('published_label')
    if (type(level) is not int or level not in (0, 1, 2) or not label or not label.strip()
            or level == 0 and not (code.isascii() and code.isdecimal() and len(code) in (1, 2, 3))):
        raise StratboxValueError('statistics.invalid_row')
    metric, (member, alias) = row['metric'], pair
    # Code 50 is reused by different historical territorial rows.
    region = (code, label) if code == '50' and series == LEGAL else code or label
    coordinate = metric + '/' + fingerprint((series, issue, level, region, perimeter))
    status = row.get('value_status', 'reported')
    return dict(coordinate=coordinate, period=issue, level=level, region_code=code, region_name=label,
                perimeter=perimeter, metric=metric, member=member, alias=alias, unit='count', scale=1,
                value=row['value'], raw_token=str(row['raw_token']) if row.get('raw_token') is not None else None,
                value_status=status, evidence_ref=row['evidence_ref'])


def _checks(series, rows, requested):
    if series != SME:
        return (), ()
    blocked, verified = set(), set()
    groups = defaultdict(dict)
    for row in rows:
        key = (row['level'], row['region_code'] or row['region_name'], row['perimeter'])
        cells = groups[key]
        if row['member'] in cells:
            raise StratboxValueError('statistics.duplicate_coordinate')
        cells[row['member']] = row['value']
    for cells in groups.values():
        for check, (total, *parts) in CHECKS.items():
            if any(cells.get(name) is None for name in (total, *parts)):
                if check in requested:
                    blocked.add(check)
                continue
            if cells[total] != sum(cells[name] for name in parts):
                raise ValueError('Inconsistent SME counters: ' + check)
            verified.add(check)
    return tuple(sorted(verified - blocked)), tuple(sorted(blocked))


def _region_scope(scope, regions):
    return fingerprint((scope, 'published-region-codes.v1', tuple(sorted(regions))))


def _build(series, issue, edition, rows, profile, selection, *, origin, method, diagnostics=(), gaps=(),
           protected=(), regions=(), captions=None):
    issue = day(issue).isoformat()
    allowed = columns(series, issue, profile)
    if not allowed or not rows:
        raise StratboxValueError('statistics.invalid_selection')
    plan = plan_fields(series, issue, selection or (), profile)
    if plan['gaps']:
        raise StratboxValueError('statistics.invalid_selection')
    requested = set(plan['fields'])
    controls = set(plan['controls'])
    cells, side, outcomes = [], [], defaultdict(list)
    gaps = tuple(gap for gap in gaps if gap['field'] in requested | controls)
    if profile == 'R4':
        gaps = tuple(gap for gap in gaps if gap.get('level', 0) == 0)
        diagnostics = tuple(item for item in diagnostics if item.get('level', 0) == 0)
    if series == LEGAL:
        diagnostics = tuple(item for item in diagnostics if item.get('field') in requested or
                            item.get('code') == 'partition' and any(
                                term[0] in requested for term in item.get('operands', ())))
    else:
        diagnostics = tuple(item for item in diagnostics if item.get('code') in plan['checks'])
    protected = set(protected)
    if series == SME:
        # Projecting a full release into a seven-column layout cannot remove a protection.
        protected.update(r['metric'] for r in rows if r['metric'] in ('cnt_ul_total', 'cnt_ip_total')
                         and r['metric'] not in requested
                         and r.get('geographic_level', r.get('level', 0)) == 0)
        protected.update(g['field'] for g in gaps if g['status'] in ('missing', 'withheld'))
    labels = {key: title for key, title in (captions or {}).items() if key in requested | controls}
    for row in rows:
        raw = row['metric']
        if raw not in requested | controls:
            continue
        if row.get('source_caption'):
            labels[raw] = row['source_caption']
        cell = _cell(series, issue, row, allowed[raw])
        if profile == 'R4' and cell['level'] != 0:
            continue
        if raw in controls:
            side.append(cell)
            continue
        cells.append(cell)
        status = cell['value_status']
        outcomes['observed' if status == 'reported' else status].append(cell['coordinate'])
    found = {row['metric'] for row in cells}
    if not cells or selection and requested - found - {gap['field'] for gap in gaps}:
        raise StratboxValueError('statistics.coverage_conflict')
    verified, pending = _checks(series, cells + side, plan['checks'])
    blocked = {item['code'] for item in diagnostics if item.get('status') == 'conflict'}
    if series == LEGAL:
        blocked.update(item['code'] for item in diagnostics if item.get('status') == 'unverified')
        verified = tuple(sorted({item['code'] for item in diagnostics if item.get('status') == 'verified'}))
    pending = tuple(sorted(set(pending) | blocked))
    verified = tuple(check for check in verified if check not in blocked)
    omitted = tuple(key for key in columns(series, issue) if key not in found)
    scope = fingerprint((series, issue, profile, tuple(sorted(requested)), tuple(sorted(controls))))
    if regions:
        scope = _region_scope(scope, regions)
    missing = tuple(raw + '/absent' for raw in sorted(requested - found))
    outcomes['missing'].extend(missing)
    for gap in gaps:
        if gap['field'] not in requested:
            continue
        category = gap['status'] if gap['status'] in ('missing', 'withheld') else 'unavailable'
        outcomes[category].append(gap['field'] + '/gap/' + fingerprint(gap))
    expected = tuple(key for items in outcomes.values() for key in items)
    coverage = StatisticalCoverage(scope, expected, controls=verified, pending_controls=pending,
                                   eligible_uses=USES, **outcomes)
    data = StatisticalTable('native', series, issue, edition, 'counters' if series == SME else 'legal-entities',
        tuple(cells), ('coordinate',), coverage, origin=origin, method=method,
        definition=series + '.native.v1', semantics=dict(profile=profile, selected_fields=plan['fields'],
        control_fields=plan['controls'], control_rows=tuple(side), checks=verified,
        pending=pending, omitted=omitted, controls=tuple(diagnostics), gaps=gaps,
        protected=tuple(sorted(protected)), regions=tuple(regions), source_captions=labels))
    validate_table(data)
    return data


def native(dataset, profile=None, selection=None):
    if isinstance(dataset, StatisticalTable):
        if dataset.kind != 'native':
            raise StratboxValueError('statistics.native_basis_required')
        validate_table(dataset)
        if not selection and profile in (None, dataset.semantics['profile']):
            return dataset
        return project(dataset, selection or (), profile=profile)
    series, issue = dataset.source_id, dataset.issue_id
    raw = dataset.semantics
    edition = fingerprint(dataset.lineage) if dataset.lineage else dataset.identity
    rows = tuple(dataset.rows) + tuple(raw.get('control_rows', ()))
    if not selection and raw.get('selected_fields'):
        # A release plan can contain structurally absent roles. Keep the gaps
        # on the occurrence without manufacturing a row for an absent field.
        available = columns(series, issue, profile)
        selection = tuple(key for key in raw.get('selected_fields', ()) if key in available)
        if not selection:
            raise StratboxValueError('statistics.invalid_selection')
    protected = set(raw.get('coverage', {}).get('omitted_subtotals_present', ()))
    protected.update(g['field'] for g in raw.get('gaps', ()) if g['status'] in ('withheld', 'missing')
                     and g.get('level', 0) == 0)
    return _build(series, issue, edition, rows, profile or default_profile(series), selection,
                  origin=edition, method=series + '.parse.v1', diagnostics=raw.get('controls', ()),
                  gaps=raw.get('gaps', ()), protected=protected)


def project(table, members, *, profile=None):
    validate_table(table)
    if table.kind != 'native':
        raise StratboxValueError('statistics.native_basis_required')
    profile = profile or table.semantics['profile']
    plan = plan_fields(table.series, table.issue, members, profile)
    if plan['gaps'] or not set(plan['fields']) <= {r['metric'] for r in table.rows}:
        raise StratboxValueError('statistics.coverage_conflict')
    return _build(table.series, table.issue, table.edition,
                  table.rows + tuple(table.semantics.get('control_rows', ())), profile, members,
                  origin=table.origin, method=table.method,
                  diagnostics=table.semantics.get('controls', ()), gaps=table.semantics.get('gaps', ()),
                  protected=table.semantics.get('protected', ()), regions=table.semantics.get('regions', ()),
                  captions=table.semantics.get('source_captions'))


def covers(series, issue, coverage, profile, members=()):
    plan = plan_fields(series, issue, members, profile)
    fields = {coordinate.split('/', 1)[0] for coordinate in coverage.observed}
    return (not plan['gaps'] and coverage.complete and set(plan['fields']) <= fields
            and (series == LEGAL or set(plan['checks']) <= set(coverage.controls)))
