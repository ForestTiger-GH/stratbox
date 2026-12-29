"""Offline SDK for qualified CBR matrix sheets, calculated records and Wiki workbooks.

All four render/publish calls take typed tables. No function in this module
discovers a publication, reads an original or enables HTTP.
"""
from stratbox.domains.russia.cbr.calculations.industry.records import DEBT, ISSUANCE
from stratbox.domains.russia.cbr.common.industry_formulas import fields_for as fields_for
from stratbox.sdk.analytical.history.industry_replay import open_tables as open_tables
from stratbox.domains.russia.cbr.methods.rendering import industry_records as renderer
from stratbox.domains.russia.cbr.methods.views import industry_records as views
from stratbox.shared.data.codecs.identity import fingerprint


HISTORY = 'cbr.industries.workbook'
ISSUE = 'cbr.industries.issue_workbook'
_FAMILIES = {DEBT: 'debt', ISSUANCE: 'issuance'}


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
