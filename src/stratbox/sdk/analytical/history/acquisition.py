"""Acquire, retain and process selected historical issues."""
from dataclasses import asdict, dataclass, replace
from datetime import date
from pathlib import Path
from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.data.datasets.models import SourceDataset
from stratbox.shared.data.materials.carriers import Material
from stratbox.shared.data.processing.state import SourceStateKey
from stratbox.shared.data.publications import PublicationAsset
from stratbox.shared.data.state_evidence import AcceptedUseRef
from stratbox.shared.data.space.refs import FileRef
from stratbox.shared.errors.failures import ExecutionFailure
from stratbox.shared.identity import ByteIdentity
from stratbox.sdk.space.acquisition.sources import asset_filename
from stratbox.sdk.space.planning.inventory import Candidate
from stratbox.actions.operations.originals.material.retain_local import RETAIN_FILE
from stratbox.sdk.analytical.execution.retention import retained_material
from stratbox.sdk.analytical.execution.measurements import phase
from stratbox.sdk.analytical.execution.parallel import parallelism
from stratbox.sdk.analytical._retained import retained_materials
from stratbox.sdk.analytical.history.replay import FAILURES, _REPLAY_LIMIT, _EXTRACT_WORKBOOK, _EXTRACT_DOCUMENT, cached_dataset, remember_dataset, product_basis, cached_product, remember_product
from stratbox.sdk.analytical.history.selection import record_failure, _validation_blocked, select_issues
from stratbox.sdk.analytical.history.naming import history_name, _history_asset_name, _history_format
from stratbox.sdk.analytical.history.naming import SOURCE as _ESCROW


@dataclass(frozen=True)
class IssueResult:
    issue: str
    dataset: SourceDataset
    accepted: AcceptedUseRef
    original: object | None
    filename: str | None
    entrance: str
    cache_hit: bool = False
    http_status: int | None = None


def _receive_request(context, asset, retained):
    destination = context.workspace / 'retained' / 'originals' / fingerprint(
        (asset.source_id, asset.issue_id, asset.asset_id))
    inputs = {'locator': asset, 'destination': context.relative(destination)}
    if retained is not None and retained.baseline is not None:
        inputs['retained'] = retained.baseline
    return {'target': asset.source_id, 'inputs': inputs}


def _supplied_original(supplied):
    if isinstance(supplied, Material):
        return {'material': supplied}, supplied.metadata.get('filename') or supplied.metadata.get('name')
    entrances = dict(supplied)
    material = entrances.get('material')
    metadata = getattr(material, 'metadata', {})
    return entrances, metadata.get('filename') or metadata.get('name')


@dataclass(frozen=True)
class _IssueEntrance:
    entrances: dict
    filename: str | None
    original: object | None
    entrance: str
    parent: object | None = None
    http_status: int | None = None
    candidate: Candidate | None = None


def _local_workbook(context, selected, issue, ref):
    if isinstance(ref, Candidate):
        if selected.target != _ESCROW or ref.issue != issue:
            raise ValueError('The selected delivery belongs to another issue.')
        return _IssueEntrance({}, ref.incoming.path.name, None, 'incoming', candidate=ref)
    if ref.role == 'records' and selected.target == _ESCROW:
        return _IssueEntrance({}, ref.metadata.get('source_name'), None, 'managed_records', ref)
    allowed = ('source.xlsx', 'source.html', 'source.htm') if selected.target == _ESCROW else ('source.xlsx',)
    if (ref.role != 'originals' or ref.metadata['target'] != selected.target
            or ref.metadata['issue'] != issue or ref.member not in allowed):
        raise ValueError('The retained original belongs to another source or issue.')
    context.capture.select(ref)
    return _IssueEntrance({}, history_name(ref), None, 'managed_original', ref)


