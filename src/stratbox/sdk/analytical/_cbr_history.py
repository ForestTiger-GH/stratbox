"""Finite CBR histories assembled from registered source and product actions."""

from collections import Counter, defaultdict
from dataclasses import asdict, dataclass, field, replace
from datetime import date
from importlib.metadata import PackageNotFoundError, version
import json
from pathlib import Path
from tempfile import NamedTemporaryFile
from time import monotonic

from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.data.datasets.models import SourceDataset
from stratbox.shared.data.history import HistoryLimits, RevisionPolicy
from stratbox.shared.data.materials.carriers import ImmutableMaterialRef, Material
from stratbox.shared.data.processing.state import SourceStateKey
from stratbox.shared.data.publications import PublicationAsset
from stratbox.shared.data.selection import IssueQuery, publication_key
from stratbox.shared.data.state_evidence import AcceptedUseRef
from stratbox.shared.data.space.refs import FileRef
from stratbox.shared.errors import StratboxError
from stratbox.shared.errors.failures import ExecutionFailure
from stratbox.shared.identity import ByteIdentity

from .._space_sources import asset_filename
from ._file_originals import RETAIN_FILE, retained_material
from ._measurements import phase
from ._parallel import parallelism
from ._publication_index import observed_publications
from ._retained import _available, retained_materials


FAILURES = (StratboxError, OSError, ValueError, RuntimeError)
_CACHE_ERRORS = (*FAILURES, TypeError)
_REPLAY_LIMIT = 256 * 1024**2
_EXTRACT_WORKBOOK = 'operation.series.extract_workbook'
_EXTRACT_DOCUMENT = 'operation.series.extract_document'
_ESCROW = 'cbr.project_finance.escrow'


def _history_asset_name(asset):
    if asset.source_id == _ESCROW and asset.format == 'html' and asset.metadata.get('discovery') != 'caller_local':
        return asset.issue_id + '.html'
    return asset_filename(asset)


def _history_format(target, name, material=None):
    if target == _ESCROW:
        media = (getattr(material, 'media_type', '') or '').partition(';')[0].casefold()
        if media == 'text/html' or (name and str(name).lower().endswith(('.htm', '.html'))):
            return 'html'
        if isinstance(material, Material) and material.data[:256].lstrip().lower().startswith((b'<!doctype html', b'<html')):
            return 'html'
    return 'xlsx'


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


def record_failure(context, key, error, *, group='units', product_key=None):
    code = getattr(error, 'code', type(error).__name__)
    status = 'not_attempted' if code == 'http.origin_suspended' else 'failed'
    context.record(key, group=group, status=status,
        diagnostic=getattr(error, 'diagnostic', None) or code,
        detail=str(error))
    if product_key is not None:
        context.fail_product(product_key, status='unknown' if getattr(error, 'outcome', None) == 'unknown'
            else 'failed', diagnostic=code)


def history_dependencies():
    versions = {}
    for name in ('numpy', 'openpyxl', 'pandas'):
        try:
            versions[name] = version(name)
        except PackageNotFoundError:
            versions[name] = None
    return versions


def reference_key(build_identity, versions, basis):
    return fingerprint((build_identity, versions, basis))


def _reference_file(context, basis):
    versions = getattr(context, '_history_dependencies', None)
    if versions is None:
        context._history_dependencies = versions = history_dependencies()
    key = reference_key(context.box.build_identity, versions, basis)
    return context.workspace / 'history_refs' / (key + '.json')


def _replay(context, basis, state, *, seconds=0):
    counters = getattr(context, '_history_replay', None)
    if counters is None:
        counters = context._history_replay = defaultdict(Counter)
    action = counters[basis[0]]
    action[state] += 1
    action['seconds'] += seconds


def replay_summary(context):
    return {action: {**counts, 'seconds': round(counts['seconds'], 6)}
        for action, counts in sorted(getattr(context, '_history_replay', {}).items())}


def _saved_reference(context, basis):
    return AcceptedUseRef(**json.loads(_reference_file(context, basis).read_text(encoding='utf-8')))


