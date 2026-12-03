"""Physical exports of Bank of Russia form publications for Tabularium."""
from collections import defaultdict
from collections.abc import Mapping
from dataclasses import dataclass, field
from datetime import date
from itertools import islice, product
import json
from pathlib import Path, PurePosixPath
import re
from urllib.parse import unquote, urlsplit

from stratbox.actions.model.targets import FeedTarget
from stratbox.shared.data.archives import ArchiveMemberSelection
from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.data.dbf import DBFEncodingOverride, DBFPreservationPolicy
from stratbox.shared.data.materials.carriers import Material
from stratbox.shared.data.processing import SourceStateKey
from stratbox.shared.data.publications import PublicationAsset, PublicationListing
from stratbox.shared.data.selection import IssueQuery, publication_key
from stratbox.shared.errors import StratboxValueError
from stratbox.shared.errors.failures import error_code

from ._publication_index import observed_publications
from ._retained import _available, retained_materials
from ._parallel import completed, parallelism
from ._measurements import phase
from ._dbf_plan import RETAIN_MEMBERS
from ._file_originals import RETAIN_FILE, retained_material


_FEED = FeedTarget('cbr.reporting_forms.publications')
_FORMATS = ('rar', 'zip', 'dbf')
_FORM_FILE = re.compile(r'([0-9]{3})-([0-9]{4})([0-9]{2})([0-9]{2})\.(rar|zip|dbf)', re.I)
_DBF_MEMBERS = ArchiveMemberSelection(suffixes=('.dbf',), allow_empty=False)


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


def _batches(items, count):
    stream = iter(items)
    while batch := tuple(islice(stream, count)):
        yield batch


def _discover_local(context, directory):
    root = Path(directory).expanduser().resolve(strict=True)
    if not root.is_dir():
        raise ValueError(f'Originals directory is required: {root}')
    entries = []
    for path in root.rglob('*'):
        match = _FORM_FILE.fullmatch(path.name)
        if match is None or path.is_symlink() or not path.is_file():
            continue
        form, year, month, day, fmt = match.groups()
        issue = date(int(year), int(month), int(day)).isoformat()
        entries.append(PublicationAsset(_FEED.id, issue, _asset_id(form), context.relative(path),
            fmt.lower(), {'discovery': 'caller_local'}))
        if len(entries) > 10_000:
            raise ValueError('The local RAR/ZIP/DBF index exceeds 10,000 candidates.')
    return PublicationListing('cbr', tuple(entries))


def _probe(context, selected, forms, dates, fmt, max_publications):
    if len(forms) * len(dates) > max_publications:
        raise ValueError('The requested direct probe grid exceeds max_publications.')
    seen = {(asset.asset_id, asset.issue_id) for asset in selected}
    for asset_id, issue in product(forms, dates):
        if (asset_id, issue) in seen:
            continue
        with context.box.invoke('command.request.prepare', target=_FEED,
                inputs={'query': {'role': 'asset', 'issue_id': issue, 'form_code': asset_id[-3:], 'format': fmt}}) as prepared:
            request = prepared.require().output('request')
        yield PublicationAsset(_FEED.id, issue, asset_id, request.url, fmt,
                               {'discovery': 'explicit_locator'})


def _source_key(asset):
    return SourceStateKey(asset.source_id, asset.issue_id, asset.asset_id)


def _new_receive(context, asset, retained):
    local = asset.metadata['discovery'] == 'caller_local'
    if local:
        destination = context.workspace / 'retained' / 'dbf' / 'supplied_originals'
        return (RETAIN_FILE.id, {'target': _FEED, 'inputs': {'locator': asset,
                'destination': context.relative(destination)}})
    destination = context.workspace / 'retained' / 'dbf' / 'originals' / fingerprint(_source_key(asset))
    inputs = {'locator': asset, 'destination': context.relative(destination)}
    if retained is not None and retained.baseline is not None:
        inputs['retained'] = retained.baseline
    return 'operation.material.receive', {'target': _FEED, 'inputs': inputs}


def _source_filename(asset):
    return PurePosixPath(unquote(urlsplit(asset.locator).path)).name


def _csv_name(name):
    path = PurePosixPath(name.replace('\\', '/'))
    if path.is_absolute() or '..' in path.parts or path.suffix.casefold() != '.dbf':
        raise ValueError(f'Invalid DBF archive member path {name!r}.')
    return PurePosixPath(*(part.lower() for part in path.parts)).with_suffix('.csv').as_posix()


def _manifest(value):
    return Material((json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2) + '\n').encode(),
                    media_type='application/json')


