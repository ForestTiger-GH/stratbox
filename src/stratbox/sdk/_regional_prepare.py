"""Acquire only missing, admitted regional inputs through the standard source actions."""
from __future__ import annotations

from collections import Counter, defaultdict
from contextlib import nullcontext
from dataclasses import replace
from datetime import date, timedelta

from stratbox.shared.data.materials.carriers import Material
from stratbox.shared.data.selection import IssueQuery
from stratbox.shared.errors.failures import ExecutionFailure

from ._regional_inputs import _eligible
from ._space_series import _obtain
from ._space_sources import OFFICES, invoke

_ISSUANCE = 'cbr.corporate_lending.issuance_0104a'
_ESCROW = 'cbr.project_finance.escrow'
_INDUSTRY = 'rosstat.socioeconomic_regions.industrial_production'
_POPULATION = 'rosstat.population_municipalities'
_DATED = frozenset((_ISSUANCE, 'cbr.corporate_lending.debt_0105a', _ESCROW,
                    'cbr.service_network.territorial_offices', 'fns.sme', 'fns.1yur',
                    _INDUSTRY, _POPULATION))
_UNAVAILABLE = (ExecutionFailure, ValueError, FileNotFoundError, TimeoutError, ConnectionError)


def _issues(target: str, cutoff: date) -> set[str]:
    """Supporting issues are distinct from the period displayed in each workbook."""
    boundary = cutoff.replace(day=1)
    if target == _POPULATION:
        return {str(year) for year in (2022, 2023, 2024) if date(year, 1, 1) <= boundary}
    if target == _INDUSTRY:
        return {issue for issue in ('2026-06', '2026-08') if issue < boundary.isoformat()[:7]}
    # December's derived annual flow requires all twelve months of 2019.
    first = date(2019, 2, 1) if target == _ISSUANCE else date(2020, 1, 1)
    result = set()
    while first <= boundary:
        stamp = first
        if target == 'fns.sme':
            stamp = (first - timedelta(days=1)).replace(day=10)
        result.add(stamp.isoformat())
        first = (first + timedelta(days=31)).replace(day=1)
    return result


def _listing(box, route, pool):
    """Fetch one index per publisher URL. Re-scan its bytes for each distinct series."""
    target = route.target
    definition = box.sources.source(target).publication
    locator = getattr(definition, 'locator', None)
    assets = (route.asset_id,) if route.partition in {'month', 'year'} else ()
    inputs = {'query': IssueQuery(mode='observed', asset_ids=assets)}
    if locator and locator in pool:
        inputs['index'] = pool[locator]
    checked = invoke(box, 'operation.source.check', inputs, target)
    if locator and isinstance(checked.get('evidence'), Material):
        pool[locator] = replace(checked['evidence'], source_id=None)
    return checked['listing']


def _failure(exc):
    if isinstance(exc, ExecutionFailure):
        if exc.outcome == 'cancelled':
            raise exc
        return exc.code
    return str(exc)[:180] or type(exc).__name__


def _manual(space, target):
    return space.incoming(target, create=False).relative_to(space.root).as_posix()


def _history(space, box, route, required, retained, refresh, pool, checkpoint):
    target = route.target
    wanted = required if refresh else required - retained
    warnings = []
    if wanted and space.network_allowed(target):
        try:
            listing = _listing(box, route, pool)
        except _UNAVAILABLE as exc:
            warnings.append(f'{target} index unavailable ({_failure(exc)})')
        else:
            checkpoint()
            formats = defaultdict(set)
            for entry in listing.entries:
                if entry.asset_id == route.asset_id:
                    formats[entry.issue_id].add(entry.format)
            errors = Counter()
            for issue in sorted(wanted & formats.keys()):
                checkpoint()
                # Prefer the spreadsheet. Early escrow vintages may only have HTML.
                fmt = 'xlsx' if target == _ESCROW and 'xlsx' in formats[issue] else None
                try:
                    _obtain(space, box, route, issue, format=fmt, force=True, listing=listing)
                except _UNAVAILABLE as exc:
                    errors[_failure(exc)] += 1
                else:
                    retained.add(issue)
            warnings.extend(f'{target} acquisition failed ({count}): {reason}'
                            for reason, count in errors.most_common(3))
    missing = sorted(required - retained)
    if missing:
        label = ', '.join(missing) if len(missing) <= 5 else f'{missing[0]} … {missing[-1]}'
        warnings.append(f'{target} unavailable issues ({len(missing)}) [{label}]. '
                        f'Manual input: {_manual(space, target)}')
    return warnings


def prepare(space, *, cutoff: date, targets: tuple[str, ...], refresh: bool = False,
            checkpoint=None, observe=None) -> list[str]:
    """Run after manual intake. Prior evidence survives a partial publisher outage."""
    warnings, pool = [], space._index_pool if getattr(space, "_execution_depth", 0) else {}
    refresh = refresh or space.mode == 'refresh'
    check = checkpoint if checkpoint is not None else lambda: None
    check()
    online = any(space.network_allowed(target) for target in targets)
    with (space.box(observer=observe) if online else nullcontext()) as box:
        for target in dict.fromkeys(targets):
            check()
            route = space.routes.resolve(target)
            refs = space.inventory(target) + space.inventory(target, role='records')
            if target != OFFICES:
                refs = tuple(ref for ref in refs if _eligible(ref, (target,), cutoff))
            if hasattr(space, 'store'):
                usable = []
                for ref in refs:
                    status = space.store.probe(ref)
                    if status == 'conflict':
                        raise ValueError(f'Data-space member changed: {ref.relative_path}')
                    if status == 'restorable':
                        space.store.restore(ref)
                    if status != 'missing':
                        usable.append(ref)
                refs = tuple(usable)
            if target in _DATED:
                warnings.extend(_history(space, box, route, _issues(target, cutoff),
                                         {ref.metadata['issue'] for ref in refs}, refresh, pool, check))
                continue
            # A live office table is a capture at the actual observation instant.
            # Never loop over past dates or assign the cutoff to the downloaded body.
            if target == OFFICES:
                current = any(ref.metadata.get('captured_on') == cutoff.isoformat() for ref in refs)
            elif route.partition == 'rolling' and target.startswith('cbr.'):
                current = bool(refs)
            else:
                continue
            validate = route.partition == 'rolling' and getattr(space, 'reuse', 'missing') == 'validate'
            if (refresh or validate or not current) and space.network_allowed(target):
                try:
                    _obtain(space, box, route, None, force=True)
                except _UNAVAILABLE as exc:
                    warnings.append(f'{target} acquisition failed ({_failure(exc)})')
                else:
                    continue
            if not refs:
                warnings.append(f'{target} unavailable. Manual input: {_manual(space, target)}')
    return warnings
