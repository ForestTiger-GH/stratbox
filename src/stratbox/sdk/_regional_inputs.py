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


def _current(space, refs):
    """Choose one complete delivery per issue, identically in preview, preparation and selection."""
    rank = space.store.delivery_order(refs)
    # A re-delivered original supersedes its old children. Complete builds stay together.
    full_sources = {(r.metadata['target'], r.metadata.get('source_sha256') or r.sha256)
                    for r in refs if not r.metadata.get('period_selection')}
    groups = {}
    for ref in refs:
        target, schema, role, _, issue, day, _ = _description(ref)
        key = (target, 'rolling' if '/rolling/' in ref.prefix else day.isoformat() if day else issue)
        if ref.metadata.get('period_selection') and (target, ref.metadata.get('source_sha256')) in full_sources:
            continue
        priority = (int(schema != 'regional-archive.v1'),
                    rank.get(ref.key, 0), ref.revision, ref.build, role)
        bundle = ref.role, ref.prefix, ref.revision, ref.build
        if key in groups and groups[key][1] == bundle:
            groups[key][2].append(ref)
        elif key not in groups or priority > groups[key][0]:
            groups[key] = (priority, bundle, [ref])
    return tuple(ref for key in sorted(groups) for ref in sorted(groups[key][2], key=lambda v: v.member))


def sources(space, targets, cutoff, pinned):
    refs = _select(space, targets, cutoff, pinned)
    result = []
    for ref in refs:
        target, schema, role, name, issue, day, basis = _description(ref)
        result.append(Source(target, schema, role, name, issue, space.store.path(ref),
                             day, basis, ref.key, ref.sha256))
    return refs, result
