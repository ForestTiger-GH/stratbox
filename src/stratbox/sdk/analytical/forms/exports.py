"""Physical exports of Bank of Russia form publications for Tabularium."""
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from datetime import date
from itertools import product
import json
from pathlib import PurePosixPath
import re

from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.data.dbf import DBFEncodingOverride, DBFPreservationPolicy
from stratbox.shared.data.materials.carriers import Material
from stratbox.shared.data.publications import PublicationAsset
from stratbox.shared.data.selection import IssueQuery
from stratbox.shared.errors import StratboxError
from stratbox.shared.errors.failures import error_code

from stratbox.sdk.space.acquisition.sources import asset_filename
from stratbox.sdk._contracts import TaskSelectionError
from stratbox.sdk.analytical._retained import retained_materials
from stratbox.sdk.analytical.execution.parallel import parallelism
from stratbox.sdk.analytical.execution.measurements import phase
from stratbox.sdk.analytical.forms.managed_dbf import select_managed
from stratbox.sdk.analytical.forms.format_selection import form_formats, reader_gap
from stratbox.core.formats.archives.members import ArchiveError
from stratbox.sdk.analytical.forms.dbf_delivery import _DBF_MEMBERS, _MEMBERS, _member_key, _member_name, conversion_jobs, deliver_selected
from stratbox.actions.operations.originals.archive.retain_members import RETAIN_MEMBERS
from stratbox.sdk.analytical.forms.dbf_replay import export_path, inventory_path, remember_export, remember_members, reopen_export, reopen_members
from stratbox.actions.operations.originals.material.retain_local import RETAIN_FILE
from stratbox.sdk.analytical.execution.retention import retained_material
from stratbox.sdk.analytical.forms.reporting_forms_originals import FEED as _FEED, FORMATS as _FORMATS, direct_asset, publisher_gap, receive_original, reopen_original, select_originals, source_key


_PUBLICATIONS = 'publications'
_DATES = 'requested_dates'
_FORMS = 'requested_forms'


def _asset_id(value):
    token = str(value).strip().removeprefix('form-')
    if re.fullmatch(r'0409[0-9]{3}', token):
        token = token[4:]
    if not re.fullmatch(r'[0-9]{3}', token):
        raise ValueError(f'Invalid regulatory form code {value!r}.')
    return 'form-0409' + token


def _day(value):
    return date.fromisoformat(str(value))


def _policy(default_text_encoding, encoding_overrides):
    """Normalize caller scopes identically for preflight, conversion and reuse."""
    return DBFPreservationPolicy(encoding=default_text_encoding, encoding_basis='caller', include_deleted=True,
        overrides=tuple(DBFEncodingOverride(_FEED.id, _day(issue).isoformat(), member, encoding, 'caller', _asset_id(code))
            for (code, issue, member), encoding in (encoding_overrides or {}).items()))


def normalize_encoding(options):
    """Freeze the effective settings before a managed plan receives its digest."""
    policy = _policy(options.pop('default_text_encoding', 'cp866'), options.pop('encoding_overrides', None))
    if policy.encoding != 'cp866':
        options['default_text_encoding'] = policy.encoding
    if policy.overrides:
        options['encoding_overrides'] = {(item.asset_id[-3:], item.issue_id, item.member): item.encoding
                                         for item in policy.overrides}


