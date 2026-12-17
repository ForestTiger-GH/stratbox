"""Physical exports of Bank of Russia form publications for Tabularium."""
from collections import defaultdict
from dataclasses import dataclass, field
from datetime import date
from itertools import product
import json
from pathlib import PurePosixPath
import re

from stratbox.shared.data.archives import ArchiveMemberSelection
from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.data.dbf import DBFEncodingOverride, DBFPreservationPolicy
from stratbox.shared.data.materials.carriers import Material
from stratbox.shared.data.publications import PublicationAsset
from stratbox.shared.data.selection import IssueQuery
from stratbox.shared.errors import StratboxError
from stratbox.shared.errors.failures import error_code

from .._space_sources import asset_filename
from ._retained import retained_materials
from ._parallel import parallelism
from ._measurements import phase
from ._managed_dbf import issue_policy, select_managed
from ._dbf_plan import RETAIN_MEMBERS
from ._dbf_replay import export_path, inventory_path, remember_export, remember_members, reopen_export, reopen_members
from ._file_originals import RETAIN_FILE, retained_material
from ._reporting_forms_originals import (
    FEED as _FEED, FORMATS as _FORMATS, direct_asset, receive_original,
    reopen_original, select_originals, source_key,
)


_DBF_MEMBERS = ArchiveMemberSelection(suffixes=('.dbf',), allow_empty=False)
_PUBLICATIONS = 'publications'
_DATES = 'requested_dates'
_FORMS = 'requested_forms'
_MEMBERS = 'dbf_members'


def _asset_id(value):
    token = str(value).strip().removeprefix('form-')
    if re.fullmatch(r'0409[0-9]{3}', token):
        token = token[4:]
    if not re.fullmatch(r'[0-9]{3}', token):
        raise ValueError(f'Invalid regulatory form code {value!r}.')
    return 'form-0409' + token


def _day(value):
    return date.fromisoformat(str(value))


