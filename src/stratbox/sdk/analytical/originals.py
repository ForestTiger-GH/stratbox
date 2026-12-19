"""Collect selected rolling CBR workbooks and preserve their admission evidence."""
from __future__ import annotations

from pathlib import Path

from stratbox.actions.model.targets import SeriesTarget
from stratbox.core.materials.references import same_physical_reference
from stratbox.shared.data.materials.carriers import Material
from stratbox.shared.data.processing import SourceStateKey
from stratbox.shared.data.selection import IssueQuery, SourceQuery
from stratbox.shared.errors import StratboxError

from stratbox.sdk.space.results.export import archive_entries
from stratbox.sdk.space.acquisition.sources import publisher_filename
from stratbox.sdk.analytical._archive import archive, json_material
from stratbox.sdk.analytical._retained import retained_materials
from stratbox.sdk.analytical.execution.parallel import parallelism
from stratbox.sdk.analytical.execution.measurements import phase
from stratbox.sdk._contracts import TaskSelectionError


_REPORT = 'collection_report.json'
_GROUP = 'source_workbooks'
_WORKBOOKS = {'xls', 'xlsx', 'xlsb', 'xlsm'}
_FACETS = {'publisher_id': ('cbr',), 'target_kind': ('series',), 'issue_model': ('rolling',),
           'delivery_mode': ('fixed_url',), 'artifact_category': ('workbook',)}


def _selection(box, source_ids):
    if source_ids is None:
        return box.sources.select(SourceQuery(mode='predicate', facets=_FACETS))
    if isinstance(source_ids, (str, bytes)):
        raise ValueError('Specify a sequence of exact CBR source IDs.')
    ids = tuple(source_ids)
    if any(not isinstance(source_id, str) or not source_id for source_id in ids):
        raise ValueError('Each CBR source ID must be a nonempty string.')
    if len(set(ids)) != len(ids):
        raise ValueError('Specify each CBR source ID only once.')
    selection = box.sources.select(SourceQuery(includes=ids, order=ids))
    for source_id in selection.source_ids:
        descriptor = box.sources.descriptor(source_id)
        if any(getattr(descriptor, key) not in allowed for key, allowed in _FACETS.items()):
            raise ValueError(f'Source is outside the rolling fixed-URL CBR workbook catalog: {source_id}')
    return selection


def _assign_name(name, source_id, used):
    if name.casefold() in used:
        base = name
        name = f'{source_id}-{base}'
        index = 2
        while name.casefold() in used:
            name = f'{source_id}-{index}-{base}'
            index += 1
    used.add(name.casefold())
    return name


def _planned_sources(box, selection, *, managed=False):
    planned, used = {}, {_REPORT.casefold()}
    for source_id in selection.source_ids:
        publication = box.sources.source(source_id).publication
        name = publisher_filename(publication.locator)
        if Path(name).suffix.lower().removeprefix('.') not in _WORKBOOKS:
            fmt = next((value for value in publication.formats if value in _WORKBOOKS), 'xlsx')
            name = f'{source_id}.{fmt}'
        # Only the optional flat ZIP shares one namespace across all collections.
        planned[source_id] = (publication.locator, name if managed else _assign_name(name, source_id, used))
    return planned


def _failure(result, stage):
    row = {'status': 'failed', 'stage': stage, 'action_run_id': result.run_id,
           'reason': next(iter(result.diagnostic_codes), 'workbook_action_failed')}
    http_failure = next((item for item in result.diagnostics if item.code.startswith('http.')), None)
    if http_failure is not None:
        status = {'http.not_found': 'missing', 'http.origin_suspended': 'not_attempted'}
        row.update(status=status.get(http_failure.code, 'failed'),
                   reason=http_failure.code, http_status=http_failure.context.get('status_code'),
                   http_stage=http_failure.context.get('stage'))
    elif result.unresolved_effect_ids:
        row.update(reason='receipt_unconfirmed', stage='retention', unresolved_effect_ids=result.unresolved_effect_ids)
    return row