def _plan_acquisition(context, selections, *, save_originals=True):
    """Freeze local references and requests without opening remote bodies."""
    selections = tuple(selections)
    by_key, jobs, acquired, local_assets = {}, [], {}, {}
    local_snapshot = None
    def asset_key(asset):
        return SourceStateKey(asset.source_id, asset.issue_id, asset.asset_id)
    keys = tuple(dict.fromkeys(asset_key(asset) for selected in selections
                              for day, asset in selected.assets.items()
                              if day not in selected.originals and day not in selected.accepted))
    with phase(context, 'acquisition'):
        retained = retained_materials(context.box, keys) if save_originals and keys and context.mode != 'refresh' else {}
        for selected in selections:
            for issue in selected.requested:
                key = selected.target, issue
                coverage_key = selected.coverage_prefix + issue
                by_key[key] = selected
                try:
                    if issue in selected.accepted:
                        # Hydration belongs to the later extraction/replay phase.
                        continue
                    if issue in selected.originals:
                        supplied = selected.originals[issue]
                        if context.capture is not None and isinstance(supplied, (FileRef, Candidate)):
                            acquired[key] = _local_workbook(context, selected, issue, supplied)
                        elif isinstance(supplied, (str, Path)):
                            path = Path(supplied).expanduser()
                            asset = PublicationAsset(selected.target, issue, 'main',
                                context.relative(path), _history_format(selected.target, path.name),
                                {'discovery': 'caller_local'})
                            local_assets[key] = asset
                            if local_snapshot is None:
                                local_snapshot = context.box.overlay(RETAIN_FILE)
                            destination = context.workspace / 'retained' / 'originals' / fingerprint(key)
                            jobs.append((key, RETAIN_FILE.id, {
                                'target': selected.target, 'inputs': {'locator': asset,
                                    'destination': context.relative(destination)}, 'snapshot': local_snapshot}))
                        else:
                            entrances, filename = _supplied_original(supplied)
                            if not filename and _history_format(selected.target, filename, entrances.get('material')) == 'html':
                                filename = issue + '.html'
                            acquired[key] = _IssueEntrance(entrances, filename,
                                entrances.get('material'), 'supplied_original')
                    elif issue in selected.ambiguous:
                        context.record(coverage_key, group=selected.coverage_group,
                            status='failed', diagnostic='publication.ambiguous_asset',
                            detail='The issue has multiple unqualified alternatives.')
                    elif issue in selected.assets:
                        asset = selected.assets[issue]
                        saved = retained.get(asset_key(asset))
                        if context.mode in {'rebuild', 'offline'}:
                            if saved is None:
                                context.record(coverage_key, group=selected.coverage_group,
                                    status='missing', diagnostic='original_not_retained')
                            else:
                                acquired[key] = _IssueEntrance({'material': saved.reference},
                                    _history_asset_name(asset), saved.reference, 'retained_original')
                        else:
                            if save_originals:
                                jobs.append((key, 'operation.material.receive', _receive_request(context, asset, saved)))
                            else:
                                jobs.append((key, 'operation.material.acquire_http',
                                             {'target': selected.target, 'inputs': {'locator': asset}}))
                    elif selected.discovery_failure is not None:
                        record_failure(context, coverage_key, selected.discovery_failure, group=selected.coverage_group)
                    else:
                        context.record(coverage_key, group=selected.coverage_group,
                            status='missing', diagnostic='publication_not_observed')
                except FAILURES as error:
                    record_failure(context, coverage_key, error, group=selected.coverage_group)
    return by_key, jobs, acquired, local_assets


def _received(context, key, selected, result, local_assets, *, save_originals=True):
    issue = key[1]
    # A failed receive can surface its acceptance obligation before the HTTP cause.
    if result.outcome == 'failed':
        failure = next((item for item in result.diagnostics if _validation_blocked(item)), None)
        if failure is not None:
            raise ExecutionFailure(failure)
    result.require()
    material = result.output('material')
    if not save_originals and key not in local_assets:
        from stratbox.shared.data.materials.acquisition import FetchEvidence
        evidence = next((fact for fact in reversed(getattr(material, 'lineage', ()))
                         if isinstance(fact, FetchEvidence)), None)
        _stage(context, selected, issue, 'received')
        return _IssueEntrance({'material': material}, _history_asset_name(selected.assets[issue]),
                              material, 'buffered_publication', http_status=getattr(evidence, 'status_code', None))
    if key in local_assets:
        material, original = retained_material(result)
        filename, entrance = asset_filename(local_assets[key]), 'supplied_original'
    else:
        original = result.output('reference')
        filename, entrance = _history_asset_name(selected.assets[issue]), 'observed_source_asset'
    status, parent = None, None
    if context.capture is not None:
        if key not in local_assets:
            status = result.output('evidence').status_code
            if status == 304:
                entrance = 'conditional_reuse'
        if save_originals:
            parent = context.capture.original(selected.target, issue, original, filename or 'source.xlsx')
        _stage(context, selected, issue, 'reused' if status == 304 else 'received')
    return _IssueEntrance({'material': material}, filename, original, entrance, parent, status)



