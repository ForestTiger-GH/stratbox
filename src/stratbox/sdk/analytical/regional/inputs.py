"""Bind reviewed source formats to exact, versioned data-space deliveries."""
from __future__ import annotations

from dataclasses import replace
from functools import partial
from datetime import date
from pathlib import Path
import re

from stratbox.actions.products.regional_mart.periods.catalog import ESCROW, INDUSTRY, POPULATION
from stratbox.actions.products.regional_mart.periods.evidence import Source
from stratbox.actions.products.regional_mart.contracts import PREPARED_SCHEMA
from stratbox.domains.russia.fns.common.calendars import aligned
from stratbox.domains.russia.fns.methods.products.requirements import SERIES as REGISTERS
from stratbox.domains.russia.cbr.common.escrow import escrow_issue_slot, record_method
from stratbox.domains.russia.cbr.series.regional_finance import FINANCIAL_TABLES
from stratbox.domains.russia.cbr.common.workbooks import BOOKS
from stratbox.domains.russia.rosstat.common.population.editions import CHANNELS, LAYOUTS, OPERATIONAL
from stratbox.domains.russia.rosstat.common.population.records import MEMBERS, SCHEMAS, table_metadata
from stratbox.domains.russia.rosstat.methods.interpretation.regional_industry import INDUSTRY_EDITIONS

from stratbox.sdk.space.intake.recognition import native_issue
from stratbox.sdk.space.acquisition.records import regional_profile

_REVIEWED = {INDUSTRY: INDUSTRY_EDITIONS, **{
    key: frozenset(issue for target, issue in LAYOUTS if target == key) for key in CHANNELS}}

_SCHEMAS = {'source-observations.v1', 'regional-archive.v1', PREPARED_SCHEMA, SCHEMAS['regions']}


def _target(ref):
    meta = ref.metadata
    if meta.get('target') in CHANNELS:
        return POPULATION
    if ref.role == 'originals':
        return {('rosstat.socioeconomic_regions', 'regional_archive'): INDUSTRY,
                ('rosstat.population_municipalities.publications', 'population_workbook'): POPULATION}.get(
                    (meta.get('publication_id'), meta.get('asset_id')), meta.get('target'))
    return meta.get('target')


def _sheet(ref):
    return (_target(ref) in BOOKS and ref.role == 'records'
            and ref.metadata.get('profile_id') in ('cbr.sheet.native', 'cbr.industry.derived'))


def _description(ref):
    meta = ref.metadata
    target, issue = _target(ref), meta['issue'] or 'rolling'
    schema = meta.get('schema_id') or meta.get('schema', '')
    if _sheet(ref):
        schema = 'statistical_csv'
    if target in REGISTERS and ref.role == 'records' and meta.get('writer') == 'statistical_csv':
        schema = 'statistical_csv'
    if target == POPULATION and ref.role == 'records' and meta.get('tables'):
        schema = table_metadata(ref)['schema']
    name = meta.get('source_name') or meta.get('filename') or Path(ref.member).name
    if _sheet(ref) or target == POPULATION and ref.role == 'records' and meta.get('tables'):
        name = meta['record_names'][ref.member]
    if ref.role == 'originals':
        name = meta.get('member_filenames', {}).get(ref.member, name)
    day = None
    if '/rolling/' not in ref.prefix and target not in {POPULATION, INDUSTRY}:
        day = date.fromisoformat(meta.get('source_date') or issue)
    return target, schema, ref.role, name, issue, day, ''


def issue_limit(target, cutoff, as_of):
    # A reviewed index archive revises previous periods. Dated tables describe
    # their own issue only and need no later inputs to reconstruct a shorter axis.
    return as_of if target == INDUSTRY and as_of else cutoff


def _in_calendar(target, issue, cutoff):
    """Apply the same issue bounds before opening archives, scheduling or pinning inputs."""
    if target == INDUSTRY:
        return '2019-12' <= issue < cutoff.isoformat()[:7]
    if target in CHANNELS:
        return 2020 <= int(issue) <= cutoff.year
    day = date.fromisoformat(issue)
    if target == ESCROW:
        day = escrow_issue_slot(day)
    if target in REGISTERS:
        position = aligned(target, day)
        return position is not None and date(2020, 1, 1) <= position <= cutoff.replace(day=1)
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
        if target in CHANNELS and not issue:
            continue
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


