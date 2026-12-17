"""Acquire only missing, admitted regional inputs through the standard source actions."""
from __future__ import annotations

from collections import Counter, defaultdict
from contextlib import ExitStack
from dataclasses import replace
from datetime import date, timedelta

from stratbox.actions.products.regional_mart.catalog import ESCROW, sheets_for, targets_for
from stratbox.domains.cbr.common.escrow import escrow_issue_date
from stratbox.shared.data.materials.carriers import Material
from stratbox.shared.data.selection import IssueQuery
from stratbox.shared.errors.failures import ExecutionFailure

from ._regional_inputs import issue_limit, _current, _eligible, _in_calendar, _REVIEWED
from ._space_series import _obtain
from ._space_sources import invoke
from .analytical._publication_index import index_locator, shared_index_access

_ISSUANCE = 'cbr.corporate_lending.issuance_0104a'
_DATED = frozenset((_ISSUANCE, 'cbr.corporate_lending.debt_0105a', ESCROW, 'fns.sme', 'fns.1yur', *_REVIEWED))
_UNAVAILABLE = (ExecutionFailure, ValueError, FileNotFoundError, TimeoutError, ConnectionError)
_FATAL = {'execution.coordinator_failed', 'execution.service_failed', 'execution.service_closed'}


def _issues(target: str, cutoff: date, available=()) -> set[str]:
    """Supporting issues are distinct from the period displayed in each workbook."""
    if target in _REVIEWED:
        return {issue for issue in available if _in_calendar(target, issue, cutoff)}
    boundary = cutoff.replace(day=1)
    first = date(2019, 2, 1) if target == _ISSUANCE else date(2020, 1, 1)
    result = set()
    while first <= boundary:
        stamp = escrow_issue_date(first) if target == ESCROW else first
        if target == 'fns.sme':
            stamp = (first - timedelta(days=1)).replace(day=10)
        result.add(stamp.isoformat())
        first = (first + timedelta(days=31)).replace(day=1)
    return result


def _listing(box, route, pool):
    """Fetch one index per publisher URL. Re-scan its bytes for each distinct series."""
    target = route.target
    locator = index_locator(box.sources.source(target))
    assets = (route.asset_id,) if route.partition in {'month', 'year'} else ()
    inputs = {'query': IssueQuery(mode='observed', asset_ids=assets)}
    if locator and locator in pool:
        inputs['index'] = pool[locator]
    with shared_index_access(pool, None if 'index' in inputs else locator):
        checked = invoke(box, 'operation.source.check', inputs, target)
    if locator and isinstance(checked.get('evidence'), Material):
        pool[locator] = replace(checked['evidence'], source_id=None)
    return checked['listing']


def _failure(exc):
    if isinstance(exc, ExecutionFailure):
        if exc.outcome == 'cancelled':
            raise exc
        if exc.code not in _FATAL:
            return exc.code
        diagnostic = getattr(exc.diagnostic, 'diagnostic_id', '')
        refs = ', '.join(filter(None, (diagnostic, *exc.cause_refs[:2])))
        return f'{exc.code} [{refs[:180]}]' if refs else exc.code
    return str(exc)[:180] or type(exc).__name__


def _manual(space, target):
    return space.incoming(target, create=False).relative_to(space.root).as_posix()


def _label(days):
    days = sorted(days)
    return ', '.join(days) if len(days) <= 5 else f'{days[0]} … {days[-1]}'


def _unreviewed(target, issues):
    return f'{target} unsupported layout, skipped ({len(issues)}) [{_label(issues)}]'


def _note_failure(failures, target, exc):
    # Count failed operations per source. A shared index can serve multiple
    # targets, so these counts never imply the number of HTTP requests.
    code = exc.code if isinstance(exc, ExecutionFailure) else type(exc).__name__
    group = failures.setdefault(target, {})
    group[code] = group.get(code, 0) + 1