def _capture(result, reference, acquisition):
    row = {**acquisition, 'action_run_id': result.run_id}
    if result.outcome != 'succeeded':
        return None, {**row, **_failure(result, 'inspection'), 'sha256': reference.identity.sha256,
                      'bytes': reference.identity.size}
    inspection = result.output('inspection')
    row.update(status='failed', format=inspection.format, inspection=inspection.status,
               sha256=inspection.material_identity.sha256, bytes=inspection.material_identity.size)
    if inspection.format not in _WORKBOOKS or inspection.status not in {'recognized', 'mismatch'}:
        row.update(reason='unexpected_workbook_envelope', stage='inspection', findings=inspection.findings)
        return None, row
    if inspection.material_identity != reference.identity:
        row.update(reason='retained_identity_mismatch', stage='inspection')
        return None, row
    row.update(status='processed', effect_id=getattr(reference, 'effect_id', None))
    return reference, row


def _inspect_results(context, materials, window):
    jobs = ((source_id, 'command.material.inspect', {'inputs': {'material': reference}})
            for source_id, (reference, _) in materials.items())
    with context.completed(jobs, window=window) as results:
        for source_id, result in results:
            reference, acquisition = materials[source_id]
            verified, row = _capture(result, reference, acquisition)
            yield source_id, verified, row, result.diagnostics


def _retained_results(context, planned, candidates, failures, window):
    materials = {}
    for source_id in planned:
        key = SourceStateKey(source_id, '', 'main')
        candidate = candidates.get(key)
        if candidate is None:
            reason = failures[key]
            yield source_id, None, {
                'status': 'missing' if reason in {'retained_original_unavailable', 'retained_file_missing'}
                else 'failed',
                'reason': reason, 'stage': 'retention',
            }, ()
            continue
        materials[source_id] = candidate.reference, {'entrance': 'retained'}
    yield from _inspect_results(context, materials, window)


def _managed_results(context, planned, window):
    """Reuse verified heads and send only missing or explicitly revalidated requests."""
    from stratbox.sdk.space.intake.managed import intake
    space = context.capture.space
    pending, scans, manual = {}, {}, {}
    local = not space.network_allowed(next(iter(planned)))
    validate = not local and (context.mode == 'refresh' or space.reuse == 'validate')
    for source_id in planned:
        try:
            admitted = intake(space, source_id, scans)
            if validate:
                if admitted:
                    manual[source_id] = {'status': 'admitted', 'sha256': admitted[-1].sha256,
                                         'path': admitted[-1].relative_path}
                pending[source_id] = planned[source_id]
                continue
            ref = space.resolve(source_id)
            restore = not space.store.checked(ref.relative_path).is_file()
            material = Material(space.store.read(ref, fallback=True), source_id=source_id)
        except FileNotFoundError:
            if not local:
                pending[source_id] = planned[source_id]
                continue
            yield source_id, None, {'status': 'missing', 'stage': 'retention',
                                    'reason': 'original_not_registered'}, ()
            continue
        except (ValueError, OSError, StratboxError) as error:
            if validate:
                # The publisher can still be checked. The store will refuse to
                # replace a conflicting, unregistered file at publication time.
                manual[source_id] = {'status': 'rejected', 'reason': str(error)[:512]}
                pending[source_id] = planned[source_id]
                continue
            yield source_id, None, {'status': 'failed', 'stage': 'selection',
                                    'reason': str(error)}, ()
            continue
        acquisition = {'entrance': 'managed_original', 'received_at': ref.metadata.get('received_at'),
                       'freshness': 'not_checked',
                       'action': 'admit' if ref in admitted else 'restore' if restore else 'reuse'}
        with context.invoke('command.material.inspect', inputs={'material': material}) as result:
            verified, row = _capture(result, material, acquisition)
            if verified is not None:
                context.capture.select(ref)
            yield source_id, ref if verified is not None else None, row, result.diagnostics
    if pending:
        keys = tuple(SourceStateKey(target, '', 'main') for target in pending)
        from stratbox.sdk.space.acquisition.retention import reconcile, reusable
        candidates = {}
        if validate and context.mode != 'refresh':
            for key, candidate in retained_materials(context.box, keys).items():
                try:
                    current = space.resolve(key.source_id)
                except FileNotFoundError:
                    continue
                if reusable(candidate) and reconcile(space, current, key, candidate):
                    candidates[key] = candidate
        for target, reference, row, diagnostics in _remote_results(context, pending, candidates, window):
            if target in manual:
                row['manual'] = manual[target]
            if reference is not None:
                url, name = pending[target]
                row.update(action='revalidate' if row['http_status'] == 304 else 'fetch', freshness='checked')
                try:
                    reference = context.capture.original(target, '', reference, name,
                        metadata={'publication_url': url, 'format': row['format']})
                    key = SourceStateKey(target, '', 'main')
                    confirmed = retained_materials(context.box, (key,)).get(key)
                    if confirmed and confirmed.acquisition:
                        row['observation'] = reconcile(space, reference, key, confirmed)
                        row['observed_at'] = confirmed.acquisition.evidence.observed_at.isoformat()
                except (ValueError, OSError, StratboxError) as error:
                    reference = None
                    row.update(status='failed', stage='publication', reason=str(error)[:512])
                else:
                    row.update(received_at=reference.metadata.get('received_at'))
                    if target in manual and manual[target]['status'] == 'admitted':
                        previous = manual[target]
                        previous['view_replaced'] = (previous['path'] == reference.relative_path
                                                     and previous['sha256'] != reference.sha256)
            else:
                row.update(action='revalidate' if validate and context.mode != 'refresh' else 'fetch',
                           freshness='unconfirmed')
            yield target, reference, row, diagnostics