def acquire_issues(context, selections):
    """Receive the whole selected multi-series inventory before extraction.

    Completed remote originals are represented by retained references and exact
    attribution envelopes, so waiting for the acquisition phase holds no file
    bodies or open execution results.
    """
    by_key, jobs, acquired, local_assets = _plan_acquisition(context, selections)
    with phase(context, 'acquisition'):
        with context.completed(jobs, window=parallelism(context)) as results:
            for key, result in results:
                selected, issue = by_key[key], key[1]
                try:
                    acquired[key] = _received(context, key, selected, result, local_assets)
                except FAILURES as error:
                    record_failure(context, selected.coverage_prefix + issue, error, group=selected.coverage_group)
    if context.capture is not None:
        for (target, issue), entrance in acquired.items():
            if entrance.original is not None and entrance.parent is None:
                parent = context.capture.original(target, issue, entrance.original, entrance.filename or 'source.xlsx')
                acquired[target, issue] = replace(entrance, parent=parent)
    return acquired


def _capture_rows(context, target, result, acquired):
    entrance = acquired.get((target, result.issue))
    if context.capture is None or entrance is None or entrance.entrance == 'managed_records':
        return
    if entrance.parent is not None:
        digest = entrance.parent.sha256
    elif target == _ESCROW:
        digest = (entrance.candidate.digest if entrance.candidate is not None
                  else entrance.entrances['material'].identity.sha256)
        if (len(result.dataset.lineage) != 1
                or getattr(result.dataset.lineage[0], 'sha256', None) != digest):
            raise ValueError('The survey observations do not match the selected source bytes.')
    else:
        return
    return context.capture.records(target, result.issue, result.dataset, result.accepted,
        source_sha256=digest, parent=entrance.parent)


def _refresh_request(context, selected, issue, prepared):
    material = prepared.entrances.get('material')
    name = prepared.filename or getattr(material, 'metadata', {}).get('name')
    managed = prepared.entrance == 'managed_original'
    fmt = _history_format(selected.target, name, material)
    operation = _EXTRACT_DOCUMENT if fmt == 'html' else _EXTRACT_WORKBOOK
    if managed or material is not None:
        identity = ByteIdentity(prepared.parent.sha256, prepared.parent.size) if managed else material.identity
        basis = operation, selected.target, issue, identity, name
        cached = cached_dataset(context, basis)
        if cached is not None:
            data, ref = cached
            if data.source_id != selected.target or data.issue_id != issue:
                raise ValueError('The cached data belong to another source or issue.')
            return IssueResult(issue, data, ref, prepared.original, prepared.filename,
                               prepared.entrance, cache_hit=True, http_status=prepared.http_status)
    else:
        basis = None
    entrances = prepared.entrances
    if managed:
        raw = context.capture.space.read(prepared.parent)
        entrances = {'material': Material(raw, source_id=selected.target, metadata={
            'issue_id': issue, 'name': name, 'asset_id': prepared.parent.metadata['asset_id']})}
    parameters = {'format': fmt}
    if name and selected.target.startswith('cbr.corporate_lending.'):
        parameters['source_name'] = name
    return operation, {'target': selected.target, 'inputs': {**entrances, 'issue': issue},
                       'parameters': parameters}, basis


def _extract_issue(context, key, selected, prepared):
    """Suspend at most one client request. Return no live execution handle."""
    issue = key[1]
    if issue in selected.accepted:
        ref = selected.accepted[issue]
        data = context.box.evidence.value(ref, max_bytes=_REPLAY_LIMIT)
        if not isinstance(data, SourceDataset) or data.source_id != selected.target or data.issue_id != issue:
            raise ValueError('The supplied accepted data belong to another source or issue.')
        return IssueResult(issue, data, ref, None, None, 'accepted_dataset', cache_hit=True)
    if prepared.entrance == 'managed_records':
        from stratbox.sdk.analytical.history.escrow_records import restore
        _stage(context, selected, issue, 'records_reused')
        data = restore(context, prepared.parent, issue)
        result = yield 'extraction', 'command.observations.validate', {
            'target': selected.target, 'inputs': {'dataset': data}}, key
        result.require()
        checked = result.output('dataset')
        if checked.source_id != selected.target or checked.issue_id != issue or checked.rows != data.rows:
            raise ValueError('Survey validation changed the selected publication.')
        return IssueResult(issue, checked, result.accepted_use('dataset'), None,
                           prepared.filename, prepared.entrance, cache_hit=True)
    if prepared.candidate is not None:
        material = Material(prepared.candidate.read(), source_id=selected.target, metadata={
            'issue_id': issue, 'name': prepared.filename, 'asset_id': 'main'})
        prepared = replace(prepared, entrances={'material': material})
    request = _refresh_request(context, selected, issue, prepared)
    if isinstance(request, IssueResult):
        return request
    _stage(context, selected, issue, 'extracting')
    operation, kwargs, basis = request
    result = yield 'extraction', operation, kwargs, key
    result.require()
    data, ref = result.output('dataset'), result.accepted_use('dataset')
    if data.issue_id != issue or data.source_id != selected.target:
        raise ValueError('The accepted data belong to another source or issue.')
    if basis is not None:
        remember_dataset(context, basis, ref)
    return IssueResult(issue, data, ref, prepared.original, prepared.filename, prepared.entrance,
                       http_status=prepared.http_status)


