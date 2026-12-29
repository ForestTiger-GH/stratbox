"""Acquire the public carriers used by the national and regional Excel products.

The caller supplies a read-only originals directory and an empty scratch output.
Publisher bytes are never parsed into records or installed in that directory here.
"""
from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass
from datetime import date, timedelta
from hashlib import sha256
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import BadZipFile, ZipFile

from stratbox.actions.model.targets import FeedTarget
from stratbox.actions.products.regional_mart.periods.catalog import (
    ESCROW, INDUSTRY, POPULATION, sheets_for, targets_for,
)
from stratbox.domains.russia.cbr.common.workbooks import BOOKS
from stratbox.domains.russia.minfin.common.publications import FEDERAL_ASSETS, CONSOLIDATED_ASSETS, REGIONAL_ASSETS
from stratbox.domains.russia.rosstat.common.population.editions import OPERATIONAL, carrier_name
from stratbox.sdk.analytical.regional.prepare import _issues
from stratbox.sdk.space.acquisition.failures import session_failed, source_failure
from stratbox.sdk.space.acquisition.indexes import IndexPool
from stratbox.sdk.space.acquisition.sources import invoke, publisher_filename, source
from stratbox.sdk.space.api import DataSpace
from stratbox.sdk.space.intake.recognition import check_carrier
from stratbox.shared.data.selection import IssueQuery
from stratbox.shared.data.space.layout import relative_path
from stratbox.shared.data.space.publication import folder
from stratbox.shared.errors.failures import ExecutionFailure


KEP = 'rosstat.short_term_indicators'
FISCAL = tuple(a.source_id for a in (*FEDERAL_ASSETS, *CONSOLIDATED_ASSETS, *REGIONAL_ASSETS))
BANK = tuple(t for t in targets_for(sheets_for('ru-macro')) if t in BOOKS)
SCOPE = {
    'bank': tuple(t for t in BANK if BOOKS[t].rolling),
    'industries': tuple(t for t in BANK if not BOOKS[t].rolling),
    'escrow': (ESCROW,),
    'population': (POPULATION, OPERATIONAL),
    'national': (KEP,),
    'regions': (INDUSTRY,),
    'budget': FISCAL,
}
DEFAULT_FAMILIES = tuple(k for k in SCOPE if k != 'budget')
LIMIT = 96 * 1024**2
_REMOTE = (ExecutionFailure, ValueError, TimeoutError, ConnectionError, FileNotFoundError)
_INVALID = _REMOTE + (BadZipFile,)


@dataclass(frozen=True)
class Delivery:
    target: str
    issue: str
    status: str
    path: str = ''
    sha256: str = ''
    size: int = 0
    before: str = ''
    reason: str = ''


def _month(value):
    day = date.fromisoformat(value + '-01')
    if day.isoformat()[:7] != value or day.year < 2012:
        raise ValueError('Use YYYY-MM from 2012 onwards.')
    return day


def calendar(start, stop, families, *, today):
    """Inclusive observation months. Bank issues use the following boundary."""
    start, stop = _month(start), _month(stop)
    if stop < start or stop >= today.replace(day=1) or not families or set(families) - SCOPE.keys():
        raise ValueError('Select a nonempty scope and closed months in chronological order.')
    boundary = (stop + timedelta(days=31)).replace(day=1)
    first = (start + timedelta(days=31)).replace(day=1)
    months, cursor = [], start
    while cursor <= stop:
        months.append(cursor.isoformat()[:7])
        cursor = (cursor + timedelta(days=31)).replace(day=1)
    for family in dict.fromkeys(families):
        for target in SCOPE[family]:
            if family in ('bank', 'budget'):
                yield target, ('',)
            elif family in ('industries', 'escrow'):
                lower = first
                if target.endswith('issuance_0104a') and start == date(2019, 12, 1):
                    lower = date(2019, 2, 1)
                yield target, tuple(sorted(i for i in _issues(target, boundary)
                                           if date.fromisoformat(i) >= lower))
            elif family == 'population':
                lower = start.year + 1
                yield target, tuple(str(y) for y in range(lower, boundary.year + 1)
                                     if target != OPERATIONAL or y >= 2020)
            else:
                yield target, tuple(months)


