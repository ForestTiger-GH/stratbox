"""Bind reviewed source formats to exact, versioned data-space deliveries."""
from __future__ import annotations

from datetime import date
from pathlib import Path
import re

from stratbox.actions.products.regional_mart.catalog import ESCROW, INDUSTRY, POPULATION
from stratbox.actions.products.regional_mart.evidence import Source
from stratbox.actions.products.regional_mart.profile import PREPARED_SCHEMA
from stratbox.domains.cbr.common.escrow import escrow_issue_slot
from stratbox.domains.rosstat.methods.interpretation.population import POPULATION_EDITIONS
from stratbox.domains.rosstat.methods.interpretation.regional_industry import INDUSTRY_EDITIONS

from ._space_intake import native_issue

_REVIEWED = {INDUSTRY: INDUSTRY_EDITIONS, POPULATION: frozenset(map(str, POPULATION_EDITIONS))}

_SCHEMAS = {'source-observations.v1', 'regional-archive.v1', PREPARED_SCHEMA}


def _target(ref):
    meta = ref.metadata
    if ref.role == 'originals':
        return {('rosstat.socioeconomic_regions', 'regional_archive'): INDUSTRY,
                ('rosstat.population_municipalities.publications', 'population_workbook'): POPULATION}.get(
                    (meta.get('publication_id'), meta.get('asset_id')), meta.get('target'))
    return meta.get('target')


def _description(ref):
    meta = ref.metadata
    target, issue = _target(ref), meta['issue'] or 'rolling'
    schema = meta.get('schema_id') or meta.get('schema', '')
    name = meta.get('source_name') or meta.get('filename') or Path(ref.member).name
    if ref.role == 'originals':
        name = meta.get('member_filenames', {}).get(ref.member, name)
    day = None
    if '/rolling/' not in ref.prefix and target not in {POPULATION, INDUSTRY}:
        day = date.fromisoformat(meta.get('source_date') or issue)
    return target, schema, ref.role, name, issue, day, ''


def _in_calendar(target, issue, cutoff):
    """Apply the same issue bounds before opening archives, scheduling or pinning inputs."""
    if target == INDUSTRY:
        return '2019-12' <= issue < cutoff.isoformat()[:7]
    if target == POPULATION:
        return 2020 <= int(issue) <= cutoff.year
    day = date.fromisoformat(issue)
    if target == ESCROW:
        day = escrow_issue_slot(day)
    if target == 'fns.sme':
        return date(2019, 12, 1) <= day < cutoff.replace(day=1)
    first = date(2019, 2, 1) if target.endswith('issuance_0104a') else date(2020, 1, 1)
    return first <= day <= cutoff.replace(day=1)


def _reviewed_inputs(route, items, cutoff):
    """Diagnose unsupported Rosstat releases before opening their workbook or archive."""
    target = route.target
    patterns = {'year': r'[0-9]{4}', 'month': r'[0-9]{4}-[0-9]{2}', 'day': r'[0-9]{4}-[0-9]{2}-[0-9]{2}'}
    if route.partition not in patterns:
        return items, ()
    admitted, unsupported = [], set()
    for item in items:
        issue = native_issue(route, item.path.name)
        if not issue and re.fullmatch(patterns[route.partition], item.path.stem):
            issue = item.path.stem
        issue = issue or item.declared or (item.year if route.partition == 'year' else None)
        if issue and re.fullmatch(patterns[route.partition], issue):
            if not _in_calendar(target, issue, cutoff):
                continue
            if target in _REVIEWED and issue not in _REVIEWED[target]:
                unsupported.add(issue)
                continue
        admitted.append(item)
    return admitted, tuple(sorted(unsupported))


