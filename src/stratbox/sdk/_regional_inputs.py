"""Bind reviewed source formats to exact, versioned data-space deliveries."""
from __future__ import annotations

from datetime import date, timedelta
from pathlib import Path

from stratbox.actions.products.regional_mart.catalog import BANK, INDUSTRY, POPULATION
from stratbox.actions.products.regional_mart.evidence import Source
from stratbox.actions.products.regional_mart.profile import PREPARED_SCHEMA

_SCHEMAS = {'source-observations.v1', 'cbr.bank-offices.wide.v1', 'regional-archive.v1', PREPARED_SCHEMA}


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
    elif target == BANK and schema == 'cbr.bank-offices.wide.v1':
        name = 'offices.csv'
    basis, day = '', None
    if target == BANK:
        for field, role in (('official_as_of', 'as_of'), ('source_date', 'archive'), ('captured_on', 'capture')):
            if meta.get(field):
                basis, day = role, date.fromisoformat(meta[field])
                break
        if not day:
            from datetime import datetime, timezone
            stamp = datetime.fromisoformat(issue.replace('Z', '+00:00'))
            if not stamp.tzinfo:
                raise ValueError('Bank office snapshots require an explicit date or capture clock.')
            basis, day = 'capture', stamp.astimezone(timezone(timedelta(hours=3))).date()
    elif '/rolling/' not in ref.prefix and target not in {POPULATION, INDUSTRY}:
        day = date.fromisoformat(meta.get('source_date') or issue)
    return target, schema, ref.role, name, issue, day, basis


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
    if target == INDUSTRY:
        return '2019-12' <= issue < cutoff.isoformat()[:7]
    if target == POPULATION:
        return 2020 <= int(issue) <= cutoff.year
    if day is None:
        return True
    if target == BANK:
        return date(2019, 1, 1) <= day <= cutoff
    if target == 'fns.sme':
        return date(2019, 12, 1) <= day < cutoff.replace(day=1)
    first = date(2019, 2, 1) if target.endswith('issuance_0104a') else date(2020, 1, 1)
    return first <= day <= cutoff.replace(day=1)


def _select(space, targets, cutoff, pinned):
    if pinned:
        refs = space.store.load_snapshot(pinned)
        if any(not _eligible(r, targets, cutoff) for r in refs):
            raise ValueError('Pinned input no longer matches the specified regional scope.')
        return refs
    refs = [r for role in ('originals', 'records') for r in space.store.list(role)
            if _eligible(r, targets, cutoff)]
    rank = space.store.delivery_order(refs)
    # A re-delivered original supersedes its old children. Complete builds stay together.
    full_sources = {(r.metadata['target'], r.metadata.get('source_sha256') or r.sha256)
                    for r in refs if not r.metadata.get('period_selection')}
    groups = {}
    for ref in refs:
        target, schema, role, _, issue, day, basis = _description(ref)
        key = (target, 'rolling' if '/rolling/' in ref.prefix else day.isoformat() if day else issue)
        if ref.metadata.get('period_selection') and (target, ref.metadata.get('source_sha256')) in full_sources:
            continue
        priority = (int(basis == 'as_of'), int(schema != 'regional-archive.v1'),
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