def _leaf(box, route, issue, fmt):
    target = route.target
    if target in (POPULATION, OPERATIONAL):
        return carrier_name(target, issue, fmt)
    if target == KEP:
        return issue + '.xlsx'
    if target == INDUSTRY:
        return f'info-stat-{issue[5:]}-{issue[:4]}.{fmt}'
    if target in FISCAL:
        return route.slot + '.xlsx'
    if target == ESCROW:
        return date.fromisoformat(issue).strftime('%d%m%Y') + '.' + fmt
    if target in BOOKS and BOOKS[target].rolling:
        leaf = publisher_filename(box.sources.source(target).publication.locator)
        return leaf or BOOKS[target].stem + '.' + fmt
    stem = {'C07': '01_05_A_Debt_corp_', 'C08': '01_04_A_New_loans_corp_'}[BOOKS[target].code]
    return stem + issue.replace('-', '') + '.xlsx'


def _candidates(space, box, route, issue):
    parent = folder(space.routes, route)
    result = {}
    for fmt in ('xlsx', 'zip', 'rar', 'html'):
        if fmt not in route.formats:
            continue
        leaf = relative_path(_leaf(box, route, issue, fmt))
        if '/' in leaf or leaf.startswith('.') or Path(leaf).suffix.lower() != '.' + fmt:
            raise ValueError('Invalid source filename.')
        result[fmt] = relative_path(parent + '/' + leaf)
    if not result:
        raise ValueError(f'No admissible format for {route.target}')
    return result


def _verify(target, issue, fmt, data):
    if not data or len(data) > LIMIT:
        raise ValueError('Empty or oversized publication.')
    check_carrier(target, fmt, data, issue=issue)
    if fmt in ('xlsx', 'zip'):
        with ZipFile(BytesIO(data)) as archive:
            items = archive.infolist()
            if (not items or len(items) > 20000 or len({i.filename for i in items}) != len(items)
                    or sum(i.file_size for i in items) > 1024**3 or any(i.flag_bits & 1 for i in items)
                    or fmt == 'xlsx' and '[Content_Types].xml' not in archive.namelist()
                    or archive.testzip() is not None):
                raise ValueError('Invalid or damaged archive.')
    if fmt == 'html' and (target != ESCROW or b'<table' not in data.lower()):
        raise ValueError('Expected a published survey table.')


def _existing(root, candidates, target, issue):
    matches = []
    for fmt, name in candidates.items():
        path = root / name
        if path.resolve() != path or path.is_symlink():
            raise ValueError('Redirected original.')
        if path.parent.is_dir() and any(
                p.name.casefold() == path.name.casefold() and p.name != path.name for p in path.parent.iterdir()):
            raise ValueError('Conflicting filename case.')
        if path.exists():
            if not path.is_file() or path.stat().st_size > LIMIT:
                raise ValueError('Invalid retained publication.')
            data = path.read_bytes()
            try:
                _verify(target, issue, fmt, data)
            except _INVALID as exc:
                return Delivery(target, issue, 'invalid_retained', name, reason=source_failure(exc))
            matches.append(Delivery(target, issue, 'retained', name, sha256(data).hexdigest(), len(data)))
    if len(matches) > 1:
        raise ValueError('Multiple retained formats require review.')
    return matches[0] if matches else None


def _index(box, route, pool):
    if route.partition == 'rolling':
        return None, {}
    if route.partition in {'month', 'year'}:
        query = IssueQuery(mode='observed', asset_ids=(route.asset_id,))
        checked = invoke(box, 'operation.source.check', {'query': query}, FeedTarget(route.publication_id))
    else:
        checked = pool.check_action(box, route.target, IssueQuery(mode='observed'), invoke)
    listing = checked['listing']
    formats = defaultdict(set)
    for entry in listing.entries:
        if entry.asset_id == route.asset_id:
            formats[entry.issue_id].add(entry.format)
    return listing, formats


def _failure(target, issue, exc, phase):
    if session_failed(exc):
        raise exc
    reason = source_failure(exc)
    return Delivery(target, issue, phase + '_failed', reason=reason)