def stream_issues(context, selections, consume, *, ready=None, resume=None,
                  save_originals=True, save_records=True):
    """Refill a shared window as each issue passes from receipt to its own transforms.

    The consumer must transfer only a small projection or reference to its
    continuation. The ready queue can then start a dependent product even
    while an unrelated publication is waiting for its source.
    """
    from collections import deque
    from stratbox.sdk.analytical.forms.pipeline import advance_chains
    from stratbox.sdk.analytical.execution.parallel import _BATCH_BYTES

    by_key, jobs, acquired, local_assets = _plan_acquisition(context, selections, save_originals=save_originals)
    pending = {key: (action, arguments) for key, action, arguments in jobs}
    remaining = sorted(by_key, key=lambda key: (key[1], key[0]))
    ready = deque() if ready is None else ready
    peak = max((getattr(v.parent, 'size', 0) for v in acquired.values()), default=0)

    def capacity():
        # A workbook, recovered observations, acceptance and a selected view
        # can overlap. Bound future admissions by the largest measured CSV.
        return min(4, max(1, _BATCH_BYTES // max(1, peak * 4)))

    def chain(key):
        nonlocal peak
        selected, issue = by_key[key], key[1]
        item = None
        try:
            prepared = acquired.pop(key, None)
            if key in pending:
                with phase(context, 'acquisition'):
                    _stage(context, selected, issue, 'receiving')
                    action, arguments = pending.pop(key)
                    try:
                        result = yield 'acquisition', action, arguments, key
                        prepared = _received(context, key, selected, result, local_assets,
                                             save_originals=save_originals)
                        del result
                    except FAILURES as error:
                        if issue not in selected.standby or not _validation_blocked(error):
                            raise
                        label = 'validation/' + selected.coverage_prefix + issue
                        context.expect('validation_requests', (label,), source='publisher_validation',
                                       closed=False, phase='acquisition')
                        record_failure(context, label, error, group='validation_requests')
                        prepared = _local_workbook(context, selected, issue, selected.standby[issue])
            if prepared is not None or issue in selected.accepted:
                if save_originals and prepared is not None and prepared.original is not None and prepared.parent is None:
                    parent = context.capture.original(selected.target, issue, prepared.original,
                                                      prepared.filename or 'source.xlsx')
                    prepared = replace(prepared, parent=parent)
                with phase(context, 'extraction'):
                    if (resume and prepared is not None and prepared.parent is not None
                            and context.mode in {'offline', 'update'} and issue not in selected.accepted):
                        resumed = resume(selected, issue, prepared)
                        if resumed:
                            peak = max(peak, resumed)
                            _stage(context, selected, issue, 'records_reused')
                            return
                    item = yield from _extract_issue(context, key, selected, prepared)
                    _stage(context, selected, issue, 'reused' if item.cache_hit else 'extracted')
                    refs = _capture_rows(context, selected.target, item, {key: prepared}) if save_records else ()
                    if refs:
                        peak = max(peak, sum(ref.size for ref in refs))
                        _stage(context, selected, issue, 'records_ready')
        except FAILURES as error:
            item = None
            record_failure(context, selected.coverage_prefix + issue, error, group=selected.coverage_group)
        consume(selected, issue, item)

    advance_chains(context, map(chain, remaining), capacity=capacity, ready=ready)
    return {'largest_member_bytes': peak, 'window': min(parallelism(context), capacity())}


def iter_acquired_selections(context, selections, acquired):
    """Refill extraction slots across independent source inventories."""
    for batch in issue_batches(context, selections):
        yield from iter_issue_batch(context, batch, acquired)


def issue_batches(context, selections):
    # Bound simultaneous workbook bodies and feed each date to its transforms
    # before starting the next batch. Standalone workspaces retain their pool.
    entries = {(selected.target, issue): selected for selected in selections for issue in selected.requested}
    if context.capture is None:
        yield entries
        return
    window = min(4, parallelism(context))
    keys = sorted(entries, key=lambda key: (key[1], key[0]))
    for start in range(0, len(keys), window):
        yield {key: entries[key] for key in keys[start:start + window]}


def _stage(context, selected, issue, stage):
    if context.capture is not None and hasattr(context, 'stage'):
        context.stage(selected.coverage_group, selected.coverage_prefix + issue, stage)


def iter_issue_batch(context, selection_by_key, acquired):
    jobs, metadata = [], {}
    for key, selected in selection_by_key.items():
        issue = key[1]
        value = None
        with phase(context, 'extraction'):
            try:
                if issue in selected.accepted:
                    ref = selected.accepted[issue]
                    data = context.box.evidence.value(ref, max_bytes=_REPLAY_LIMIT)
                    if not isinstance(data, SourceDataset) or data.source_id != selected.target or data.issue_id != issue:
                        raise ValueError('The supplied accepted data belong to another source or issue.')
                    value = IssueResult(issue, data, ref, None, None, 'accepted_dataset', cache_hit=True)
                elif key in acquired:
                    prepared = acquired[key]
                    request = _refresh_request(context, selected, issue, prepared)
                    if isinstance(request, IssueResult):
                        value = request
                    else:
                        _stage(context, selected, issue, 'extracting')
                        operation, kwargs, basis = request
                        jobs.append((key, operation, kwargs))
                        metadata[key] = basis, prepared
            except FAILURES as error:
                record_failure(context, selected.coverage_prefix + issue, error, group=selected.coverage_group)
        if value is not None:
            _stage(context, selected, issue, 'reused')
            _capture_rows(context, selected.target, value, acquired)
            yield selected.target, value
    with context.completed(jobs, window=parallelism(context)) as results:
        while True:
            value = None
            with phase(context, 'extraction'):
                try:
                    key, result = next(results)
                except StopIteration:
                    return
                selected, issue = selection_by_key[key], key[1]
                basis, prepared = metadata[key]
                try:
                    result.require()
                    data, ref = result.output('dataset'), result.accepted_use('dataset')
                    if data.issue_id != issue or data.source_id != selected.target:
                        raise ValueError('The accepted data belong to another source or issue.')
                    if basis is not None:
                        remember_dataset(context, basis, ref)
                    value = IssueResult(issue, data, ref, prepared.original, prepared.filename, prepared.entrance,
                                        http_status=prepared.http_status)
                    _stage(context, selected, issue, 'extracted')
                except FAILURES as error:
                    record_failure(context, selected.coverage_prefix + issue, error, group=selected.coverage_group)
            if value is not None:
                _capture_rows(context, selected.target, value, acquired)
                yield selected.target, value


def iter_acquired_issues(context, selected, acquired):
    """Yield one selected series through the shared finite extraction phase."""
    for _, value in iter_acquired_selections(context, (selected,), acquired):
        yield value


def collect_issues(context, target, *, date_from, date_to, issues, original_inputs, accepted_issues,
                   source_inputs=None, coverage_prefix='', pool=None):
    selected = select_issues(context, target, date_from=date_from, date_to=date_to, issues=issues,
        original_inputs=original_inputs, accepted_issues=accepted_issues,
        source_inputs=source_inputs, coverage_prefix=coverage_prefix, pool=pool)
    acquired = acquire_issues(context, (selected,))
    return selected.requested, selected.coverage_scope, iter_acquired_issues(context, selected, acquired)


def issue_summary(result):
    return {'issue': result.issue, 'entrance': result.entrance, 'reused': result.cache_hit,
        **({'http_status': result.http_status} if result.http_status is not None else {}),
        'accepted_use': asdict(result.accepted), 'findings': result.dataset.assessment.findings,
        'sha256': tuple(sorted({use.coordinate.material_identity.sha256 for use in result.dataset.source_uses
            if use.coordinate.material_identity is not None}))}


def column_product(context, key, target, view, parameters):
    """Retain a human view with a small, issue-addressed evidence basis."""
    basis = product_basis(target, view.lineage, {
        'projection': 'single_issue_columns', 'assessment': view.assessment, **parameters})
    cached = cached_product(context, basis)
    if cached is not None:
        context.stage('products', key, 'workbook_reused')
        return cached
    context.stage('products', key, 'rendering')
    args = {'target': target, 'inputs': {'view': view,
        'destination': context.relative(context.workspace / 'retained' / 'workbooks')},
        'parameters': {'format': 'xlsx'}}
    with phase(context, 'rendering'):
        result = yield 'rendering', 'operation.product.retain', args, key
        reference = result.require().output('reference')
        remember_product(context, basis, result)
        return reference
