"""Offline SDK for qualified CBR matrix sheets, calculated records and Wiki workbooks.

All four render/publish calls take typed tables. No function in this module
discovers a publication, reads an original or enables HTTP.
"""
from stratbox.domains.cbr.calculations.industry.records import (
    DEBT, ISSUANCE, PROFILE, SHEETS, derive,
)
from stratbox.domains.cbr.methods.records.workbooks import PROFILE as NATIVE
from stratbox.domains.cbr.methods.rendering import industry_records as renderer
from stratbox.domains.cbr.methods.views import industry_records as views
from stratbox.shared.data.codecs.identity import fingerprint


HISTORY = 'cbr.industries.workbook'
ISSUE = 'cbr.industries.issue_workbook'
_FAMILIES = {DEBT: 'debt', ISSUANCE: 'issuance'}


def _open(space, series, issue, sheet, profile, selection, snapshot):
    reference = space.resolve(series, 'records', issue, table=sheet, profile=profile,
                              selection=selection, snapshot_id=snapshot)
    return space.open_records(reference, profile=profile, selection=selection)['dataset']


def open_tables(space, series, issue, member='apk', *, selection='full', snapshot_id=None):
    """Read one issue. Use member=None for native sheets. Permit only one source edition."""
    if series not in SHEETS or member is not None and member not in views.MEMBERS:
        raise ValueError('cbr.product_single_industry_required')
    result = []
    for sheet in SHEETS[series]:
        if member is not None:
            try:
                table = _open(space, series, issue, member + '.' + sheet, PROFILE, selection, snapshot_id)
            except FileNotFoundError:
                table = derive(_open(space, series, issue, sheet, NATIVE, selection, snapshot_id), member)
            views._derived(table)
        else:
            table = _open(space, series, issue, sheet, NATIVE, selection, snapshot_id)
            views._native(table)
        result.append(table)
    if len({table.edition for table in result}) != 1:
        raise ValueError('cbr.product_industry_period_conflict')
    return tuple(result)


def render_history(tables, **options):
    """One history per member. Native sectors require member='total', 'mining', etc."""
    return renderer.history(views.history(tables, **options))


def render_issue(native_tables, derived_tables):
    """One C07/C08 issue, including APK and optionally LPK."""
    return renderer.issue(views.issue(native_tables, derived_tables))


def _publish(space, target, scope, tables, data, options, *, partial):
    metadata = dict(issue=max(t.issue for t in tables), coverage='partial' if partial else 'complete',
                    series=tables[0].series, variant=options,
                    input_tables=tuple(sorted((t.issue, t.table, t.edition, t.identity) for t in tables)))
    ref, = space.publish_product(target, scope, {scope + '.xlsx': data}, metadata=metadata)
    return ref


def publish_history(space, tables, **options):
    tables = tuple(tables)
    prepared = views.history(tables, **options)
    family = _FAMILIES[tables[0].series]
    metric = prepared['metric']
    selection = (tuple(prepared['dates']), tuple(sorted((t.issue, t.table, t.coverage.scope) for t in tables)),
                 prepared['geography_policy'], prepared['geography_date'], prepared['include_metadata'])
    scope = f'{family}-{metric[:30].replace("_", "-")}-{fingerprint(selection)[:16]}'
    return _publish(space, HISTORY, scope, tables, renderer.history(prepared), options,
                    partial=any(row['value'] is None for t in tables for row in t.rows if row['metric'] == metric))


def publish_issue(space, native_tables, derived_tables):
    native, derived = tuple(native_tables), tuple(derived_tables)
    prepared = views.issue(native, derived)
    family = _FAMILIES[native[0].series]
    members = '-'.join(prepared['members'])
    scope = f'{family}-{prepared["issue"]}-{members}'
    return _publish(space, ISSUE, scope, native + derived, renderer.issue(prepared), {'members': members},
                    partial=any(not t.coverage.complete for t in native + derived))