def _batch(space, box, pool, wanted, root, stage, refresh, preview, budget):
    reserved = {}
    used = 0
    for target, issues in wanted:
        route = space.routes.resolve(target, purpose='originals')
        listing = formats = failure = None
        for issue in issues:
            candidates = _candidates(space, box, route, issue)
            for path in candidates.values():
                owner = reserved.setdefault(path.casefold(), (target, issue))
                if owner != (target, issue):
                    raise ValueError(f'Conflicting source paths for {owner} and {(target, issue)}.')
            previous = _existing(root, candidates, target, issue)
            if previous and (previous.status == 'invalid_retained' or not refresh and route.partition != 'rolling'):
                yield previous
                continue
            if formats is None and failure is None:
                try:
                    listing, formats = _index(box, route, pool)
                except _REMOTE as exc:
                    failure = _failure(target, issue, exc, 'index')
            if failure:
                yield Delivery(target, issue, failure.status, reason=failure.reason)
                continue
            fmt = next((f for f in candidates if not issue or f in formats.get(issue, ())), None)
            if not fmt:
                yield Delivery(target, issue, 'not_listed', reason='No matching publication on the selected index.')
                continue
            name = candidates[fmt]
            if previous and previous.path != name:
                yield Delivery(target, issue, 'format_changed', name, reason='Review existing carrier before replacement.')
                continue
            if preview:
                yield Delivery(target, issue, 'planned', name, before=previous.sha256 if previous else '')
                continue
            try:
                item = source(box, target, route, issue, None, None, fmt, None,
                              listing=listing, pool=pool, decode=False)
                data = item.material.data
                if (issue and item.issue != issue) or item.format != fmt:
                    raise ValueError('Unexpected publication selection.')
                _verify(target, issue, fmt, data)
            except _INVALID as exc:
                yield _failure(target, issue, exc, 'download')
                continue
            digest = sha256(data).hexdigest()
            if previous and digest == previous.sha256:
                yield previous
                continue
            if used + len(data) > budget:
                yield Delivery(target, issue, 'budget', name, reason='Split the request into smaller date ranges.')
                continue
            out = stage / name
            out.parent.mkdir(parents=True, exist_ok=True)
            with out.open('xb') as stream:
                stream.write(data)
            if sha256(out.read_bytes()).hexdigest() != digest:
                raise OSError('Staged publication differs from the accepted bytes.')
            used += len(data)
            yield Delivery(target, issue, 'revised' if previous else 'new', name,
                           digest, len(data), previous.sha256 if previous else '')


def collect_originals(originals, staging, *, start='2019-12', stop=None, families=DEFAULT_FAMILIES,
                      today=None, refresh=False, preview=True, budget=768 * 1024**2, progress=None):
    """Return one decision per request. Never initialise a managed space inside a corpus."""
    from datetime import datetime, timezone
    today = today or datetime.now(timezone(timedelta(hours=3))).date()
    stop = stop or (today.replace(day=1) - timedelta(days=1)).isoformat()[:7]
    wanted = tuple(calendar(start, stop, families, today=today))
    root, stage = Path(originals).absolute(), Path(staging).absolute()
    if (root.resolve() != root or stage.resolve() != stage or not root.is_dir() or not stage.is_dir()
            or stage.is_relative_to(root) or root.is_relative_to(stage) or any(stage.iterdir())
            or type(budget) is not int or budget < 1 or type(preview) is not bool or type(refresh) is not bool):
        raise ValueError('Supply distinct, direct originals and empty staging directories and a positive byte budget.')
    total = sum(len(issues) for _, issues in wanted)
    deliveries = []
    with TemporaryDirectory(prefix='stratbox-', dir=stage.parent) as tmp:
        with DataSpace.open(Path(tmp) / 'space', network='registered', provider_discovery=False) as space:
            with space.box() as box:
                pool = IndexPool()
                try:
                    for item in _batch(space, box, pool, wanted, root, stage, refresh, preview, budget):
                        deliveries.append(item)
                        if progress:
                            progress(item, len(deliveries), total)
                finally:
                    pool.close()
    return tuple(deliveries)
