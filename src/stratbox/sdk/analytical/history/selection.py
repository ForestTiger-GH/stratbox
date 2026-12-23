"""Select issues and report coverage before acquiring any bodies."""
from collections import defaultdict
from dataclasses import dataclass, field
from datetime import date
from stratbox.shared.data.selection import IssueQuery, publication_key
from stratbox.sdk.analytical.execution.measurements import phase
from stratbox.sdk.analytical._publication_index import observed_publications
from stratbox.sdk.analytical.history.replay import FAILURES
from stratbox.sdk.analytical.history.naming import SOURCE as _ESCROW


def record_failure(context, key, error, *, group='units', product_key=None):
    code = getattr(error, 'code', type(error).__name__)
    status = 'not_attempted' if code == 'http.origin_suspended' else 'failed'
    context.record(key, group=group, status=status,
        diagnostic=getattr(error, 'diagnostic', None) or code,
        detail=str(error))
    if product_key is not None:
        context.fail_product(product_key, status='unknown' if getattr(error, 'outcome', None) == 'unknown'
            else 'failed', diagnostic=code)


def _normalize_issues(values):
    dated = tuple(date.fromisoformat(str(value)).isoformat() for value in values)
    if len(dated) != len(set(dated)):
        raise ValueError('Issue dates must be distinct.')
    return dated


def _normalize_inputs(values):
    supplied = values or {}
    return dict(zip(_normalize_issues(supplied), supplied.values(), strict=True))


def _publication_selection(context, target, query, source_inputs, pool):
    selection, report, listing = observed_publications(context, target, query, pool=pool, **(source_inputs or {}))
    groups = defaultdict(list)
    for asset in selection.entries:
        groups[asset.issue_id].append(asset)
    ambiguous = {asset.issue_id for asset in listing.entries if publication_key(asset) in report.ambiguous}
    ambiguous.update(issue for issue, assets in groups.items() if len(assets) > 1)
    return {issue: assets[0] for issue, assets in groups.items() if issue not in ambiguous}, ambiguous


def _validation_blocked(error):
    # A missing/withdrawn file and invalid content are not transport outages.
    return (getattr(error, 'outcome', None) != 'cancelled' and getattr(error, 'code', '') in {
        'http.origin_suspended', 'http.forbidden', 'http.rate_limited', 'http.server_error',
        'http.connection_failed', 'http.timeout'})


def _select_issues(context, target, date_from, date_to, issues, supplied, source_inputs, pool,
                   *, standby=(), local_only=False):
    first = date.fromisoformat(str(date_from)) if date_from is not None else None
    last = date.fromisoformat(str(date_to)) if date_to is not None else None
    if first is not None and last is not None and first > last:
        raise ValueError('The selected history end precedes its start.')
    explicit = _normalize_issues(issues)
    since, until = (bound.isoformat() if bound is not None else None for bound in (first, last))

    def in_window(issue):
        return (since is None or issue >= since) and (until is None or issue <= until)

    selected_supplied = {issue for issue in supplied if in_window(issue)}
    if not all(map(in_window, explicit)):
        raise ValueError('Explicit issues must lie inside the selected dates.')
    outstanding = tuple(issue for issue in explicit if issue not in selected_supplied)
    # A managed offline inventory is already the complete search domain. A
    # declared issue with no admitted bytes is missing, not a discovery error.
    managed_local = (context.capture is not None and not source_inputs and
                     (local_only or context.mode in {'offline', 'rebuild'} or not context.capture.space.network_allowed(target)))
    supplied_window = (context.capture is None and selected_supplied and not source_inputs
                       and context.mode in {'offline', 'rebuild'})
    if (explicit and (not outstanding or managed_local)) or (not explicit and supplied_window):
        return tuple(sorted(explicit or selected_supplied)), {}, set(), 'explicit_requested_issues', None
    if managed_local:
        return tuple(sorted(selected_supplied)), {}, set(), 'observed_space_window', None
    query = IssueQuery(
        mode='exact' if explicit else ('range' if first or last else 'observed'),
        issues=outstanding, date_from=first, date_to=last,
        formats=('xlsx', 'html') if target == _ESCROW else ('xlsx',),
        ambiguity='report', max_items=1000,
    )
    try:
        assets, ambiguous = _publication_selection(context, target, query, source_inputs, pool)
    except FAILURES as error:
        if getattr(error, 'outcome', None) == 'cancelled':
            raise
        if _validation_blocked(error):
            selected_supplied.update(day for day in standby if in_window(day))
        if not explicit:
            if context.capture is None or not selected_supplied:
                raise
            return tuple(sorted(selected_supplied)), {}, set(), 'observed_space_window', error
        return tuple(sorted(explicit)), {}, set(), 'explicit_requested_issues', error
    return tuple(sorted(explicit or selected_supplied | assets.keys() | ambiguous)), assets, ambiguous, (
        'explicit_requested_issues' if explicit else 'observed_index_window'), None


@dataclass(frozen=True)
class HistorySelection:
    target: str
    requested: tuple[str, ...]
    coverage_scope: str
    assets: dict
    ambiguous: set
    originals: dict
    accepted: dict
    coverage_prefix: str = ''
    coverage_group: str = 'publications'
    discovery_failure: Exception | None = None
    standby: dict = field(default_factory=dict)


def select_issues(context, target, *, date_from, date_to, issues, original_inputs, accepted_issues,
                  source_inputs=None, coverage_prefix='', coverage_group='publications', pool=None, local_only=False):
    """Freeze a series' independent obligations before any original is received."""
    originals = _normalize_inputs(original_inputs)
    accepted = _normalize_inputs(accepted_issues)
    # A validation request must try the publisher before any retained
    # workbook. A refused index still permits a separate, partial edition.
    standby = {}
    if (not local_only and context.capture is not None and context.capture.space.reuse == 'validate'
            and context.capture.space.network_allowed(target) and not source_inputs):
        standby, originals = originals, {}
    with phase(context, 'discovery'):
        requested, assets, ambiguous, coverage_scope, discovery_failure = _select_issues(
            context, target, date_from, date_to, issues, originals.keys() | accepted.keys(), source_inputs, pool,
            standby=standby, local_only=local_only)
    fallback = bool(standby) and _validation_blocked(discovery_failure)
    if fallback:
        originals = standby
    context.expect(coverage_group, (coverage_prefix + issue for issue in requested),
        source=coverage_scope, closed=coverage_scope == 'explicit_requested_issues', phase='extraction')
    if discovery_failure is not None and (coverage_scope == 'observed_space_window' or fallback):
        context.expect('publication_indexes', (target,), source='publisher_index', closed=False, phase='discovery')
        record_failure(context, target, discovery_failure, group='publication_indexes')
    return HistorySelection(target, requested, coverage_scope, assets, ambiguous, originals,
                            accepted, coverage_prefix, coverage_group, discovery_failure, standby)
