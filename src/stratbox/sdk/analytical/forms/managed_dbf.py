"""Plan managed DBF exports per publication. Local files never define the whole request."""
from __future__ import annotations

from dataclasses import dataclass, field
from itertools import product
import json
from pathlib import PurePosixPath

from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.data.dbf import DBFPreservationPolicy
from stratbox.shared.errors import StratboxError

from stratbox.sdk.space.acquisition.dbf import dbf_inventory, verified_readables
from stratbox.sdk.space.planning.resolution import Policy
from stratbox.sdk.analytical.forms.calendar import form_calendar, form_now
from stratbox.sdk.analytical.forms.reporting_forms_originals import FEED, local_publications, select_originals


def issue_policy(policy, asset_id, issue):
    """Fingerprint only overrides that affect this form and date."""
    return DBFPreservationPolicy(encoding=policy.encoding, encoding_basis=policy.encoding_basis,
        include_deleted=policy.include_deleted, overrides=tuple(item for item in policy.overrides
        if (item.asset_id, item.issue_id) == (asset_id, issue)))


def _members(space, refs):
    csv = {r.member: r for r in refs if r.member.endswith('.csv')}
    for companion in refs:
        if companion.member.endswith('.preservation.json'):
            ref = csv[companion.member.removesuffix('.preservation.json')]
            evidence = json.loads(space.store.read(companion, fallback=True))
            yield ref, companion, evidence


def required_originals(space, candidates, refs, *, save_originals=False, save_dbf=False, dry_run=False):
    """Require the carrier and/or all requested DBF bytes from this exact publication."""
    if not save_originals and not save_dbf:
        return ()
    if not refs:
        return None
    digest = refs[0].metadata['source_sha256']
    originals = {r.member: r for r in candidates if r.role == 'originals'
                 and r.metadata.get('source_sha256', r.sha256) == digest}
    wanted = []
    if save_originals or save_dbf and refs[0].metadata.get('format') == 'dbf':
        carrier = next((r for r in originals.values() if r.member.startswith('source.') and r.sha256 == digest), None)
        if not carrier:
            return None
        wanted.append(carrier)
    if save_dbf and refs[0].metadata.get('format') != 'dbf':
        for ref, _, evidence in _members(space, refs):
            name = evidence['encoding']['scope']['member'].replace('\\', '/').lower()
            dbf = originals.get('members/' + PurePosixPath(name).as_posix())
            if not dbf or dbf.sha256 != evidence['source']['sha256'] or dbf.size != evidence['source']['size']:
                return None
            wanted.append(dbf)
    for ref in wanted:
        state = space.store.probe(ref)
        if state == 'conflict':
            raise ValueError(f'Data-space member changed: {ref.relative_path}')
        if state == 'missing':
            return None
        if state == 'restorable' and not dry_run:
            space.store.restore(ref)
    return tuple(wanted)


def conversion_input(space, inventory, key, policy, *, digest, formats=None, save_originals=False,
                     save_dbf=False, dry_run=False):
    """Match one exact conversion plus all additional carrier obligations."""
    code, day = key
    effective = issue_policy(policy, 'form-0409' + code, day)
    refs = verified_readables(space, code, day, effective, source_sha256=digest, inventory=inventory,
                              dry_run=dry_run)
    if not refs or formats is not None and refs[0].metadata.get('format') not in formats:
        return (), ()
    extra = required_originals(space, inventory[key], refs, save_originals=save_originals,
                               save_dbf=save_dbf, dry_run=dry_run)
    return (refs, extra) if extra is not None else ((), ())


def _reuse_manifest(space, refs):
    meta = refs[0].metadata
    files = []
    for csv, companion, evidence in _members(space, refs):
        files.append({'source_dbf': evidence['encoding']['scope']['member'], 'csv_file': csv.member,
            'preservation_evidence': companion.member, 'csv_sha256': csv.sha256, 'csv_bytes': csv.size,
            'evidence_sha256': companion.sha256, 'records': evidence['csv']['records'],
            'physical_records': evidence['counts']['physical_records'], 'encoding': evidence['encoding']['effective'],
            'source_bytes': evidence['source']['size'], 'reused': True})
    return {'report_date': meta['issue'], 'form_code': meta['asset_id'].removeprefix('form-'),
            'files': files, 'status': 'processed', 'failures': [], 'acquisition_attempts': [],
            'source': {'sha256': meta['source_sha256'], 'format': meta.get('format'),
                       'filename': meta.get('filename'), 'discovery': 'registered_readables'},
            'dbf_inventory': fingerprint({r.member: r.sha256 for r in refs}),
            'reused': True, 'freshness': 'not_checked'}