def _history(space, box, route, cutoff, retained, refresh, pool, checkpoint, warnings, failures):
    target = route.target
    required = _issues(target, cutoff, retained)
    wanted = required if refresh else required - retained
    discover = target in _REVIEWED
    if box is not None and (wanted or discover):
        try:
            listing = _listing(box, route, pool)
        except _UNAVAILABLE as exc:
            if getattr(exc, 'code', '') in _FATAL:
                warnings.append(f'{target} index unchecked. No deliveries attempted.')
                raise
            _note_failure(failures, target, exc)
            warnings.append(f'{target} index unavailable ({_failure(exc)}). No deliveries attempted.')
        else:
            checkpoint()
            formats = defaultdict(set)
            for entry in listing.entries:
                if entry.asset_id == route.asset_id:
                    formats[entry.issue_id].add(entry.format)
            if discover:
                published = _issues(target, cutoff, formats)
                unsupported = published - _REVIEWED[target]
                if unsupported:
                    warnings.append(_unreviewed(target, unsupported))
                required.update(published - unsupported)
                wanted = required if refresh else required - retained
            else:
                absent = required - retained - formats.keys()
                if absent:
                    warnings.append(f'{target} calendar={len(required)}, indexed={len(required.intersection(formats))}. '
                                    f'Not listed or retained ({len(absent)}) [{_label(absent)}].')
            errors, skipped = Counter(), 0
            queue = sorted(wanted & formats.keys())
            confirmed = None
            for index, issue in enumerate(queue):
                checkpoint()
                fmt = 'xlsx' if target == ESCROW and 'xlsx' in formats[issue] else None
                try:
                    _obtain(space, box, route, issue, format=fmt, force=True, listing=listing)
                except _UNAVAILABLE as exc:
                    if getattr(exc, 'code', '') in _FATAL:
                        warnings.append(f'{target} stopped at {issue}. Last accepted: {confirmed or "none"}. '
                                        f'Not attempted: {len(queue) - index - 1}.')
                        raise
                    _note_failure(failures, target, exc)
                    if getattr(exc, 'code', '') == 'http.origin_suspended':
                        skipped += 1
                    else:
                        errors[_failure(exc)] += 1
                else:
                    retained.add(issue)
                    confirmed = issue
            if skipped:
                warnings.append(f'{target} not attempted ({skipped}) due to http.origin_suspended.')
            warnings.extend(f'{target} acquisition failed ({count}): {reason}'
                            for reason, count in errors.most_common())
    missing = required - retained
    if missing:
        warnings.append(f'{target} unavailable issues ({len(missing)}) [{_label(missing)}]. '
                        f'Manual input: {_manual(space, target)}')
    elif not required and discover:
        warnings.append(f'{target} no reviewed releases found. Manual input: {_manual(space, target)}')


def _retained(space, target, cutoff, warnings):
    refs = space.inventory(target) + space.inventory(target, role='records')
    if target in _REVIEWED:
        observed = {ref.metadata['issue'] for ref in refs if ref.role == 'originals'}
        unsupported = _issues(target, cutoff, observed) - _REVIEWED[target]
        if unsupported:
            warnings.append(_unreviewed(target, unsupported))
    result, unavailable = set(), set()
    refs = [ref for ref in refs if _eligible(ref, (target,), cutoff)]
    if hasattr(space, 'store'):
        refs = _current(space, refs, warnings=warnings)
    for ref in refs:
        if hasattr(space, 'store'):
            state = space.store.probe(ref)
            if state == 'conflict':
                raise ValueError(f'Data-space member changed: {ref.relative_path}')
            if state == 'restorable':
                space.store.restore(ref)
            elif state == 'missing':
                unavailable.add(ref.metadata['issue'])
                continue
        result.add(ref.metadata['issue'])
    if unavailable:
        warnings.append(f'{target} incomplete local deliveries ({len(unavailable)}) [{_label(unavailable)}].')
    return result - unavailable


def prepare(space, *, cutoff: date, targets: tuple[str, ...], refresh: bool = False,
            checkpoint=None, observe=None, local=False, failures=None, as_of=None, network_targets=None) -> list[str]:
    """Keep accepted deliveries. Discard a failed coordinator before the next independent source."""
    warnings, pool = [], space._index_pool if getattr(space, '_execution_depth', 0) else {}
    failures = {} if failures is None else failures
    refresh = refresh or space.mode == 'refresh'
    check = checkpoint if checkpoint is not None else lambda: None
    check()
    active = set(targets_for(sheets_for('ru-macro')))
    # Resolve every local delivery before admitting network work. The retry
    # selection narrows publisher access only, never the evidence used in books.
    planned = []
    for target in dict.fromkeys(targets):
        if target in active:
            check()
            limit = issue_limit(target, cutoff, as_of)
            planned.append((target, limit, _retained(space, target, limit, warnings)))
    with ExitStack() as session:
        box = None
        for target, limit, retained in planned:
            check()
            route = space.routes.resolve(target)
            online = (not local and (network_targets is None or target in network_targets)
                      and space.network_allowed(target))
            try:
                if online and box is None:
                    box = session.enter_context(space.box(observer=observe))
                if target in _DATED:
                    _history(space, box if online else None, route, limit, retained,
                             refresh, pool, check, warnings, failures)
                    continue
                validate = getattr(space, 'reuse', 'missing') == 'validate'
                if online and (refresh or validate or not retained):
                    _obtain(space, box, route, None, force=True)
                    continue
            except _UNAVAILABLE as exc:
                _note_failure(failures, target, exc)
                state = 'not attempted' if getattr(exc, 'code', '') == 'http.origin_suspended' else 'acquisition failed'
                warnings.append(f'{target} {state} ({_failure(exc)})')
                if getattr(exc, 'code', '') in _FATAL:
                    session.close()
                    box = None
                    pool.clear()
            if not retained:
                warnings.append(f'{target} unavailable. Manual input: {_manual(space, target)}')
    return warnings
