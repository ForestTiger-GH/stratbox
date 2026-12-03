"""Collect the selected rolling CBR Excel originals into one flat archive."""
from __future__ import annotations

from pathlib import Path, PurePosixPath
import re
from urllib.parse import unquote, urlsplit

from stratbox.actions.model.targets import SeriesTarget
from stratbox.shared.data.processing import SourceStateKey
from stratbox.shared.data.selection import IssueQuery, SourceQuery

from ._archive import archive, json_material
from ._retained import retained_materials
from ._parallel import completed, parallelism
from ._measurements import phase


_REPORT = 'collection_report.json'
_WORKBOOKS = {'xls', 'xlsx', 'xlsb', 'xlsm'}
_FACETS = {'publisher_id': ('cbr',), 'target_kind': ('series',), 'issue_model': ('rolling',),
           'delivery_mode': ('fixed_url',), 'artifact_category': ('workbook',)}


def _selection(box, source_ids):
    if source_ids is None:
        return box.sources.select(SourceQuery(mode='predicate', facets=_FACETS))
    if isinstance(source_ids, (str, bytes)):
        raise ValueError('Specify a sequence of exact CBR source IDs.')
    ids = tuple(source_ids)
    selection = box.sources.select(SourceQuery(includes=ids, order=ids))
    for source_id in selection.source_ids:
        descriptor = box.sources.descriptor(source_id)
        if any(getattr(descriptor, key) not in allowed for key, allowed in _FACETS.items()):
            raise ValueError(f'Source is outside the rolling fixed-URL CBR workbook catalog: {source_id}')
    return selection


def _assign_name(name, source_id, used):
    if name.casefold() in used:
        name = f'{source_id}-{name}'
    if name.casefold() in used:
        raise ValueError(f'Cannot assign a unique ZIP name for {source_id}: {name}')
    used.add(name.casefold())
    return name


def _planned_sources(box, selection):
    planned, used = {}, {_REPORT.casefold()}
    for source_id in selection.source_ids:
        publication = box.sources.source(source_id).publication
        name = PurePosixPath(unquote(urlsplit(publication.locator).path)).name
        name = re.sub(r'[<>:"/\\|?*\x00-\x1f]', '_', name).rstrip(' .')
        if Path(name).suffix.lower().removeprefix('.') not in _WORKBOOKS:
            fmt = next((value for value in publication.formats if value in _WORKBOOKS), 'xlsx')
            name = f'{source_id}.{fmt}'
        planned[source_id] = (publication.locator, _assign_name(name, source_id, used))
    return planned


def _capture(result, *, local=False):
    if result.outcome != 'succeeded':
        status = 'missing' if 'http.not_found' in result.diagnostic_codes else 'failed'
        return None, None, None, status, result.diagnostics
    inspection = result.output('inspection')
    if inspection.format not in _WORKBOOKS:
        return None, inspection, None, 'failed', ()
    if local:
        return None, inspection, None, 'processed', ()
    if result.output('receipt').status != 'confirmed':
        return None, inspection, None, 'failed', result.diagnostics
    return result.output('reference'), inspection, result.output('evidence'), 'processed', ()


def _retained_results(context, planned, candidates):
    jobs, captured = [], {}
    for source_id in planned:
        candidate = candidates.get(SourceStateKey(source_id, '', 'main'))
        if candidate is None:
            captured[source_id] = None, None, None, 'missing', ()
            continue
        jobs.append((source_id, 'command.material.inspect', {'inputs': {'material': candidate.reference}}))
    with completed(context.box, jobs, window=parallelism(context)) as results:
        for source_id, result in results:
            candidate = candidates[SourceStateKey(source_id, '', 'main')]
            _, inspection, _, status, diagnostics = _capture(result, local=True)
            evidence = candidate.baseline.evidence if candidate.baseline is not None else None
            captured[source_id] = (candidate.reference if status == 'processed' else None, inspection,
                                   evidence, status, diagnostics)
    for source_id in planned:
        yield source_id, captured[source_id]