def _cached_value(context, basis):
    if context.mode not in {'update', 'offline'}:
        _replay(context, basis, 'bypass')
        return None
    started = monotonic()
    try:
        ref = _saved_reference(context, basis)
        value = context.box.evidence.value(ref, max_bytes=_REPLAY_LIMIT)
    except FileNotFoundError:
        _replay(context, basis, 'miss', seconds=monotonic() - started)
        return None
    except _CACHE_ERRORS as error:
        code = getattr(error, 'code', type(error).__name__)
        reason = ('payload_missing' if code in {'evidence.object_missing', 'evidence.payload_unavailable'}
            else 'identity_error' if code == 'evidence.object_corrupt' else 'unusable')
        _replay(context, basis, reason, seconds=monotonic() - started)
        return None
    _replay(context, basis, 'hydrated', seconds=monotonic() - started)
    return value, ref


def cached_dataset(context, basis):
    cached = _cached_value(context, basis)
    if cached is not None and isinstance(cached[0], SourceDataset):
        _replay(context, basis, 'hit')
        return cached
    return None


def remember_dataset(context, basis, ref):
    target = _reference_file(context, basis)
    target.parent.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile(mode='w', encoding='utf-8', dir=target.parent, delete=False) as handle:
        temporary = Path(handle.name)
        try:
            json.dump(asdict(ref), handle, sort_keys=True)
            handle.close()
            temporary.replace(target)
        finally:
            temporary.unlink(missing_ok=True)


def history_request(context, target, refs, requested, revision_policy, *, max_rows=1_000_000):
    requested = tuple(sorted(requested))
    policy = RevisionPolicy(expected_issues=requested, conflicts=revision_policy,
        ordered_issues=requested if revision_policy != 'reject' else (),
        ordering_basis='selected reporting issue date' if revision_policy != 'reject' else None,
        max_rows=max_rows, limits=HistoryLimits(max_candidates=max_rows,
            max_coordinates=max_rows, max_witnesses=max_rows))
    basis = 'operation.observations.history', target, refs, policy
    arguments = {'target': target, 'inputs': {
        'datasets': tuple(context.box.evidence.bind(ref) for ref in refs), 'policy': policy}}
    return basis, arguments


def resolved_history(context, target, refs, requested, revision_policy, *, max_rows=1_000_000):
    basis, arguments = history_request(context, target, refs, requested, revision_policy, max_rows=max_rows)
    cached = cached_dataset(context, basis)
    if cached is not None:
        return cached
    with phase(context, 'calculation'), context.invoke('operation.observations.history', **arguments) as history:
        history.require()
        data = history.output('dataset')
        reference = history.accepted_use('dataset')
    remember_dataset(context, basis, reference)
    return data, reference


def product_request(context, target, ref, parameters):
    destination = context.relative(context.workspace / 'retained' / 'workbooks')
    return {'target': target, 'inputs': {'dataset': context.box.evidence.bind(ref), 'destination': destination},
            'parameters': {'format': 'xlsx', **parameters}}


def product_basis(target, ref, parameters):
    return 'operation.product.retain', target, ref, {'format': 'xlsx', **parameters}


def cached_product(context, basis):
    cached = _cached_value(context, basis)
    if cached is None:
        return None
    reference, _ = cached
    if isinstance(reference, ImmutableMaterialRef) and _available(context.box, context.store, reference):
        _replay(context, basis, 'hit')
        return reference
    _replay(context, basis, 'retention_unavailable')
    return None


def remember_product(context, basis, result, *, output='reference'):
    refs = result.accepted_uses.get(output, ())
    if len(refs) == 1:
        try:
            remember_dataset(context, basis, refs[0])
        except OSError:
            _replay(context, basis, 'index_unavailable')


def product_reference(context, target, ref, parameters):
    basis = product_basis(target, ref, parameters)
    cached = cached_product(context, basis)
    if cached is not None:
        return cached
    with phase(context, 'rendering'), context.invoke('operation.product.retain',
            **product_request(context, target, ref, parameters)) as rendered:
        reference = rendered.require().output('reference')
        remember_product(context, basis, rendered)
        return reference


def _normalize_issues(values):
    dated = tuple(date.fromisoformat(str(value)).isoformat() for value in values)
    if len(dated) != len(set(dated)):
        raise ValueError('Issue dates must be distinct.')
    return dated