def _eligible(ref, targets, cutoff):
    if ref.role not in {'originals', 'records'} or _target(ref) not in targets:
        return False
    if ref.role == 'records':
        if (ref.metadata.get('schema_id') or ref.metadata.get('schema')) not in _SCHEMAS:
            return False
        if not ref.member.endswith('.csv'):
            return False
    elif not ref.member.startswith('source.'):
        return False
    target, _, _, _, issue, day, _ = _description(ref)
    if target in _REVIEWED:
        return _in_calendar(target, issue, cutoff) and (ref.role != 'originals' or issue in _REVIEWED[target])
    return day is None or _in_calendar(target, day.isoformat(), cutoff)


def _select(space, targets, cutoff, pinned):
    if pinned:
        refs = space.store.load_snapshot(pinned)
        if any(not _eligible(r, targets, cutoff) for r in refs):
            raise ValueError('Pinned input no longer matches the specified regional scope.')
        return refs
    refs = [ref for target in targets for role in ('originals', 'records')
            for ref in space.inventory(target, role=role) if _eligible(ref, targets, cutoff)]
    return _current(space, refs)


def _bundle(ref):
    return ref.role, ref.prefix, ref.revision, ref.build


def _carrier(ref):
    return ref.sha256 if ref.role == 'originals' else ref.metadata.get('source_sha256')


def _current(space, refs, *, warnings=None):
    """Choose one complete delivery per issue, identically in preview, preparation and selection."""
    rank = space.store.delivery_order(refs)
    # A re-delivered original supersedes its old children. Complete builds stay together.
    full_sources = {(_target(r), _carrier(r) or r.sha256)
                    for r in refs if not r.metadata.get('period_selection')}
    groups = {}
    for ref in refs:
        target, schema, role, _, issue, day, _ = _description(ref)
        key = (target, 'rolling' if '/rolling/' in ref.prefix else day.isoformat() if day else issue)
        if ref.metadata.get('period_selection') and (target, _carrier(ref)) in full_sources:
            continue
        priority = (int(schema != 'regional-archive.v1'),
                    rank.get(ref.key, 0), ref.revision, ref.build, role)
        groups.setdefault(key, {}).setdefault(_bundle(ref), (priority, []))[1].append(ref)

    selected = []
    for key in sorted(groups):
        options = sorted(groups[key].values(), key=lambda item: item[0], reverse=True)
        members = options[0][1]
        # If both the published view and its retained object were lost, an
        # exact other representation can still serve the same source bytes.
        # Never roll back to a different revision or hide a changed file.
        digest = _carrier(members[0])
        alternatives = [other for _, other in options[1:]
                        if digest and other[0].role != members[0].role
                        and all(_carrier(r) == digest for r in other)]
        if alternatives:
            states = {space.store.probe(r) for r in members}
            if 'missing' in states and 'conflict' not in states:
                for other in alternatives:
                    if all(space.store.probe(r) in {'ready', 'restorable'} for r in other):
                        if warnings is not None:
                            warnings.append(f'{key[0]} {key[1]} missing {members[0].role}. '
                                            f'Using verified {other[0].role} for the same source.')
                        members = other
                        break
        selected.extend(sorted(members, key=lambda v: v.member))
    return tuple(selected)


def sources(space, targets, cutoff, pinned):
    refs = _select(space, targets, cutoff, pinned)
    # Missing inputs can remain in the catalog after an unsuccessful
    # acquisition. Do not mix the surviving parts of an incomplete delivery
    # with a different build, and never relax a pinned selection.
    bound, unavailable = [], set()
    for ref in refs:
        target, schema, role, name, issue, day, basis = _description(ref)
        try:
            path = space.store.path(ref)
        except FileNotFoundError:
            if pinned:
                raise
            unavailable.add(_bundle(ref))
            continue
        bound.append((ref, Source(target, schema, role, name, issue, path,
                                  day, basis, ref.key, ref.sha256)))
    complete = [(ref, item) for ref, item in bound if _bundle(ref) not in unavailable]
    return tuple(ref for ref, _ in complete), [item for _, item in complete]