def _diagnostic(error, result=None):
    occurrence = getattr(error, 'diagnostic', None)
    if occurrence is None and result is not None and result.diagnostics:
        occurrence = result.diagnostics[0]
    return {'code': occurrence.code if occurrence is not None else error_code(error),
            **({'diagnostic_ref': occurrence.diagnostic_id, 'action': occurrence.location.action_id,
                'context': dict(occurrence.context)}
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
    manifest: dict = field(default_factory=dict)
    exported: dict = field(default_factory=dict)

    def __post_init__(self):
        self.manifest.update(report_date=self.asset.issue_id, form_code=self.asset.asset_id.removeprefix('form-'),
                             files=[], failures=[])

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
            value['filename'] = _source_filename(self.asset)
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


def _receive_all(context, forms, retained, window):
    jobs = []
    snapshot = context.box.overlay(RETAIN_FILE) if any(form.local for form in forms) else None
    for form in forms:
        cached = retained.get(_source_key(form.asset))
        if not form.local and context.mode in {'offline', 'rebuild'}:
            if cached is None:
                form.status = 'missing'
                form.manifest['failures'].append({'code': 'dbf.original_not_retained',
                    'message': 'No verified retained copy exists for the selected publication.'})
            else:
                form.material = form.reference = cached.reference
                form.evidence = cached.baseline.evidence if cached.baseline is not None else None
            continue
        action, kwargs = _new_receive(context, form.asset, cached)
        if form.local:
            kwargs['snapshot'] = snapshot
        jobs.append((form, action, kwargs))
    with completed(context.box, jobs, window=window) as results:
        for form, result in results:
            try:
                form.receive(result)
            except Exception as error:
                form.material = None
                form.failure(error, result=result)
                if (form.asset.metadata['discovery'] == 'explicit_locator'
                        and any(item.code == 'http.not_found' for item in result.diagnostics)):
                    form.status = 'missing'
    for form in forms:
        if form.material is not None:
            form.source()


def _unpack_all(context, forms, window, max_bytes, max_members):
    located, jobs = {}, []
    member_count = member_bytes = 0
    snapshot = context.box.overlay(RETAIN_MEMBERS)

    def account(members):
        nonlocal member_count, member_bytes
        member_count += len(members)
        member_bytes += sum(member.identity.size for member in members)
        if member_count > max_members:
            raise ValueError('The selected DBF member count exceeds max_dbf_members.')
        if member_bytes > max_bytes:
            raise ValueError('The selected unpacked DBF bytes exceed max_archive_bytes.')

    for form in forms:
        if form.material is None:
            continue
        if form.asset.format == 'dbf':
            located[form.asset.issue_id, form.asset.asset_id] = (form.material,)
            account((form.material,))
        else:
            destination = context.workspace / 'retained' / 'dbf' / 'members' / fingerprint(_source_key(form.asset))
            jobs.append((form, RETAIN_MEMBERS.id, {'snapshot': snapshot,
                'inputs': {'material': form.material, 'selection': _DBF_MEMBERS,
                           'destination': context.relative(destination)},
                'parameters': {'window': window, 'max_packed_bytes': form.material.identity.size,
                               'max_unpacked_bytes': max_bytes}}))
    with completed(context.box, jobs, window=window) as results:
        for form, result in results:
            try:
                if 'members' not in result.outputs:
                    result.require()
                inventory = result.output('inventory')
                if inventory.format != form.asset.format or not result.output('assessment').complete:
                    raise RuntimeError('The unpacked archive format or verified member set differs from the submission.')
                members = tuple(result.output('members'))
                selected = tuple(item for item in inventory.members if item.disposition == 'verified')
                for outcome in result.output('outcomes'):
                    if outcome.outcome != 'succeeded':
                        form.manifest['failures'].append({'code': 'dbf.member_retention_failed',
                            'source_dbf': selected[outcome.ordinal].name, 'outcome': outcome.outcome,
                            'diagnostic_refs': list(outcome.diagnostic_refs)})
                form.manifest['excluded_archive_members'] = [item.name for item in inventory.members
                    if item.disposition == 'excluded']
            except Exception as error:
                form.failure(error, result=result)
                continue
            account(selected)
            located[form.asset.issue_id, form.asset.asset_id] = members
    return located, member_count


def _accepted_exports(context, assets):
    if context.mode != 'update':
        return {}
    result = defaultdict(dict)
    box = context.box
    horizon = box.session.journal.checkpoint().tail
    box.state.advance(page_limit=256, max_pages=1000)
    for batch in _batches(map(_source_key, assets), 250):
        cursor = None
        while True:
            page = box.state.read(batch, minimum_applied_through=horizon, limit=1000,
                max_bytes=8 * 1024**2, cursor=cursor, view='history', producer_action_id='command.dbf.export_csv')
            if not page.checkpoint.coverage_complete or page.checkpoint.applied_through < horizon:
                raise RuntimeError('The retained DBF export index did not reach the journal cut.')
            for previous in page.results:
                if previous.output_name in {'csv', 'evidence', 'summary'}:
                    result[previous.basis_identity, previous.sequence][previous.output_name] = previous
            cursor = page.next_cursor
            if cursor is None:
                break
    complete = defaultdict(list)
    for (basis, _), record in reversed(tuple(result.items())):
        if len(record) == 3 and all(record[port].retained_reference is not None for port in ('csv', 'evidence')):
            complete[basis].append(record)
    return complete


def _previous_export(context, dbf, policy, previous):
    if not previous:
        return None
    inputs = {'material': dbf, 'policy': policy}
    basis = fingerprint(context.box.processing_basis('command.dbf.export_csv', inputs=inputs,
                                                       parameters={'placement': 'staged'}))
    for accepted in previous.get(basis, ()):
        csv_ref, evidence_ref = (accepted[port].retained_reference for port in ('csv', 'evidence'))
        if not all(_available(context.box, context.store, ref) for ref in (csv_ref, evidence_ref)):
            continue
        try:
            summary = context.box.evidence.value(accepted['summary'].accepted_use_ref)
        except StratboxValueError as error:
            if error.code not in {'evidence.payload_unavailable', 'evidence.object_missing'}:
                raise
            continue
        if isinstance(summary, Mapping):
            return csv_ref, evidence_ref, dict(summary)
    return None


def _export_jobs(context, forms, located, policy, previous):
    for form in forms:
        coordinate = form.asset.issue_id, form.asset.asset_id
        dbfs = located.get(coordinate, ())
        names, outputs = set(), []
        if not dbfs:
            continue
        try:
            for dbf in dbfs:
                metadata = getattr(dbf, 'metadata', {})
                name = str(metadata.get('member') or metadata.get('filename') or _source_filename(form.asset))
                csv_name = _csv_name(name)
                if csv_name.casefold() in names:
                    raise ValueError(f'Output path collision after path normalization for {name!r}.')
                names.add(csv_name.casefold())
                outputs.append((dbf, name, csv_name))
        except ValueError as error:
            form.failure(error)
            continue
        for dbf, name, csv_name in outputs:
            # A change in one member's override must not invalidate other exports.
            member_policy = DBFPreservationPolicy(encoding=policy.encoding, encoding_basis=policy.encoding_basis,
                overrides=tuple(item for item in policy.overrides if (item.asset_id, item.issue_id, item.member)
                                == (form.asset.asset_id, form.asset.issue_id, name)))
            reused = _previous_export(context, dbf, member_policy, previous)
            if reused is not None:
                form.add_export(name, csv_name, *reused)
                form.reused_members += 1
                continue
            destination = context.workspace / 'retained' / 'dbf' / 'csv' / fingerprint((*coordinate, name))
            yield ((form, name, csv_name), 'operation.dbf.export_csv', {'inputs': {'material': dbf,
                'policy': member_policy, 'destination': context.relative(destination)}, 'parameters': {'placement': 'staged'}})


def _retain_original(form):
    form.exported['_original/' + _source_filename(form.asset)] = form.reference


def run(context, *, date_from='2023-01-01', date_to='2028-01-01', dates_override=None,
        form_codes=None, probe_missing_selected_forms=False, format_preference=_FORMATS,
        series_dir_name='regulatory-reporting', include_year_dir=True, default_text_encoding='cp866',
        encoding_overrides=None, strict=True, keep_source_archives=False, zip_compression='deflated',
        originals_dir=None, max_parallel=None, max_publications=5000, max_dbf_members=20000,
        max_archive_bytes=16 * 1024**3):
    """Export selected forms by issue date and preserve physical DBF order and values."""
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
    formats = tuple(dict.fromkeys(format_preference))
    if not formats or any(value not in _FORMATS for value in formats):
        raise ValueError('Select ordered RAR, ZIP or DBF format preferences.')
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
    with phase(context, 'discovery'):
        supplied = _discover_local(context, originals_dir) if originals_dir is not None else None
        selection, report, listing = observed_publications(context, _FEED, query, listing=supplied)
        exact_ids = frozenset(day.isoformat() for day in exact)
        selected = [asset for asset in selection.entries if not exact_ids or asset.issue_id in exact_ids]
        ambiguous = {publication_key(asset): f'{asset.issue_id}/{asset.asset_id}' for asset in listing.entries
            if publication_key(asset) in report.ambiguous and (not exact_ids or asset.issue_id in exact_ids)}
        for coordinate in sorted(ambiguous.values()):
            context.record(coordinate, status='failed', detail={'code': 'dbf.ambiguous_publication'})
        if ambiguous and (strict or probe_missing_selected_forms):
            raise RuntimeError('The publication index contains ambiguous archive coordinates.')
        if probe_missing_selected_forms and originals_dir is None:
            today = date.today()
            dates = sorted(exact_ids) if exact_ids else _months(first, min(last or today, today))
            selected.extend(_probe(context, selected, forms, dates, formats[0], max_publications))
        selected.sort(key=lambda asset: (asset.issue_id, asset.asset_id))
        missing_dates = sorted(exact_ids - {asset.issue_id for asset in selected})
        for day in missing_dates:
            context.record(day, status='missing', detail={'code': 'dbf.requested_date_not_observed'})
        unobserved_forms = sorted(set(forms) - {asset.asset_id for asset in selected})
        for asset_id in unobserved_forms:
            context.record(asset_id, status='missing', detail={'code': 'dbf.requested_form_not_observed'})
        if not selected:
            raise RuntimeError('No regulatory form publications match the requested scope.')
        if len(selected) > max_publications:
            raise ValueError('The selected publication count exceeds max_publications.')
        retained = retained_materials(context.box, tuple(map(_source_key, selected))) \
            if context.mode != 'refresh' and originals_dir is None else {}
        previous = _accepted_exports(context, selected) if originals_dir is None else {}
    root = PurePosixPath(series_dir_name)
    members = {}
    date_manifests = defaultdict(list)
    exported_dates = set()
    successful = failed = missing = dbf_members = reused_dbfs = 0
    selected_exports = tuple(_FormExport(asset) for asset in selected)
    with phase(context, 'acquisition'):
        _receive_all(context, selected_exports, retained, max_parallel)
    with phase(context, 'extraction'):
        located, dbf_members = _unpack_all(context, selected_exports, max_parallel,
                                         max_archive_bytes, max_dbf_members)
    with phase(context, 'rendering'):
        jobs = _export_jobs(context, selected_exports, located, policy, previous)
        with completed(context.box, jobs, window=max_parallel, max_jobs=max_dbf_members) as results:
            for (form, name, csv_name), result in results:
                try:
                    form.retain_export(result, name, csv_name)
                except Exception as error:
                    form.failure(error, result=result, member=name)
    for form in selected_exports:
        day, asset_id = form.asset.issue_id, form.asset.asset_id
        date_root = root / day[:4] / day if include_year_dir else root / day
        form_root = date_root / asset_id
        if keep_source_archives and form.material is not None:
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
        members.update({(form_root / path).as_posix(): ref for path, ref in form.exported.items()})
        members[(form_root / '_manifest.json').as_posix()] = _manifest(form.manifest)
        context.record(f'{day}/{asset_id}', status=status, detail=form.manifest)
        successful += status == 'processed'
        failed += status == 'failed'
        missing += status == 'missing'
        reused_dbfs += form.reused_members
    if strict and failed:
        raise RuntimeError('A selected form publication failed physical export. See the run diagnostics.')
    if not exported_dates:
        raise RuntimeError('No DBF table was exported. See the run diagnostics.')
    for directory, entries in sorted(date_manifests.items()):
        members[(directory / '_manifest.json').as_posix()] = _manifest({'report_date': directory.name, 'forms': entries})
    incomplete = bool(failed or missing or missing_dates or unobserved_forms or ambiguous)
    summary = {'query_identity': query.identity, 'discovery_basis': report.basis_identity,
        'selection_scope': 'caller_local' if originals_dir is not None else 'observed_index_and_probes'
            if probe_missing_selected_forms else 'observed_index_only',
        'selected_publications': len(selected), 'processed_publications': successful,
        'failed_publications': failed, 'missing_publications': missing, 'missing_dates': missing_dates, 'unobserved_forms': unobserved_forms,
        'ambiguous_publications': sorted(ambiguous.values()), 'selected_dbf_members': dbf_members,
        'reused_dbf_members': reused_dbfs,
        'complete': not incomplete, 'encoding': policy.encoding, 'include_deleted': policy.include_deleted,
        'keep_source_archives': keep_source_archives}
    members[(root / '_manifest.json').as_posix()] = _manifest(summary)
    first_exported, last_exported = min(exported_dates), max(exported_dates)
    period = first_exported if first_exported == last_exported else f'{first_exported}_to_{last_exported}'
    filename = f'{series_dir_name}_{period}{"_partial" if incomplete else ""}.zip'
    context.bundle(filename, members, compression=zip_compression, max_bytes=max_archive_bytes)
    return summary
