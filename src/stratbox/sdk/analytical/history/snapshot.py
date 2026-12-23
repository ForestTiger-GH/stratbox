"""Reopen a complete observed inventory without promoting it to closed coverage."""

from stratbox.shared.data.selection import IssueQuery
from stratbox.shared.errors import StratboxError


def open_targets(task, request):
    if task == 'banking_forms' and not request.get('date_to'):
        from stratbox.sdk.analytical.forms.reporting_forms_originals import FEED
        return (FEED,)
    if task == 'escrow_history' and not request.get('issues') and not request.get('records_only'):
        from stratbox.sdk.analytical.history.naming import SOURCE
        return (SOURCE,)
    if task == 'industry_apk':
        from stratbox.sdk.analytical.history.naming import SOURCES
        issues = request.get('issues') or {}
        if isinstance(issues, dict):
            return tuple(SOURCES[f] for f in request.get('series', SOURCES) if not issues.get(f))
    return ()


def observed_complete(manifest):
    """Only uncertainty about undiscovered publications may remain."""
    if manifest['outcome'] != {'execution': 'partial', 'coverage': 'unknown'}:
        forms = manifest['metrics'].get('forms')
        if not (forms and manifest['outcome']['execution'] == 'succeeded'
                and all(f['calendar']['closed'] for f in forms.values())):
            return False
    groups = manifest['coverage']['groups']
    if not groups or any(g['processed'] != g['known'] or not g['known'] for g in groups.values()):
        return False
    observed = {'observed_index_window', 'observed_space_window', 'form_calendar_and_observed_index'}
    if not any(g['source'] in observed for g in groups.values()):
        return False
    return all(item['delivery'] == 'confirmed' for item in manifest['products'])


def index_snapshot(space, targets, *, discover=False):
    """Check only the publisher pages. The ordinary route consumes the same bytes on a miss."""
    from stratbox.sdk.space.acquisition.sources import invoke
    from stratbox.sdk.space.acquisition.indexes import index_locator
    snapshot, reads = {}, 0
    if not space.network_allowed('cbr.'):
        return {'policy': 'local'}, reads
    with space.box() as box:
        for target in targets:
            key = getattr(target, 'id', target)
            locator = index_locator(box.sources.source(key))
            if not locator:
                return None, reads
            pool = space._index_pool
            index = pool.observed(locator)
            if index is None and discover:
                try:
                    query = IssueQuery(mode='observed', ambiguity='report')
                    pool.check_action(box, target, query, invoke)
                except (StratboxError, OSError, RuntimeError, ValueError) as error:
                    if getattr(error, 'outcome', None) in {'cancelled', 'unknown'}:
                        raise
                    return None, reads
                index = pool.observed(locator)
                if index is not None:
                    reads += 1
            if index is None:
                return None, reads
            snapshot[key] = [locator, index.identity.sha256]
    return snapshot, reads