def _remote_results(context, planned, candidates, window):
    destination = context.workspace / 'retained' / 'cbr-originals'
    jobs = []
    for source_id in planned:
        candidate = candidates.get(SourceStateKey(source_id, '', 'main'))
        inputs = {'query': IssueQuery(mode='rolling'),
                  'destination': context.relative(destination / source_id)}
        if candidate is not None and candidate.baseline is not None:
            inputs['retained'] = candidate.baseline
        jobs.append((source_id, 'operation.material.receive',
                     {'target': SeriesTarget(source_id), 'inputs': inputs}))
    captured = {}
    with completed(context.box, jobs, window=window) as results:
        for source_id, result in results:
            captured[source_id] = _capture(result)
    for source_id in planned:
        yield source_id, captured[source_id]


def run(context, *, source_ids=None, allow_partial=True, archive_filename='CBR Collected Files.zip', window=None):
    """Freeze workbook obligations before receiving any publication bytes."""
    if (not isinstance(archive_filename, str) or Path(archive_filename).name != archive_filename
            or '\\' in archive_filename or not archive_filename.lower().endswith('.zip')):
        raise ValueError('Choose a ZIP filename without a directory.')
    window = parallelism(context, window)
    with phase(context, 'discovery'):
        selection = _selection(context.box, source_ids)
        if not selection.source_ids:
            raise ValueError('Select at least one rolling fixed-URL CBR workbook.')
        planned = _planned_sources(context.box, selection)
        keys = tuple(SourceStateKey(source_id, '', 'main') for source_id in planned)
        candidates = {} if context.mode == 'refresh' else retained_materials(context.box, keys)
    local = context.mode in {'offline', 'rebuild'}
    with phase(context, 'acquisition'):
        received = tuple(_retained_results(context, planned, candidates) if local else
                         _remote_results(context, planned, candidates, window))
    expected_names = {source_id: name for source_id, (_, name) in planned.items()}
    used = {name.casefold() for name in expected_names.values()} | {_REPORT.casefold()}
    members, outcomes = {}, []
    for source_id, (reference, inspection, evidence, status, diagnostics) in received:
        url, name = planned[source_id]
        row = {'source_id': source_id, 'url': url, 'name': name, 'status': status}
        if reference is not None:
            if Path(name).suffix.lower() != '.' + inspection.format:
                used.remove(name.casefold())
                name = _assign_name(f'{Path(name).stem}.{inspection.format}', source_id, used)
                expected_names[source_id] = name
            row.update(name=name, format=inspection.format, sha256=reference.identity.sha256,
                       bytes=reference.identity.size, entrance='retained' if local else 'requested',
                       http_status=evidence.status_code if evidence is not None else None)
            members[name] = reference
        if diagnostics:
            row['diagnostics'] = [{'code': value.code, 'diagnostic_id': value.diagnostic_id}
                                  for value in diagnostics]
        elif status != 'processed':
            row['reason'] = ('retained_original_unavailable' if inspection is None and local else
                             'unexpected_workbook_envelope' if inspection is not None else 'receipt_unconfirmed')
        context.record(source_id, status=status, diagnostic=diagnostics, detail=row)
        outcomes.append(row)
    report = {'selection_identity': selection.identity, 'selected_sources': list(selection.source_ids),
              'expected': len(planned), 'processed': len(members), 'complete': len(planned) == len(members),
              'missing': sum(row['status'] == 'missing' for row in outcomes),
              'failed': sum(row['status'] == 'failed' for row in outcomes), 'sources': outcomes}
    report_material = json_material(report, _REPORT)
    if not members or not allow_partial and not report['complete']:
        context.materialize(report_material, _REPORT, role='report')
        raise RuntimeError('The selected CBR originals are incomplete. See the collection report.')
    members[_REPORT] = report_material
    reference, _, assessment = archive(context, members, scope='cbr.rolling_workbooks',
                                       expected_names=(*expected_names.values(), _REPORT))
    context.materialize(reference, archive_filename)
    return {'selected': len(planned), 'collected': len(members) - 1, 'coverage': assessment.status}