def _eligible(ref, targets, cutoff, *, as_of=None):
    if ref.role not in {'originals', 'records'} or _target(ref) not in targets:
        return False
    if ref.role == 'records':
        if ref.metadata.get('target') in CHANNELS and ref.metadata.get('tables'):
            if ref.member != MEMBERS['regions']:
                return False
            table_metadata(ref)
        elif _target(ref) in REGISTERS and ref.metadata.get('writer') == 'statistical_csv':
            descriptor = ref.metadata.get('descriptor') or {}
            if (descriptor.get('kind') != 'native' or descriptor.get('target') != _target(ref)
                    or descriptor.get('issue') != ref.metadata.get('issue')):
                return False
        elif _sheet(ref):
            desc = ref.metadata.get('descriptor') or {}
            book = BOOKS[_target(ref)]
            table = desc.get('table', '')
            if (desc.get('target') != book.series or desc.get('issue') != ref.metadata.get('issue')
                    or desc.get('selection_id') != 'full'
                    or not (table in book.roles and desc.get('kind') == 'native'
                            or book.layout == 'X' and table.startswith('apk.')
                            and table[4:] in book.roles and desc.get('kind') == 'derived')):
                return False
            # Keep failures as edition evidence until ranking. Discarding an
            # ineligible correction here would resurrect a superseded issue.
        elif regional_profile(ref) not in _SCHEMAS:
            return False
        if not ref.member.endswith('.csv'):
            return False
    elif not ref.member.startswith('source.'):
        return False
    target, _, _, _, issue, day, _ = _description(ref)
    cutoff = issue_limit(target, cutoff, as_of)
    if target in _REVIEWED:
        return _in_calendar(target, issue, cutoff) and (ref.role != 'originals' or issue in _REVIEWED[target])
    return day is None or _in_calendar(target, day.isoformat(), cutoff)


def _admitted_table(ref):
    from stratbox.shared.data.space.statistical_csv import coverage_proof
    proof = coverage_proof(ref.metadata['descriptor'])
    return 'regional' in proof.eligible_uses and not proof.pending_controls


def _compatible_escrow(ref):
    """Legacy observations can claim modern semantics for a different survey basis."""
    meta = ref.metadata
    if (_target(ref) != ESCROW or ref.role != 'records'
            or (meta.get('schema_id') or meta.get('schema')) != 'source-observations.v1'):
        return True
    digest, layout = meta.get('source_sha256'), meta.get('escrow_layout')
    return bool(digest and layout and meta.get('escrow_method') == record_method(
        meta['issue'], digest, layout))


def validate_pinned(refs, targets, cutoff, as_of):
    if any(not _eligible(r, targets, cutoff, as_of=as_of) for r in refs):
        raise ValueError('Pinned input no longer matches the specified regional scope.')
    cuts, roles, representations = {}, set(), {}
    for ref in refs:
        if _target(ref) in BOOKS:
            key = (_target(ref), ref.metadata['issue'] or 'rolling')
            if representations.setdefault(key, _sheet(ref)) != _sheet(ref):
                raise ValueError('regional.conflicting_sheet_edition')
        if _sheet(ref):
            if not _admitted_table(ref):
                raise ValueError('regional.ineligible_sheet')
            d = ref.metadata['descriptor']
            key = (d['target'], d['issue'])
            role = key, d['table'].removeprefix('apk.')
            if cuts.setdefault(key, d['edition']) != d['edition'] or role in roles:
                raise ValueError('regional.conflicting_sheet_edition')
            roles.add(role)
    if any(not _compatible_escrow(r) for r in refs):
        raise ValueError('Pinned escrow observations require their original interpretation. '
                         'Start an unpinned run to interpret the original with current rules.')


def regional_population(space, cutoff, *, preview=False, warnings=None, bulletin_years=()):
    """Select by whole release, checking only the regional body on warm reads."""
    selected = []
    for choice in space.select_population(roles=("regions",)):
        if not _in_calendar(POPULATION, choice.issue, cutoff):
            continue
        if choice.target == OPERATIONAL and choice.issue in bulletin_years:
            continue
        if choice.regions_ref:
            selected.append(choice.regions_ref)
        elif preview and choice.restriction == "records_required" and choice.original:
            selected.append(choice.original)
        elif choice.restriction and warnings is not None:
            warnings.append(f'{POPULATION} {choice.issue}: {choice.restriction}.')
        elif choice.restriction == 'revision_conflict':
            raise ValueError(f'Conflicting population revisions for {choice.issue}.')
    return selected


def _select(space, targets, cutoff, pinned, as_of, bulletin_years=()):
    if pinned:
        refs = space.store.load_snapshot(pinned)
        validate_pinned(refs, targets, cutoff, as_of)
        return refs
    refs = [ref for target in targets if target != POPULATION for role in ('originals', 'records')
            for ref in space.inventory(target, role=role) if _eligible(ref, targets, cutoff, as_of=as_of)]
    if POPULATION in targets:
        refs.extend(regional_population(space, cutoff, bulletin_years=bulletin_years))
    return _current(space, refs)