def _remote_results(context, planned, candidates, window):
    destination = context.workspace / 'retained' / 'cbr-originals'
    prepare = ((source_id, 'command.request.prepare', {'target': SeriesTarget(source_id),
                'inputs': {'query': IssueQuery(mode='rolling')}, 'parameters': {'role': 'asset'}})
               for source_id in planned)
    receive, materials = {}, {}
    with context.completed(prepare, window=window) as results:
        for source_id, result in results:
            if result.outcome != 'succeeded':
                yield source_id, None, _failure(result, 'preparation'), result.diagnostics
                continue
            candidate = candidates.get(SourceStateKey(source_id, '', 'main'))
            inputs = {'request': result.output('request'),
                      'destination': context.relative(destination / source_id)}
            if candidate is not None and candidate.baseline is not None:
                inputs['retained'] = candidate.baseline
            receive[source_id] = (source_id, 'command.material.receive', {'inputs': inputs})
    # Archive acquisition needs exact bytes and a workbook envelope. The
    # source's analytical identification applies the fixed decoder contract,
    # which may lag a real change in the format served at the same URL.
    with context.completed((receive[key] for key in planned if key in receive), window=window) as results:
        for source_id, result in results:
            if result.outcome != 'succeeded':
                yield source_id, None, _failure(result, 'acquisition'), result.diagnostics
                continue
            receipt = result.output('receipt')
            evidence = result.output('evidence')
            reference = result.output('reference')
            if receipt.status != 'confirmed' or not same_physical_reference(reference, receipt.value):
                yield source_id, None, {
                    'status': 'failed', 'reason': 'receipt_unconfirmed', 'stage': 'retention',
                    'action_run_id': result.run_id, 'effect_id': receipt.effect_id,
                    'http_status': evidence.status_code,
                }, result.diagnostics
                continue
            materials[source_id] = reference, {
                'entrance': 'conditional_reuse' if evidence.status_code == 304 else 'requested',
                'http_status': evidence.status_code, 'acquisition_run_id': result.run_id,
            }
    yield from _inspect_results(context, materials, window)


def _assign_members(planned, observed, *, managed=False):
    names = {source_id: name for source_id, (_, name) in planned.items()}
    used = {name.casefold() for name in names.values()} | {_REPORT.casefold()}
    if managed:
        paths = {entry.source.key: entry.name for entry in
                 archive_entries(ref for ref, _ in observed.values() if ref is not None)}
    members, rows = {}, []
    for source_id in planned:
        reference, detail = observed[source_id]
        name = names[source_id]
        row = dict(detail, name=name, member_name=None)
        if reference is not None:
            suffix = '.' + row['format']
            if managed:
                name = Path(reference.relative_path).name
            elif Path(name).suffix.lower() != suffix:
                used.remove(name.casefold())
                name = _assign_name(f'{Path(name).stem}{suffix}', source_id, used)
                names[source_id] = name
            row.update(name=name, member_name=paths[reference.key] if managed else name)
            members[source_id if managed else name] = reference
        rows.append(row)
    return members, rows, names