def _months(start, end):
    first = start.year * 12 + start.month - 1 + (start.day != 1)
    last = end.year * 12 + end.month - 1
    return tuple(date(month // 12, month % 12 + 1, 1).isoformat() for month in range(first, last + 1))


def _source_key(asset):
    return source_key(asset.asset_id[-3:], asset.issue_id)


def _coordinate(code, day):
    return f'{day}/form-0409{code}'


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
    source_failure: str | None = None
    reused_members: int = 0
    reused_inventory: bool = False
    alternatives: tuple = ()
    manifest: dict = field(default_factory=dict)
    exported: dict = field(default_factory=dict)

    def __repr__(self):
        return _coordinate(self.asset.asset_id[-3:], self.asset.issue_id)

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
                    attempts = form.manifest['acquisition_attempts']
                    gap = not form.local and publisher_gap(diagnostic.get('diagnostics') or (diagnostic['code'],))
                    if gap and diagnostic['code'] == 'http.origin_suspended':
                        if not attempts:
                            form.status = 'not_attempted'
                    else:
                        attempts.append({'locator': form.asset.locator, 'format': form.asset.format, **diagnostic})
                    if gap and any(item.code == 'http.not_found' for item in result.diagnostics):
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
                    if gap:
                        form.source_failure = diagnostic['code']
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


@dataclass(frozen=True)
class _ExportJob:
    form: _FormExport
    name: str
    csv_name: str
    replay_path: object

    def __str__(self):
        return _member_key(self.form, self.name)


def _export_jobs(context, forms, located, policy):
    for form in forms:
        coordinate = form.asset.issue_id, form.asset.asset_id
        dbfs = located.get(coordinate, ())
        for dbf, name, csv_name, member_policy in conversion_jobs(context, form, dbfs, policy):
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
            yield (_ExportJob(form, name, csv_name, replay_path), 'operation.dbf.export_csv', {'inputs': {'material': dbf,
                'policy': member_policy, 'destination': context.relative(destination)}, 'parameters': {'placement': 'staged'}})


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
        probe, max_publications, policy, save_originals, save_dbf, conflicts=()):
    eligible = {day.isoformat() for day in exact}
    reused, invalid, absent = {}, {}, set()
    if context.capture is not None:
        selected = select_managed(context, query, forms, exact, first, last, formats,
            files=originals_dir, index=index, probe=probe, max_publications=max_publications,
            policy=policy, save_originals=save_originals, save_dbf=save_dbf, conflicts=conflicts)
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


def _publication_decision(*, strict, allow_partial, invalid, has_files, complete):
    """Keep availability gaps separate from unverified conversions and ambiguous inputs."""
    if strict and invalid:
        return 'blocked', 'dbf.strict_physical_export_failed'
    if not has_files:
        return 'no_exports', 'dbf.no_eligible_exports'
    if not allow_partial and not complete:
        return 'blocked', 'dbf.incomplete_coverage'
    return 'eligible', None


def run(context, *, date_from='2023-01-01', date_to='2028-01-01', dates_override=None,
        form_codes=None, probe_missing_selected_forms=False, format_preference=_FORMATS,
        series_dir_name='regulatory-reporting', include_year_dir=True, default_text_encoding='cp866',
        encoding_overrides=None, strict=True, allow_partial=True, keep_source_archives=False,
        zip_compression='deflated', originals_dir=None, index=None, max_parallel=None,
        max_publications=5000, max_dbf_members=20000, space_form_files=None, save_originals=False, save_dbf=False,
        max_archive_bytes=16 * 1024**3, space_form_conflicts=()):
    """Export selected forms by issue date and preserve physical DBF order and values.

    An observed index can bound a selection without certifying the publisher's
    entire archive. Strict mode blocks invalid inputs and conversion failures.
    Partial delivery permits verified exports across unavailable publications.
    Disable it to require closed, complete coverage. Both policies retain the report.
    """
    managed = context.capture is not None
    if space_form_files is not None or space_form_conflicts:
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
                                                strict, allow_partial, keep_source_archives, save_originals, save_dbf)):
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
    selection = form_formats(context.capture.space if context.capture is not None else None, formats)
    formats = selection.ranked
    query = IssueQuery('range', asset_ids=forms, date_from=first, date_to=last,
                       formats=formats, ambiguity='report')
    policy = _policy(default_text_encoding, encoding_overrides)
    context.allow_partial = allow_partial
    requested_period = first.isoformat() if last is None or first == last else f'{first.isoformat()}_to_{last.isoformat()}'
    report_name = 'dbf_collection_report.json'
    if not managed:
        context.require_product('dbf_zip', f'{series_dir_name}_{requested_period}.zip')
    context.require_product('dbf_report', report_name, role='report')
    with phase(context, 'discovery'):
        plan = _plan(context, query, forms, exact, first, last, formats, originals_dir=originals_dir, index=index,
                     probe=probe_missing_selected_forms, max_publications=max_publications,
                     policy=policy, save_originals=save_originals, save_dbf=save_dbf, conflicts=space_form_conflicts)
        pending = plan.coordinates - plan.ambiguous - plan.reused.keys() - plan.invalid.keys() - plan.absent
        keys = tuple(source_key(code, day) for code, day in sorted(pending)
                     if (code, day) not in plan.observed or
                     plan.observed[code, day].metadata['discovery'] != 'caller_local')
        unavailable = {}
        retained = (retained_materials(context.box, keys, failures=unavailable)
                    if keys and context.mode != 'refresh' and (managed or originals_dir is None) else {})
    selected_exports, preparation_errors, reader_errors = [], {}, {}
    with phase(context, 'acquisition'):
        for code, day in sorted(pending, key=lambda value: (value[1], value[0])):
            asset = plan.observed.get((code, day))
            alternatives = ()
            fixed = asset.format if asset is not None else None
            if asset is None and context.mode in {'offline', 'rebuild'}:
                candidate = retained.get(source_key(code, day))
                if candidate and candidate.reference.metadata.get('format') in formats:
                    fixed = candidate.reference.metadata['format']
            try:
                preferred = selection.choices(fixed=fixed)
            except ArchiveError as error:
                reader_errors[_coordinate(code, day)] = error.code
                context.record(_coordinate(code, day), group=_PUBLICATIONS, status='failed',
                               diagnostic=error.code, detail=_diagnostic(error))
                continue
            if asset is None:
                try:
                    asset = direct_asset(context, code, day, preferred[0])
                    alternatives = tuple(preferred[1:])
                except (RuntimeError, ValueError, OSError, StratboxError) as error:
                    preparation_errors[code, day] = error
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
    invalid = failed - len(reader_errors) + len(plan.ambiguous)
    not_attempted = 0
    source_failures = Counter()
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
    if managed and selected_exports:
        dbf_members += deliver_selected(context, selected_exports, policy, max_parallel,
            max_archive_bytes - reused_bytes, max_dbf_members - reused_dbfs,
            save_originals=save_originals, save_dbf=save_dbf)
    elif not managed:
        if selected_exports:
            with phase(context, 'extraction'):
                located, count = _unpack_all(context, selected_exports, max_parallel,
                                             max_archive_bytes - reused_bytes, max_dbf_members - reused_dbfs)
                dbf_members += count
        with phase(context, 'rendering'):
            jobs = _export_jobs(context, selected_exports, located, policy)
            with context.completed(jobs, window=max_parallel, max_jobs=max_dbf_members) as results:
                for job, result in results:
                    form, name = job.form, job.name
                    try:
                        form.retain_export(result, name, job.csv_name)
                        remember_export(job.replay_path, result)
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
            form.status = 'processed'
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
        not_attempted += status == 'not_attempted'
        if form.source_failure:
            source_failures[form.source_failure] += 1
        elif status == 'failed':
            causes = {code for failure in form.manifest['failures']
                      for code in failure.get('diagnostics', (failure['code'],))}
            if reader_gap(causes):
                reader_errors[_coordinate(asset_id[-3:], day)] = next(
                    code for code in sorted(causes) if code.startswith('archive.'))
            else:
                invalid += 1
        if status == 'missing':
            missing_pairs.add((asset_id[-3:], day))
        reused_dbfs += form.reused_members
    incomplete = bool(failed or missing or not_attempted or plan.missing_dates or plan.unobserved_forms
                      or plan.ambiguous or not exported_dates)
    publication_status, diagnostic = _publication_decision(
        strict=strict, allow_partial=allow_partial, invalid=invalid, has_files=bool(exported_dates),
        complete=plan.closed and not incomplete)
    summary = {'query_identity': query.identity, 'discovery_basis': plan.discovery_identity,
        'format_selection': selection.summary(), 'reader_failures': reader_errors,
        'selection_scope': plan.scope, 'inventory_closed': plan.closed, 'index_error': plan.discovery_error,
        'selected_publications': len(plan.coordinates), 'processed_publications': successful,
        'failed_publications': failed, 'missing_publications': missing, 'missing_dates': plan.missing_dates,
        'unobserved_forms': plan.unobserved_forms,
        'ambiguous_publications': sorted(_coordinate(code, day) for code, day in plan.ambiguous),
        'selected_dbf_members': dbf_members,
        'reused_member_inventories': sum(form.reused_inventory for form in selected_exports),
        'reused_dbf_members': reused_dbfs,
        'complete': not incomplete, 'publication_status': publication_status, 'publication_diagnostic': diagnostic,
        'strict': strict, 'allow_partial': allow_partial, 'source_failures': dict(source_failures),
        'not_attempted_publications': not_attempted, 'invalid_publications': invalid,
        'encoding': policy.encoding, 'include_deleted': policy.include_deleted,
        'keep_source_archives': keep_source_archives}
    if managed:
        overrides = defaultdict(dict)
        for item in policy.overrides:
            if (item.asset_id[-3:], item.issue_id) in plan.coordinates:
                overrides[f'{item.issue_id}/{item.asset_id}'][item.member] = item.encoding
        summary.update(save_originals=save_originals, save_dbf=save_dbf,
            encoding_overrides=dict(overrides),
            exported_dbf_members=sum(len(form['files']) for group in date_manifests.values() for form in group),
            reused_publications=len(plan.reused), complete=not incomplete and plan.closed,
            missing_pairs=sorted(_coordinate(*key) for key in missing_pairs),
            invalid_pairs={_coordinate(*key): _diagnostic(error)
                           for key, error in (plan.invalid | preparation_errors).items()})
    context.materialize(_manifest({**summary, 'forms': {day.name: entries
        for day, entries in sorted(date_manifests.items())}}), report_name, role='report', product_key='dbf_report')
    if managed:
        if diagnostic:
            index_code = plan.discovery_error.get('code') if plan.discovery_error else None
            raise TaskSelectionError(
                f'{diagnostic}: verified={successful}/{len(plan.coordinates)}, invalid={invalid}, '
                f'missing={missing}, not_attempted={not_attempted}, source_failures={dict(source_failures)}, '
                f'reader_failures={len(reader_errors)}, index_error={index_code}, inventory_closed={plan.closed}. See {report_name}.', summary)
        return summary
    for directory, entries in sorted(date_manifests.items()):
        members[(directory / '_manifest.json').as_posix()] = _manifest({'report_date': directory.name, 'forms': entries})
    members[(root / '_manifest.json').as_posix()] = _manifest(summary)
    first_exported = min(exported_dates, default=first.isoformat())
    last_exported = max(exported_dates, default=(last or first).isoformat())
    period = first_exported if first_exported == last_exported else f'{first_exported}_to_{last_exported}'
    filename = f'{series_dir_name}_{period}{"_partial" if incomplete else ""}.zip'
    context.require_product('dbf_zip', filename, members=tuple(members))
    if publication_status == 'eligible':
        context.bundle(filename, members, compression=zip_compression, max_bytes=max_archive_bytes,
            product_key='dbf_zip')
    elif publication_status == 'blocked':
        context.fail_product('dbf_zip', diagnostic=diagnostic)
    else:
        context.unavailable_product('dbf_zip', diagnostic=diagnostic)
    return summary