def _bundle(ref):
    if _sheet(ref):
        return ref.role, _target(ref), ref.metadata['issue'], _carrier(ref)
    return ref.role, ref.prefix, ref.revision, ref.build


def _carrier(ref):
    if _sheet(ref):
        return ref.metadata['descriptor']['edition']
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
        group = groups.setdefault(key, {})
        score, siblings = group.get(_bundle(ref), (priority, []))
        siblings.append(ref)
        group[_bundle(ref)] = max(score, priority), siblings

    selected = []
    for key in sorted(groups):
        options = sorted(groups[key].values(), key=lambda item: item[0], reverse=True)
        members = options[0][1]
        # If both the published view and its retained object were lost, an
        # exact other representation can still serve the same source bytes.
        # Never roll back to a different revision or hide a changed file.
        digest = _carrier(members[0])
        # Only sibling tables from the chosen byte edition may share a release.
        sheets = [item for _, group in options for item in group if _sheet(item) and _carrier(item) == digest]
        blocked = set()
        if sheets:
            chosen = {}
            for item in sorted(sheets, key=lambda r: (r.metadata['descriptor']['kind'] == 'derived',
                                                       rank.get(r.key, 0))):
                table = item.metadata['descriptor']['table'].removeprefix('apk.')
                if _admitted_table(item):
                    chosen[table] = item
                else:
                    blocked.add(table)
            blocked.difference_update(chosen)
            if blocked and warnings is not None:
                warnings.append(f'{key[0]} {key[1]} pending worksheet checks: ' + ', '.join(sorted(blocked)))
            required = set(BOOKS[key[0]].roles)
            same = [group for _, group in options if group[0].role == 'originals' and _carrier(group[0]) == digest]
            if blocked or set(chosen) == required or not same:
                # A missing optional sheet can be rebuilt from identical bytes.
                # Failed semantic checks can never be bypassed via the original.
                members = list(chosen.values())
                if not members:
                    continue
            else:
                members = same[0]
        alternatives = [other for _, other in options
                        if digest and not blocked and not _sheet(other[0])
                        and other[0].role != members[0].role
                        and all(_carrier(r) == digest and _compatible_escrow(r) for r in other)]
        if any(not _compatible_escrow(r) for r in members):
            if warnings is not None:
                warnings.append(f'{key[0]} {key[1]} incompatible observations. '
                                'Reinterpretation requires the verified original.')
            if not alternatives:
                continue
            members, alternatives = alternatives[0], []
        if alternatives:
            states = {space.store.probe(r) for r in members}
            # Earlier financial records can lack evidence of the published measurement.
            # Prefer the verified workbook for the very same revision, never an older one.
            original = key[0] in FINANCIAL_TABLES and members[0].role == 'records' and not _sheet(members[0])
            if ('missing' in states or original) and 'conflict' not in states:
                for other in alternatives:
                    if all(space.store.probe(r) in {'ready', 'restorable'} for r in other):
                        if warnings is not None and 'missing' in states:
                            warnings.append(f'{key[0]} {key[1]} missing {members[0].role}. '
                                            f'Using verified {other[0].role} for the same source.')
                        members = other
                        break
        selected.extend(sorted(members, key=lambda v: (v.member,
                              v.metadata['descriptor']['table'] if _sheet(v) else '')))
    return tuple(selected)


def _open_table(space, ref):
    """Use the verified inverse only when this sheet is actually consumed."""
    return space.open_records(ref, profile=ref.metadata['profile_id'], selection='full',
                              purpose='regional')['dataset']


def sources(space, targets, cutoff, pinned, *, as_of=None, bulletin_years=()):
    refs = _select(space, targets, cutoff, pinned, as_of, bulletin_years)
    return bind_sources(space, refs, pinned=bool(pinned))


def bind_sources(space, refs, *, pinned):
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
        findings = tuple(ref.metadata.get('findings', ())) if target == ESCROW and role == 'records' else ()
        loader = partial(_open_table, space, ref) if _sheet(ref) else None
        bound.append((ref, Source(target, schema, role, name, issue, path,
                                  day, basis, ref.key, ref.sha256, findings, _carrier(ref) or '',
                                  open_table=loader)))
    complete = [(ref, item) for ref, item in bound if _bundle(ref) not in unavailable]
    # Currency checks and cumulative differences run once on the selected sibling set.
    combined, history = [], {}
    for _, item in complete:
        if item.open_table is None or item.target not in FINANCIAL_TABLES:
            combined.append(item)
        else:
            history.setdefault((item.target, item.issue, item.source_sha256), []).append(item)
    for siblings in history.values():
        combined.append(replace(siblings[0], siblings=tuple(siblings[1:])))
    return tuple(ref for ref, _ in complete), combined