def _normalize_inputs(values):
    supplied = values or {}
    return dict(zip(_normalize_issues(supplied), supplied.values(), strict=True))


def _publication_selection(context, target, query, source_inputs, pool):
    selection, report, listing = observed_publications(context, target, query, pool=pool, **(source_inputs or {}))
    groups = defaultdict(list)
    for asset in selection.entries:
        groups[asset.issue_id].append(asset)
    ambiguous = {asset.issue_id for asset in listing.entries if publication_key(asset) in report.ambiguous}
    ambiguous.update(issue for issue, assets in groups.items() if len(assets) > 1)
    return {issue: assets[0] for issue, assets in groups.items() if issue not in ambiguous}, ambiguous


def _validation_blocked(error):
    # A missing/withdrawn file and invalid content are not transport outages.
    return (getattr(error, 'outcome', None) != 'cancelled' and getattr(error, 'code', '') in {
        'http.origin_suspended', 'http.forbidden', 'http.rate_limited', 'http.server_error',
        'http.connection_failed', 'http.timeout'})


def _select_issues(context, target, date_from, date_to, issues, supplied, source_inputs, pool,
                   *, standby=()):
    first = date.fromisoformat(str(date_from)) if date_from is not None else None
    last = date.fromisoformat(str(date_to)) if date_to is not None else None
    if first is not None and last is not None and first > last:
        raise ValueError('The selected history end precedes its start.')
    explicit = _normalize_issues(issues)
    since, until = (bound.isoformat() if bound is not None else None for bound in (first, last))

    def in_window(issue):
        return (since is None or issue >= since) and (until is None or issue <= until)

    selected_supplied = {issue for issue in supplied if in_window(issue)}
    if not all(map(in_window, explicit)):
        raise ValueError('Explicit issues must lie inside the selected dates.')
    outstanding = tuple(issue for issue in explicit if issue not in selected_supplied)
    # A managed offline inventory is already the complete search domain. A
    # declared issue with no admitted bytes is missing, not a discovery error.
    managed_local = (context.capture is not None and not source_inputs and
                     (context.mode in {'offline', 'rebuild'} or not context.capture.space.network_allowed(target)))
    supplied_window = (context.capture is None and selected_supplied and not source_inputs
                       and context.mode in {'offline', 'rebuild'})
    if (explicit and (not outstanding or managed_local)) or (not explicit and supplied_window):
        return tuple(sorted(explicit or selected_supplied)), {}, set(), 'explicit_requested_issues', None
    if managed_local:
        return tuple(sorted(selected_supplied)), {}, set(), 'observed_space_window', None
    query = IssueQuery(
        mode='exact' if explicit else ('range' if first or last else 'observed'),
        issues=outstanding, date_from=first, date_to=last,
        formats=('xlsx', 'html') if target == _ESCROW else ('xlsx',),
        ambiguity='report', max_items=1000,
    )
    try:
        assets, ambiguous = _publication_selection(context, target, query, source_inputs, pool)
    except FAILURES as error:
        if getattr(error, 'outcome', None) == 'cancelled':
            raise
        if _validation_blocked(error):
            selected_supplied.update(day for day in standby if in_window(day))
        if not explicit:
            if context.capture is None or not selected_supplied:
                raise
            return tuple(sorted(selected_supplied)), {}, set(), 'observed_space_window', error
        return tuple(sorted(explicit)), {}, set(), 'explicit_requested_issues', error
    return tuple(sorted(explicit or selected_supplied | assets.keys() | ambiguous)), assets, ambiguous, (
        'explicit_requested_issues' if explicit else 'observed_index_window'), None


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
class HistorySelection:
    target: str
    requested: tuple[str, ...]
    coverage_scope: str
    assets: dict
    ambiguous: set
    originals: dict
    accepted: dict
    coverage_prefix: str = ''
    coverage_group: str = 'publications'
    discovery_failure: Exception | None = None
    standby: dict = field(default_factory=dict)


@dataclass(frozen=True)
class _IssueEntrance:
    entrances: dict
    filename: str | None
    original: object | None
    entrance: str
    parent: object | None = None
    http_status: int | None = None