def run(context, *, source_ids=None, allow_partial=True, archive_filename='CBR Collected Files.zip', window=None):
    """Freeze workbook obligations before receiving any publication bytes."""
    if (not isinstance(archive_filename, str) or Path(archive_filename).name != archive_filename
            or '\\' in archive_filename or not archive_filename.lower().endswith('.zip')):
        raise ValueError('Choose a ZIP filename without a directory.')
    window = parallelism(context, window)
    context.allow_partial = allow_partial
    with phase(context, 'discovery'):
        selection = _selection(context.box, source_ids)
        if not selection.source_ids:
            raise ValueError('Select at least one rolling fixed-URL CBR workbook.')
        planned = _planned_sources(context.box, selection, managed=context.capture is not None)
        context.expect(_GROUP, planned, source=selection.identity)
        if context.capture is None:
            context.require_product('archive', archive_filename, members=(*planned, _REPORT))
        context.require_product('report', _REPORT, role='report')
        keys = tuple(SourceStateKey(source_id, '', 'main') for source_id in planned)
        failures = {}
        local = context.mode in {'offline', 'rebuild'}
        candidates = {} if context.capture is not None or context.mode == 'refresh' else retained_materials(
            context.box, keys, failures=failures)
    observed = {}
    with phase(context, 'acquisition'):
        received = (_managed_results(context, planned, window) if context.capture is not None else
                    _retained_results(context, planned, candidates, failures, window) if local else
                    _remote_results(context, planned, candidates, window))
        for source_id, reference, row, diagnostics in received:
            url, name = planned[source_id]
            row.update(source_id=source_id, url=url, expected_name=name)
            if diagnostics:
                row['diagnostics'] = [{'code': value.code, 'diagnostic_id': value.diagnostic_id}
                                      for value in diagnostics]
            if reference is not None and context.capture is not None and hasattr(context, 'stage'):
                context.stage(_GROUP, source_id, 'received' if row.get('action') in {'fetch', 'admit'} else 'reused')
            context.record(source_id, group=_GROUP, status=row['status'], diagnostic=diagnostics, detail=row)
            observed[source_id] = reference, row
    members, outcomes, expected_names = _assign_members(planned, observed, managed=context.capture is not None)
    report = {'selection_identity': selection.identity, 'selected_sources': list(selection.source_ids),
              'declaration_basis': selection.declaration_basis, 'expected_names': expected_names,
              'expected': len(planned), 'processed': len(members), 'complete': len(planned) == len(members),
              'missing': sum(row['status'] == 'missing' for row in outcomes),
              'not_attempted': sum(row['status'] == 'not_attempted' for row in outcomes),
              'failed': sum(row['status'] == 'failed' for row in outcomes), 'sources': outcomes}
    report_material = json_material(report, _REPORT)
    context.materialize(report_material, _REPORT, role='report', product_key='report')
    blocked = not members or not allow_partial and not report['complete']
    message = 'The selected CBR originals are incomplete. See the collection report.'
    if context.capture is not None:
        metrics = {
            'selected': len(planned), 'collected': len(members),
            'missing': report['missing'], 'failed': report['failed'], 'not_attempted': report['not_attempted'],
            'admitted_before_check': sum(row.get('manual', {}).get('status') == 'admitted' for row in outcomes),
            'rejected_before_check': sum(row.get('manual', {}).get('status') == 'rejected' for row in outcomes),
            'actions': {action: sum(row.get('action') == action and row['status'] == 'processed' for row in outcomes)
                        for action in ('admit', 'restore', 'reuse', 'fetch', 'revalidate')},
            'freshness_unchecked': sum(row.get('freshness') == 'not_checked' for row in outcomes),
            'coverage': 'complete' if report['complete'] else 'partial' if members else 'empty',
        }
        if blocked:
            raise TaskSelectionError(message, metrics)
        return metrics
    if blocked:
        context.unavailable_product('archive', diagnostic='source_inventory_incomplete')
        raise RuntimeError(message)
    members[_REPORT] = report_material
    reference, _, assessment = archive(context, members, scope='cbr.rolling_workbooks',
                                       expected_names=(*expected_names.values(), _REPORT))
    context.materialize(reference, archive_filename, product_key='archive', members=tuple(members))
    return {'selected': len(planned), 'collected': len(members) - 1, 'coverage': assessment.status}
