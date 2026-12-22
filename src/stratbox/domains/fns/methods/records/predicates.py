"""Close an FNS region predicate without turning control cells into requested measures."""
from dataclasses import replace

from stratbox.domains.fns.common.bindings import plan_fields
from stratbox.domains.fns.methods.records.native import _build, project
from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.data.space.statistical_csv import validate_table


def validate_regions(regions):
    if any(len(code) not in (2, 3) or not code.isascii() or not code.isdecimal() for code in regions):
        raise ValueError('goals.invalid_regions')


def _region_scope(scope, regions):
    return fingerprint((scope, 'published-region-codes.v1', tuple(sorted(regions))))


def covers_regions(series, issue, coverage, stored_profile, profile, regions):
    """Only proven whole scopes or the exact saved subset can supply a replay."""
    if stored_profile == 'R4' and profile != 'R4' and not regions:
        return False
    roles = tuple(sorted({key.split('/', 1)[0] for key in coverage.observed}))
    plan = plan_fields(series, issue, roles, stored_profile)
    if plan['gaps'] or not roles:
        return False
    full = fingerprint((series, issue, stored_profile, roles, tuple(sorted(plan['controls']))))
    return coverage.scope == full or bool(regions) and coverage.scope == _region_scope(full, regions)


def project_regions(table, members, *, profile, regions):
    stored = table.semantics['profile']
    if table.semantics.get('regions') and tuple(table.semantics['regions']) != regions:
        raise ValueError('goals.region_scope_mismatch')
    if stored == 'R4' and profile != stored and not regions:
        raise ValueError('goals.region_scope_mismatch')
    selected = project(table, members, profile=profile)
    if not regions:
        return selected
    validate_regions(regions)
    codes = set(regions)
    rows = tuple(row for row in (*selected.rows, *selected.semantics['control_rows'])
                 if row['level'] == 0 and row['region_code'] in codes)
    observed = {(row['region_code'], row['metric']) for row in rows}
    required = selected.semantics['selected_fields']
    if any((region, field) not in observed for region in regions for field in required):
        raise ValueError('goals.region_scope_gap')
    def relevant(item):
        subject = str(item.get('subject') or '')
        # A release-wide control or gap without a subject still applies to every subset.
        return (not subject or subject.split(':')[0] in codes) and item.get('level', 0) == 0

    checks = tuple(item for item in selected.semantics['controls'] if relevant(item))
    gaps = tuple(item for item in selected.semantics.get('gaps', ()) if relevant(item))
    result = _build(table.series, table.issue, table.edition, rows, profile, members,
                    origin=table.origin, method=table.method, diagnostics=checks, gaps=gaps,
                    protected=selected.semantics.get('protected', ()))
    result = replace(result, coverage=replace(result.coverage, scope=_region_scope(result.coverage.scope, regions)),
                     semantics=dict(result.semantics, regions=regions))
    validate_table(result)
    return result