def _months(start, end):
    first = start.year * 12 + start.month - 1 + (start.day != 1)
    last = end.year * 12 + end.month - 1
    return tuple(date(month // 12, month % 12 + 1, 1).isoformat() for month in range(first, last + 1))


def _source_key(asset):
    return source_key(asset.asset_id[-3:], asset.issue_id)


def _coordinate(code, day):
    return f'{day}/form-0409{code}'


def _member_key(form, name):
    return f'{form.asset.issue_id}/{form.asset.asset_id}/{name}'


def _member_name(form, material):
    metadata = getattr(material, 'metadata', {})
    return str(metadata.get('member') or metadata.get('filename') or asset_filename(form.asset))


def _csv_name(name):
    path = PurePosixPath(name.replace('\\', '/'))
    if path.is_absolute() or '..' in path.parts or path.suffix.casefold() != '.dbf':
        raise ValueError(f'Invalid DBF archive member path {name!r}.')
    return PurePosixPath(*(part.lower() for part in path.parts)).with_suffix('.csv').as_posix()


def _manifest(value):
    return Material((json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2) + '\n').encode(),
                    media_type='application/json')


def _diagnostic(error, result=None, *, preferred=()):
    occurrence = getattr(error, 'diagnostic', None)
    diagnostics = result.diagnostics if result is not None else ()
    if diagnostics:
        occurrence = next((item for item in diagnostics if item.code.startswith(preferred)),
                          occurrence or diagnostics[0])
    return {'code': occurrence.code if occurrence is not None else error_code(error),
            **({'diagnostic_ref': occurrence.diagnostic_id, 'action': occurrence.location.action_id,
                'context': dict(occurrence.context), 'diagnostics': list(dict.fromkeys(item.code for item in diagnostics))}
               if occurrence is not None else {}),
            'message': str(error)[:2048]}


@dataclass
class _FormExport:
    asset: PublicationAsset
    material: object = None
    reference: object = None
    evidence: object = None
    status: str = 'failed'
    reused_members: int = 0
    reused_inventory: bool = False
    alternatives: tuple = ()
    manifest: dict = field(default_factory=dict)
    exported: dict = field(default_factory=dict)

    def __post_init__(self):
        self.manifest.update(report_date=self.asset.issue_id, form_code=self.asset.asset_id.removeprefix('form-'),
                             files=[], failures=[], acquisition_attempts=[])

    @property
    def local(self):
        return self.asset.metadata['discovery'] == 'caller_local'

    def receive(self, result):
        result.require()
        self.material = result.output('material')
        if self.local:
            self.material, self.reference = retained_material(result)
            if not self.material.assessment.complete:
                raise RuntimeError('Local source attribution is incomplete.')
        else:
            self.reference = result.output('reference')
            self.evidence = result.output('evidence')
            if (not result.output('assessment').complete or result.output('receipt').status != 'confirmed'
                    or result.output('inspection').format != self.asset.format):
                raise RuntimeError('The selected original lacks confirmed physical admission.')

    def source(self):
        identity = self.material.identity
        value = {'source_id': self.asset.source_id, 'issue_id': self.asset.issue_id,
                 'asset_id': self.asset.asset_id, 'format': self.asset.format,
                 'sha256': identity.sha256, 'bytes': identity.size,
                 'discovery': self.asset.metadata['discovery']}
        if self.local:
            value['filename'] = asset_filename(self.asset)
        else:
            value['url'] = self.asset.locator
            if self.evidence is not None:
                value['http_status'] = self.evidence.status_code
        self.manifest['source'] = value

    def failure(self, error, *, result=None, member=None):
        diagnostic = _diagnostic(error, result)
        self.manifest['failures'].append({**diagnostic, **({'source_dbf': member} if member else {})})

    def retain_export(self, result, name, csv_name):
        result.require()
        csv_ref, evidence_ref = result.output('csv_reference'), result.output('evidence_reference')
        receipts = result.output('receipts')
        if (not result.output('physical_assessment').complete or len(receipts) != 2
                or any(receipt.status != 'confirmed' for receipt in receipts)
                or {receipt.effect_id for receipt in receipts} != {csv_ref.effect_id, evidence_ref.effect_id}):
            raise RuntimeError('CSV and its preservation evidence require two confirmed write receipts.')
        self.add_export(name, csv_name, csv_ref, evidence_ref, dict(result.output('summary')))

    def add_export(self, name, csv_name, csv_ref, evidence_ref, summary):
        evidence_name = csv_name + '.preservation.json'
        self.exported.update({csv_name: csv_ref, evidence_name: evidence_ref})
        self.manifest['files'].append({'source_dbf': name, 'csv_file': csv_name,
            'preservation_evidence': evidence_name, 'csv_sha256': csv_ref.identity.sha256,
            'csv_bytes': csv_ref.identity.size, 'evidence_sha256': evidence_ref.identity.sha256,
            'receipt_ids': [csv_ref.effect_id, evidence_ref.effect_id], **summary})


def _receive_all(context, forms, retained, window, unavailable=None):
    jobs = []
    snapshot = context.box.overlay(RETAIN_FILE) if any(form.local for form in forms) else None
    destination = context.workspace / 'retained' / 'dbf' / 'originals'

    def job(form):
        action, kwargs = receive_original(context, form.asset, retained.get(_source_key(form.asset)),
                                          destination, snapshot=snapshot)
        return form, action, kwargs

    for form in forms:
        cached = retained.get(_source_key(form.asset))
        if not form.local and context.mode in {'offline', 'rebuild'}:
            if cached is None:
                reason = (unavailable or {}).get(_source_key(form.asset), 'retained_original_unavailable')
                if reason in {'retained_original_unavailable', 'retained_file_missing'}:
                    form.status = 'missing'
                    reason = 'dbf.original_not_retained'
                form.manifest['failures'].append({'code': reason,
                    'message': 'No verified retained copy exists for the selected publication.'})
            else:
                try:
                    form.material = reopen_original(context, cached, form.asset)
                    form.reference = cached.reference
                    form.evidence = cached.acquisition.evidence
                    form.manifest['reopened'] = True
                except (RuntimeError, ValueError, OSError, StratboxError) as error:
                    form.failure(error)
            continue
        jobs.append(job(form))
    while jobs:
        following = []
        with context.completed(jobs, window=window) as results:
            for form, result in results:
                try:
                    form.receive(result)
                except (RuntimeError, ValueError, OSError, StratboxError) as error:
                    form.material = None
                    diagnostic = _diagnostic(error, result, preferred=('http.', 'material.', 'storage.'))
                    form.manifest['acquisition_attempts'].append({'locator': form.asset.locator,
                        'format': form.asset.format, **diagnostic})
                    if any(item.code == 'http.not_found' for item in result.diagnostics):
                        if form.alternatives:
                            next_format, *following_formats = form.alternatives
                            try:
                                form.asset = direct_asset(context, form.asset.asset_id[-3:],
                                                          form.asset.issue_id, next_format)
                                form.alternatives = tuple(following_formats)
                                following.append(job(form))
                            except (RuntimeError, ValueError, OSError, StratboxError) as fallback_error:
                                form.failure(fallback_error)
                            continue
                        form.status = 'missing'
                    form.manifest['failures'].append(diagnostic)
        jobs = following
    for form in forms:
        if form.material is not None:
            form.source()


def _unpack_all(context, forms, window, max_bytes, max_members):
    located, inventory_paths, jobs = {}, {}, []
    member_count = member_bytes = 0
    inventory_closed = all(form.material is not None for form in forms)
    snapshot = context.box.overlay(RETAIN_MEMBERS)
    context.expect(_MEMBERS, (), source='verified_dbf_member_inventory', closed=False, required=False, phase='rendering')

    def account(form, sizes):
        nonlocal member_count, member_bytes
        member_count += len(sizes)
        member_bytes += sum(size for _, size in sizes)
        if member_count > max_members:
            raise ValueError('The selected DBF member count exceeds max_dbf_members.')
        if member_bytes > max_bytes:
            raise ValueError('The selected unpacked DBF bytes exceed max_archive_bytes.')
        context.expect(_MEMBERS, (_member_key(form, name) for name, _ in sizes),
                       source='verified_dbf_member_inventory', closed=False, required=False, phase='rendering')

    def admitted(form, inventory, members):
        selected = tuple(item for item in inventory.members if item.disposition == 'verified')
        account(form, tuple((item.name, item.size) for item in selected))
        form.manifest['excluded_archive_members'] = [item.name for item in inventory.members
                                                     if item.disposition == 'excluded']
        located[form.asset.issue_id, form.asset.asset_id] = members
        return selected

    for form in forms:
        if form.material is None:
            continue
        if form.asset.format == 'dbf':
            located[form.asset.issue_id, form.asset.asset_id] = (form.material,)
            account(form, ((_member_name(form, form.material), form.material.identity.size),))
        else:
            key = _source_key(form.asset)
            path = inventory_path(context, key, form.material.identity, form.asset.format, _DBF_MEMBERS)
            cached = reopen_members(context, path, key, form.material.identity, form.asset.format, max_bytes)
            if cached is not None:
                admitted(form, *cached)
                form.reused_inventory = True
                form.manifest['member_inventory_reused'] = True
                continue
            inventory_paths[key] = path
            destination = context.workspace / 'retained' / 'dbf' / 'members' / fingerprint(
                (key, form.material.identity))
            jobs.append((form, RETAIN_MEMBERS.id, {'snapshot': snapshot,
                'inputs': {'material': form.material, 'selection': _DBF_MEMBERS,
                           'destination': context.relative(destination)},
                'parameters': {'window': window, 'max_packed_bytes': min(max_bytes, form.material.identity.size),
                               'max_unpacked_bytes': max_bytes}}))
    with context.completed(jobs, window=window) as results:
        for form, result in results:
            try:
                if 'members' not in result.outputs:
                    result.require()
                inventory = result.output('inventory')
                if inventory.format != form.asset.format or not result.output('assessment').complete:
                    raise RuntimeError('The unpacked archive format or verified member set differs from the submission.')
                members = tuple(result.output('members'))
                selected = tuple(item for item in inventory.members if item.disposition == 'verified')
                failed_members = []
                for outcome in result.output('outcomes'):
                    if outcome.outcome != 'succeeded':
                        failure = {'code': 'dbf.member_retention_failed',
                            'source_dbf': selected[outcome.ordinal].name, 'outcome': outcome.outcome,
                            'diagnostic_refs': list(outcome.diagnostic_refs)}
                        form.manifest['failures'].append(failure)
                        failed_members.append(failure)
            except (RuntimeError, ValueError, OSError, StratboxError) as error:
                inventory_closed = False
                form.failure(error, result=result)
                continue
            admitted(form, inventory, members)
            for failure in failed_members:
                context.record(_member_key(form, failure['source_dbf']), group=_MEMBERS, status='failed',
                    diagnostic=failure['code'], detail=failure)
            remember_members(inventory_paths[_source_key(form.asset)], result, len(selected))
    context.expect(_MEMBERS, (), source='verified_dbf_member_inventory', closed=inventory_closed,
                   required=False, phase='rendering')
    return located, member_count


def _export_jobs(context, forms, located, policy):
    for form in forms:
        coordinate = form.asset.issue_id, form.asset.asset_id
        dbfs = located.get(coordinate, ())
        names, outputs = set(), []
        if not dbfs:
            continue
        try:
            for dbf in dbfs:
                name = _member_name(form, dbf)
                csv_name = _csv_name(name)
                if csv_name.casefold() in names:
                    raise ValueError(f'Output path collision after path normalization for {name!r}.')
                names.add(csv_name.casefold())
                outputs.append((dbf, name, csv_name))
        except ValueError as error:
            form.failure(error)
            for dbf in dbfs:
                context.record(_member_key(form, _member_name(form, dbf)), group=_MEMBERS, status='failed',
                    diagnostic='dbf.export_member_path_invalid', detail=str(error))
            continue
        for dbf, name, csv_name in outputs:
            # A change in one member's override must not invalidate other exports.
            member_policy = DBFPreservationPolicy(encoding=policy.encoding, encoding_basis=policy.encoding_basis,
                overrides=tuple(item for item in policy.overrides if (item.asset_id, item.issue_id, item.member)
                                == (form.asset.asset_id, form.asset.issue_id, name)))
            source = _source_key(form.asset)
            # Preservation evidence binds even byte-identical members to their enclosing revision.
            source_sha256 = form.reference.identity.sha256
            replay_path = export_path(context, source, name, dbf.identity, member_policy, source_sha256)
            reused = reopen_export(context, replay_path, source, name, dbf.identity, member_policy, source_sha256)
            if reused is not None:
                form.add_export(name, csv_name, *reused)
                form.reused_members += 1
                context.record(_member_key(form, name), group=_MEMBERS)
                continue
            destination = context.workspace / 'retained' / 'dbf' / 'csv' / fingerprint(
                (source, name, dbf.identity, member_policy, source_sha256))
            yield ((form, name, csv_name, replay_path), 'operation.dbf.export_csv', {'inputs': {'material': dbf,
                'policy': member_policy, 'destination': context.relative(destination)}, 'parameters': {'placement': 'staged'}})


def _save_inputs(context, forms, located, *, save_originals, save_dbf):
    for form in forms:
        if form.reference is None or form.material is None:
            continue
        source = form.reference
        asset = form.asset
        retain = save_originals or save_dbf and asset.format == 'dbf'
        members = {f'source.{asset.format}': source} if retain else {}
        member_filenames = {}
        if save_dbf and asset.format != 'dbf' and not form.manifest['failures']:
            for material in located.get((asset.issue_id, asset.asset_id), ()):
                name = _member_name(form, material)
                path = 'members/' + PurePosixPath(_csv_name(name)).with_suffix('.dbf').as_posix()
                if path in members:
                    raise ValueError(f'Conflicting DBF original members: {name}')
                members[path] = material
                member_filenames[path] = PurePosixPath(name.replace('\\', '/')).name
        if members:
            context.capture.group(_FEED.id, asset.issue_id, members, role='originals',
                asset_id=asset.asset_id, source=source,
                metadata={'filename': asset_filename(asset), 'format': asset.format,
                          'member_filenames': member_filenames})


def _save_readables(context, form, policy):
    # Both files are mandatory. Never commit a partial conversion as a complete issue.
    members = {}
    for entry in form.manifest['files']:
        name = entry['csv_file']
        path = 'tables/' + name.removeprefix('tables/')
        if path in members:
            raise ValueError(f'Conflicting CSV member names: {name}')
        members[path] = form.exported[name]
        members[path + '.preservation.json'] = form.exported[entry['preservation_evidence']]
    asset = form.asset
    effective = issue_policy(policy, asset.asset_id, asset.issue_id)
    form.manifest['dbf_inventory'] = fingerprint({name: value.identity.sha256 for name, value in members.items()})
    context.capture.group(_FEED.id, asset.issue_id, members, role='readables',
        basis=fingerprint(('dbf-csv.v1', form.reference.identity.sha256, effective)),
        asset_id=asset.asset_id, source=form.reference,
        metadata={'filename': asset_filename(asset), 'format': asset.format,
                  'encoding': policy.encoding, 'include_deleted': policy.include_deleted,
                  'dbf_inventory': form.manifest['dbf_inventory'],
                  'schema': 'dbf-csv.v1', 'policy': fingerprint(effective)})


def _retain_original(form):
    form.exported['_original/' + asset_filename(form.asset)] = form.reference


@dataclass(frozen=True)
class _PublicationPlan:
    observed: dict
    ambiguous: set
    coordinates: set
    closed: bool
    scope: str
    discovery_error: dict | None
    discovery_identity: str | None
    missing_dates: list
    unobserved_forms: list
    reused: dict
    invalid: dict
    absent: set


def _plan(context, query, forms, exact, first, last, formats, *, originals_dir, index,
        probe, max_publications, policy, save_originals, save_dbf):
    eligible = {day.isoformat() for day in exact}
    reused, invalid, absent = {}, {}, set()
    if context.capture is not None:
        selected = select_managed(context, query, forms, exact, first, last, formats,
            files=originals_dir, index=index, probe=probe, max_publications=max_publications,
            policy=policy, save_originals=save_originals, save_dbf=save_dbf)
        coordinates, listed, ambiguous = selected.coordinates, selected.listed, selected.ambiguous
        if len(coordinates) > max_publications:
            raise ValueError('The selected publication count exceeds max_publications.')
        reused, invalid = selected.reused, selected.invalid
        if not selected.probe:
            absent = coordinates - listed.keys() - ambiguous - reused.keys() - invalid.keys()
        report, closed = selected.report, selected.closed
        discovery_error = _diagnostic(selected.error) if selected.error else None
        scope = ('requested_pairs' if exact and forms else 'calendar_and_observations' if forms
                 else 'observed_publications')
    else:
        observed, ambiguous, report = (), set(), None
        discovery_error = None
        if originals_dir is not None and index is not None:
            raise ValueError('Choose supplied originals or a publication index.')
        probe = probe and originals_dir is None
        try:
            observed, ambiguous, report = select_originals(context, query, originals_dir=originals_dir, index=index)
        except (RuntimeError, ValueError, OSError, StratboxError) as error:
            discovery_error = _diagnostic(error)
        listed = {(asset.asset_id[-3:], asset.issue_id): asset for asset in observed
                  if not eligible or asset.issue_id in eligible}
        ambiguous = {key for key in ambiguous if not eligible or key[1] in eligible}
        dates = (sorted(eligible) if eligible else _months(first, min(last or date.today(), date.today()))) if probe else ()
        if probe and len(forms) * len(dates) > max_publications:
            raise ValueError('The requested direct probe grid exceeds max_publications.')
        grid = set(product((form[-3:] for form in forms), dates)) if probe else set()
        coordinates = listed.keys() | ambiguous | grid
        if len(coordinates) > max_publications:
            raise ValueError('The selected publication count exceeds max_publications.')
        closed = probe or originals_dir is not None and discovery_error is None
        scope = ('caller_local' if originals_dir is not None else 'requested_probe_grid' if probe
                 else 'observed_index_only')
    expected = {_coordinate(code, issue) for code, issue in coordinates}
    context.expect(_PUBLICATIONS, sorted(expected), source=scope, closed=closed, phase='rendering')
    observed_keys = coordinates - absent
    unobserved_dates = sorted(eligible - {day for _, day in observed_keys})
    unobserved_forms = sorted(set(forms) - {'form-0409' + code for code, _ in observed_keys})
    context.expect(_DATES, sorted(eligible), source='requested_reporting_dates')
    context.expect(_FORMS, forms, source='requested_form_codes')
    for day in sorted(eligible):
        context.record(day, group=_DATES, status='missing' if day in unobserved_dates else 'processed',
            diagnostic='dbf.requested_date_not_observed' if day in unobserved_dates else None)
    for asset_id in forms:
        missing = asset_id in unobserved_forms
        context.record(asset_id, group=_FORMS, status='missing' if missing else 'processed',
            diagnostic='dbf.requested_form_not_observed' if missing else None)
    for code, day in sorted(ambiguous):
        context.record(_coordinate(code, day), group=_PUBLICATIONS, status='failed',
            diagnostic='dbf.ambiguous_publication')
    for (code, day), error in sorted(invalid.items()):
        context.record(_coordinate(code, day), group=_PUBLICATIONS, status='failed',
            diagnostic='dbf.invalid_readable', detail=_diagnostic(error))
    for code, day in sorted(absent):
        context.record(_coordinate(code, day), group=_PUBLICATIONS, status='missing',
            diagnostic='dbf.publication_missing', detail={'filename': f"{code}-{day.replace('-', '')}.zip",
                'formats': formats, 'index_error': discovery_error})
    return _PublicationPlan(listed, ambiguous, coordinates, closed, scope, discovery_error,
        report.basis_identity if report else None, unobserved_dates, unobserved_forms, reused, invalid, absent)


def run(context, *, date_from='2023-01-01', date_to='2028-01-01', dates_override=None,
        form_codes=None, probe_missing_selected_forms=False, format_preference=_FORMATS,
        series_dir_name='regulatory-reporting', include_year_dir=True, default_text_encoding='cp866',
        encoding_overrides=None, strict=True, keep_source_archives=False, zip_compression='deflated',
        originals_dir=None, index=None, max_parallel=None, max_publications=5000, max_dbf_members=20000,
        space_form_files=None, save_originals=False, save_dbf=False,
        max_archive_bytes=16 * 1024**3):
    """Export selected forms by issue date and preserve physical DBF order and values.

    An observed index can bound a selection without certifying the publisher's
    entire archive. Strict runs permit source gaps but block a ZIP after a
    physical conversion failure. Both policies deliver the collection report.
    """
    managed = context.capture is not None
    if space_form_files is not None:
        if originals_dir is not None or not managed:
            raise ValueError('Managed form files require one data space input.')
        originals_dir = space_form_files
    if not managed and (save_originals or save_dbf):
        raise ValueError('Publication roles require a data space.')
    if not re.fullmatch(r'[A-Za-z0-9_-]+', series_dir_name):
        raise ValueError('The series directory must be a single safe path segment.')
    max_parallel = parallelism(context, max_parallel)
    if any(type(value) is not int or value < 1 for value in (max_parallel, max_publications, max_dbf_members,
                                                            max_archive_bytes)):
        raise ValueError('Parallelism and capacity limits must be positive integers.')
    if max_publications > 10_000 or max_dbf_members > 100_000:
        raise ValueError('Maximum capacities are 10,000 publications and 100,000 DBF members.')
    if zip_compression not in {'deflated', 'stored'}:
        raise ValueError('ZIP compression must be deflated or stored.')
    if any(type(value) is not bool for value in (probe_missing_selected_forms, include_year_dir,
                                                strict, keep_source_archives, save_originals, save_dbf)):
        raise ValueError('Archive policies require boolean values.')
    formats = tuple(dict.fromkeys(format_preference))
    if not formats or any(value not in _FORMATS for value in formats):
        raise ValueError('Select ordered RAR, ZIP or DBF format preferences.')
    if managed and keep_source_archives:
        save_originals = True
    forms = tuple(dict.fromkeys(_asset_id(value) for value in form_codes)) if form_codes is not None else ()
    if form_codes is not None and not forms:
        raise ValueError('Specify at least one form, or use None to discover every digital form.')
    if probe_missing_selected_forms and not forms:
        raise ValueError('Direct probing requires explicit form codes.')
    exact = tuple(sorted({_day(value) for value in dates_override})) if dates_override is not None else ()
    if dates_override is not None and not exact:
        raise ValueError('The list of exact publication dates is empty.')
    first = exact[0] if exact else _day(date_from)
    last = exact[-1] if exact else _day(date_to) if date_to is not None else None
    query = IssueQuery('range', asset_ids=forms, date_from=first, date_to=last,
                       formats=formats, ambiguity='report')
    policy = DBFPreservationPolicy(encoding=default_text_encoding, encoding_basis='caller', include_deleted=True,
        overrides=tuple(DBFEncodingOverride(_FEED.id, _day(issue).isoformat(), member, encoding, 'caller', _asset_id(code))
            for (code, issue, member), encoding in (encoding_overrides or {}).items()))
    context.allow_partial = True
    requested_period = first.isoformat() if last is None or first == last else f'{first.isoformat()}_to_{last.isoformat()}'
    report_name = 'dbf_collection_report.json'
    if not managed:
        context.require_product('dbf_zip', f'{series_dir_name}_{requested_period}.zip')
    context.require_product('dbf_report', report_name, role='report')
    with phase(context, 'discovery'):
        plan = _plan(context, query, forms, exact, first, last, formats, originals_dir=originals_dir, index=index,
                     probe=probe_missing_selected_forms, max_publications=max_publications,
                     policy=policy, save_originals=save_originals, save_dbf=save_dbf)
        pending = plan.coordinates - plan.ambiguous - plan.reused.keys() - plan.invalid.keys() - plan.absent
        keys = tuple(source_key(code, day) for code, day in sorted(pending)
                     if (code, day) not in plan.observed or
                     plan.observed[code, day].metadata['discovery'] != 'caller_local')
        unavailable = {}
        retained = (retained_materials(context.box, keys, failures=unavailable)
                    if keys and context.mode != 'refresh' and (managed or originals_dir is None) else {})
    selected_exports = []
    with phase(context, 'acquisition'):
        for code, day in sorted(pending, key=lambda value: (value[1], value[0])):
            asset = plan.observed.get((code, day))
            alternatives = ()
            if asset is None:
                preferred = formats
                if context.mode in {'offline', 'rebuild'} and (candidate := retained.get(source_key(code, day))):
                    saved_format = candidate.reference.metadata.get('format')
                    if saved_format in formats:
                        preferred = (saved_format,)
                try:
                    asset = direct_asset(context, code, day, preferred[0])
                    alternatives = tuple(preferred[1:])
                except (RuntimeError, ValueError, OSError, StratboxError) as error:
                    context.record(_coordinate(code, day), group=_PUBLICATIONS, status='failed',
                        diagnostic='dbf.probe_preparation_failed', detail=_diagnostic(error))
            if asset is not None:
                selected_exports.append(_FormExport(asset, alternatives=alternatives))
        if selected_exports:
            _receive_all(context, selected_exports, retained, max_parallel, unavailable)
    root = PurePosixPath(series_dir_name)
    members = {}
    date_manifests = defaultdict(list)
    exported_dates = set()
    successful, missing = len(plan.reused), len(plan.absent)
    failed = len(plan.invalid) + len(pending) - len(selected_exports)
    missing_pairs = set(plan.absent)
    reused_dbfs = sum(len(details['files']) for refs, details in plan.reused.values())
    reused_bytes = sum(item['source_bytes'] for refs, details in plan.reused.values() for item in details['files'])
    if reused_dbfs > max_dbf_members or reused_bytes > max_archive_bytes:
        raise ValueError('The selected DBF members exceed the requested limits.')
    if plan.reused:
        context.expect(_MEMBERS, (), source='verified_dbf_member_inventory', closed=False,
                       required=False, phase='rendering')
        for (code, day), (refs, details) in sorted(plan.reused.items()):
            for ref in refs:
                context.capture.select(ref)
            key = _coordinate(code, day)
            for entry in details['files']:
                context.record(key + '/' + entry['source_dbf'], group=_MEMBERS, detail={'reused': True})
            context.stage(_PUBLICATIONS, key, 'reused')
            context.record(key, group=_PUBLICATIONS, detail=details)
            date_root = root / day[:4] / day if include_year_dir else root / day
            date_manifests[date_root].append(details)
            exported_dates.add(day)
        context.expect(_MEMBERS, (), source='verified_dbf_member_inventory', closed=True,
                       required=False, phase='rendering')
    located, dbf_members = {}, reused_dbfs
    if selected_exports:
        with phase(context, 'extraction'):
            located, count = _unpack_all(context, selected_exports, max_parallel,
                                         max_archive_bytes - reused_bytes, max_dbf_members - reused_dbfs)
            dbf_members += count
    if managed and (save_originals or save_dbf):
        _save_inputs(context, selected_exports, located, save_originals=save_originals, save_dbf=save_dbf)
    with phase(context, 'rendering'):
        jobs = _export_jobs(context, selected_exports, located, policy)
        with context.completed(jobs, window=max_parallel, max_jobs=max_dbf_members) as results:
            for (form, name, csv_name, replay_path), result in results:
                try:
                    form.retain_export(result, name, csv_name)
                    remember_export(replay_path, result)
                    context.record(_member_key(form, name), group=_MEMBERS)
                except (RuntimeError, ValueError, OSError, StratboxError) as error:
                    form.failure(error, result=result, member=name)
                    context.record(_member_key(form, name), group=_MEMBERS, status='failed',
                        diagnostic=form.manifest['failures'][-1]['code'])
    for form in selected_exports:
        day, asset_id = form.asset.issue_id, form.asset.asset_id
        date_root = root / day[:4] / day if include_year_dir else root / day
        form_root = date_root / asset_id
        if not managed and keep_source_archives and form.material is not None:
            try:
                _retain_original(form)
            except Exception as error:
                form.failure(error)
        form.manifest['files'].sort(key=lambda entry: entry['source_dbf'])
        if form.manifest['files']:
            exported_dates.add(day)
        if not form.manifest['failures'] and form.manifest['files']:
            try:
                if managed:
                    _save_readables(context, form, policy)
                form.status = 'processed'
            except (RuntimeError, ValueError, OSError, StratboxError) as error:
                form.failure(error)
        status = form.status
        form.manifest['status'] = 'partial' if status == 'failed' and form.manifest['files'] else status
        date_manifests[date_root].append(form.manifest)
        if not managed:
            members.update({(form_root / path).as_posix(): ref for path, ref in form.exported.items()})
            members[(form_root / '_manifest.json').as_posix()] = _manifest(form.manifest)
        context.record(f'{day}/{asset_id}', group=_PUBLICATIONS, status=status, detail=form.manifest)
        successful += status == 'processed'
        failed += status == 'failed'
        missing += status == 'missing'
        if status == 'missing':
            missing_pairs.add((asset_id[-3:], day))
        reused_dbfs += form.reused_members
    incomplete = bool(failed or missing or plan.missing_dates or plan.unobserved_forms or plan.ambiguous or not exported_dates)
    summary = {'query_identity': query.identity, 'discovery_basis': plan.discovery_identity,
        'selection_scope': plan.scope, 'inventory_closed': plan.closed, 'index_error': plan.discovery_error,
        'selected_publications': len(plan.coordinates), 'processed_publications': successful,
        'failed_publications': failed, 'missing_publications': missing, 'missing_dates': plan.missing_dates,
        'unobserved_forms': plan.unobserved_forms,
        'ambiguous_publications': sorted(_coordinate(code, day) for code, day in plan.ambiguous),
        'selected_dbf_members': dbf_members,
        'reused_member_inventories': sum(form.reused_inventory for form in selected_exports),
        'reused_dbf_members': reused_dbfs,
        'complete': not incomplete, 'publication_status': (
            'no_exports' if not exported_dates else 'blocked' if strict and (failed or plan.ambiguous) else 'eligible'),
        'encoding': policy.encoding, 'include_deleted': policy.include_deleted,
        'keep_source_archives': keep_source_archives}
    if managed:
        summary.update(save_originals=save_originals, save_dbf=save_dbf,
            reused_publications=len(plan.reused), complete=not incomplete and plan.closed,
            missing_pairs=sorted(_coordinate(*key) for key in missing_pairs),
            invalid_pairs={_coordinate(*key): _diagnostic(error) for key, error in plan.invalid.items()})
    context.materialize(_manifest({**summary, 'forms': {day.name: entries
        for day, entries in sorted(date_manifests.items())}}), report_name, role='report', product_key='dbf_report')
    if managed:
        if not successful or summary['publication_status'] != 'eligible':
            raise RuntimeError('No eligible DBF selection. See the collection report.')
        return summary
    for directory, entries in sorted(date_manifests.items()):
        members[(directory / '_manifest.json').as_posix()] = _manifest({'report_date': directory.name, 'forms': entries})
    members[(root / '_manifest.json').as_posix()] = _manifest(summary)
    first_exported = min(exported_dates, default=first.isoformat())
    last_exported = max(exported_dates, default=(last or first).isoformat())
    period = first_exported if first_exported == last_exported else f'{first_exported}_to_{last_exported}'
    filename = f'{series_dir_name}_{period}{"_partial" if incomplete else ""}.zip'
    context.require_product('dbf_zip', filename, members=tuple(members))
    if summary['publication_status'] == 'eligible':
        context.bundle(filename, members, compression=zip_compression, max_bytes=max_archive_bytes,
            product_key='dbf_zip')
    elif summary['publication_status'] == 'blocked':
        context.fail_product('dbf_zip', diagnostic='dbf.strict_physical_export_failed')
    else:
        context.unavailable_product('dbf_zip', diagnostic='dbf.no_eligible_exports')
    return summary
