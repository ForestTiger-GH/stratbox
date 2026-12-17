"""Reopen a complete observed inventory without promoting it to closed coverage."""

from copy import copy
from dataclasses import replace

from stratbox.shared.data.materials.carriers import Material
from stratbox.shared.data.selection import IssueQuery
from stratbox.shared.errors import StratboxError


def open_targets(task, request):
    if task == 'banking_forms' and not request.get('date_to'):
        from ._reporting_forms_originals import FEED
        return (FEED,)
    if task == 'escrow_history' and not request.get('issues'):
        from .escrow import SOURCE
        return (SOURCE,)
    if task == 'industry_apk':
        from .industry import SOURCES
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
    from .._space_sources import invoke
    from ._publication_index import index_locator, shared_index_access
    snapshot, reads = {}, 0
    if not space.network_allowed('cbr.'):
        return {'policy': 'local'}, reads
    with space.box() as box:
        for target in targets:
            key = getattr(target, 'id', target)
            locator = index_locator(box.sources.source(key))
            if not locator:
                return None, reads
            if locator not in space._index_pool and discover:
                if (('index_error', locator) in space._index_pool
                        or ('index_error', locator, key) in space._index_pool):
                    return None, reads
                try:
                    with shared_index_access(space._index_pool, locator):
                        checked = invoke(box, 'operation.source.check',
                                         {'query': IssueQuery(mode='observed', ambiguity='report')}, target)
                except (StratboxError, OSError, RuntimeError, ValueError) as error:
                    if getattr(error, 'outcome', None) == 'cancelled':
                        raise
                    # Preserve a failed scan only for its own series. Transport
                    # failures are already remembered at URL scope.
                    if ('index_error', locator) not in space._index_pool:
                        space._index_pool['index_error', locator, key] = copy(error)
                    return None, reads
                index = checked.get('evidence')
                if isinstance(index, Material):
                    space._index_pool[locator] = replace(index, source_id=None)
                    reads += 1
            index = space._index_pool.get(locator)
            if not isinstance(index, Material):
                return None, reads
            snapshot[key] = [locator, index.identity.sha256]
    return snapshot, reads