def dbf_calendar(box, forms, exact, first, last, *, limit):
    """An explicit pair grid is finite. Ranges follow reviewed calendars where available."""
    codes = {code[-3:] for code in forms}
    if not codes:
        return set(), False
    if exact:
        if len(codes) * len(exact) > limit:
            raise ValueError('The selected publication count exceeds max_publications.')
        return set(product(codes, (day.isoformat() for day in exact))), True
    evaluated = form_now()
    expected, closed = set(), last is not None
    for code in sorted(codes):
        try:
            days, basis, _ = form_calendar(box, code, first, last or max(first, evaluated.date()), evaluated,
                                           open_end=last is None)
        except (KeyError, ValueError, StratboxError):
            closed = False
            continue
        expected.update((code, day) for day in days)
        closed = closed and basis.closed
        if len(expected) > limit:
            raise ValueError('The selected publication count exceeds max_publications.')
    return expected, closed


@dataclass
class ManagedSelection:
    listed: dict = field(default_factory=dict)
    reused: dict = field(default_factory=dict)
    invalid: dict = field(default_factory=dict)
    ambiguous: set = field(default_factory=set)
    expected: set = field(default_factory=set)
    closed: bool = False
    probe: bool = False
    report: object = None
    error: Exception | None = None

    @property
    def coordinates(self):
        return self.expected | self.listed.keys() | self.reused.keys() | self.ambiguous | self.invalid.keys()


def select_managed(context, query, forms, exact, first, last, formats, *, files, index, probe,
                   max_publications, policy, save_originals, save_dbf, conflicts=()):
    space = context.capture.space
    access = Policy.for_source(space, FEED.id)
    network, validate = access.online, access.needs_remote(True)
    selected = ManagedSelection(probe=probe and network)
    selected.expected, selected.closed = dbf_calendar(context.box, forms, exact, first, last, limit=max_publications)
    dates = {d.isoformat() for d in exact}
    codes = {form[-3:] for form in forms}

    def wanted(pair):
        code, day = pair
        return (not codes or code in codes) and (day in dates if dates else
                first.isoformat() <= day <= (last.isoformat() if last else '9999-12-31'))

    # A rejected manual coordinate cannot fall back to a previously accepted
    # revision, a listing or a direct probe. Other coordinates remain independent.
    blocked = {(code, day): reason for code, day, reason in conflicts if wanted((code, day))}
    for key, reason in blocked.items():
        if reason.startswith('selection.ambiguous_revision:'):
            selected.ambiguous.add(key)
        else:
            selected.invalid[key] = ValueError(reason)
    inventory = dbf_inventory(space)
    local = {(asset.asset_id[-3:], asset.issue_id): asset for asset in local_publications(context, files or {}).entries
             if asset.format in formats and wanted((asset.asset_id[-3:], asset.issue_id))}
    known = {key for key, refs in inventory.items() if wanted(key) and
             any(r.role == 'readables' and r.metadata.get('format') in formats for r in refs)}
    selected.expected.update(known | local.keys() | blocked.keys())
    if len(selected.expected) > max_publications:
        raise ValueError('The selected publication count exceeds max_publications.')
    if not validate:
        selected.listed.update(local)
        if context.mode != 'rebuild':
            for key in sorted(known - blocked.keys()):
                try:
                    digest = context.store.inspect_file(local[key].locator).identity.sha256 if key in local else None
                    refs, originals = conversion_input(space, inventory, key, policy, digest=digest,
                                                       formats=formats, save_originals=save_originals,
                                                       save_dbf=save_dbf)
                    if refs:
                        selected.reused[key] = (refs + originals, _reuse_manifest(space, refs))
                except (ValueError, OSError, StratboxError) as error:
                    selected.invalid[key] = error
    need = selected.expected - selected.listed.keys() - selected.reused.keys() - selected.invalid.keys() - selected.ambiguous
    if index is not None or network and (validate or not selected.closed or need):
        try:
            observed, ambiguous, selected.report = select_originals(context, query, originals_dir=None, index=index)
            for asset in observed:
                key = (asset.asset_id[-3:], asset.issue_id)
                if key not in blocked and wanted(key):
                    selected.listed.setdefault(key, asset)
            selected.ambiguous.update(key for key in ambiguous if wanted(key) and key not in blocked
                                      and key not in selected.reused and (validate or key not in local))
        except (RuntimeError, ValueError, OSError, StratboxError) as error:
            selected.error = error
    return selected