def select_issues(context, target, *, date_from, date_to, issues, original_inputs, accepted_issues,
                  source_inputs=None, coverage_prefix='', coverage_group='publications', pool=None):
    """Freeze a series' independent obligations before any original is received."""
    originals = _normalize_inputs(original_inputs)
    accepted = _normalize_inputs(accepted_issues)
    # A validation request must try the publisher before any retained
    # workbook. A refused index still permits a separate, partial edition.
    standby = {}
    if (context.capture is not None and context.capture.space.reuse == 'validate'
            and context.capture.space.network_allowed(target) and not source_inputs):
        standby, originals = originals, {}
    with phase(context, 'discovery'):
        requested, assets, ambiguous, coverage_scope, discovery_failure = _select_issues(
            context, target, date_from, date_to, issues, originals.keys() | accepted.keys(), source_inputs, pool,
            standby=standby)
    fallback = bool(standby) and _validation_blocked(discovery_failure)
    if fallback:
        originals = standby
    context.expect(coverage_group, (coverage_prefix + issue for issue in requested),
        source=coverage_scope, closed=coverage_scope == 'explicit_requested_issues', phase='extraction')
    if discovery_failure is not None and (coverage_scope == 'observed_space_window' or fallback):
        context.expect('publication_indexes', (target,), source='publisher_index', closed=False, phase='discovery')
        record_failure(context, target, discovery_failure, group='publication_indexes')
    return HistorySelection(target, requested, coverage_scope, assets, ambiguous, originals,
                            accepted, coverage_prefix, coverage_group, discovery_failure, standby)


def _local_workbook(context, selected, issue, ref):
    from ._managed_inputs import history_name
    allowed = ('source.xlsx', 'source.html', 'source.htm') if selected.target == _ESCROW else ('source.xlsx',)
    if (ref.role != 'originals' or ref.metadata['target'] != selected.target
            or ref.metadata['issue'] != issue or ref.member not in allowed):
        raise ValueError('The retained original belongs to another source or issue.')
    context.capture.select(ref)
    return _IssueEntrance({}, history_name(ref), None, 'managed_original', ref)


def _plan_acquisition(context, selections):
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
        retained = retained_materials(context.box, keys) if keys and context.mode != 'refresh' else {}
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
                        if context.capture is not None and isinstance(supplied, FileRef):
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
                            jobs.append((key, 'operation.material.receive', _receive_request(context, asset, saved)))
                    elif selected.discovery_failure is not None:
                        record_failure(context, coverage_key, selected.discovery_failure, group=selected.coverage_group)
                    else:
                        context.record(coverage_key, group=selected.coverage_group,
                            status='missing', diagnostic='publication_not_observed')
                except FAILURES as error:
                    record_failure(context, coverage_key, error, group=selected.coverage_group)
    return by_key, jobs, acquired, local_assets


def _received(context, key, selected, result, local_assets):
    issue = key[1]
    # A failed receive can surface its acceptance obligation before the HTTP cause.
    if result.outcome == 'failed':
        failure = next((item for item in result.diagnostics if _validation_blocked(item)), None)
        if failure is not None:
            raise ExecutionFailure(failure)
    result.require()
    material = result.output('material')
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
    if context.capture is not None and entrance is not None and entrance.parent is not None:
        return context.capture.records(target, result.issue, result.dataset, result.accepted,
            source_sha256=entrance.parent.sha256, parent=entrance.parent)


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


def stream_issues(context, selections, consume, *, ready=None, resume=None):
    """Refill a shared window as each issue passes from receipt to its own transforms.

    The consumer must transfer only a small projection or reference to its
    continuation. The ready queue can then start a dependent product even
    while an unrelated publication is waiting for its source.
    """
    from collections import deque
    from ._form_pipeline import advance_chains
    from ._parallel import _BATCH_BYTES

    by_key, jobs, acquired, local_assets = _plan_acquisition(context, selections)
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
                        prepared = _received(context, key, selected, result, local_assets)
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
                if prepared is not None and prepared.original is not None and prepared.parent is None:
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
                    refs = _capture_rows(context, selected.target, item, {key: prepared})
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
