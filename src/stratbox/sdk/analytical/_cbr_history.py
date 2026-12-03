"""Finite CBR histories assembled from registered source and product actions."""

from collections import defaultdict
from dataclasses import asdict, dataclass
from datetime import date
import json
from pathlib import Path, PurePosixPath
from tempfile import NamedTemporaryFile
from urllib.parse import urlsplit

from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.data.datasets.models import SourceDataset
from stratbox.shared.data.history import HistoryLimits, RevisionPolicy
from stratbox.shared.data.materials.carriers import Material
from stratbox.shared.data.processing.state import SourceStateKey
from stratbox.shared.data.selection import IssueQuery, publication_key
from stratbox.shared.data.state_evidence import AcceptedUseRef
from stratbox.shared.errors import StratboxError

from ._publication_index import observed_publications
from ._retained import retained_materials


FAILURES = (StratboxError, OSError, ValueError, RuntimeError)
_CACHE_ERRORS = (*FAILURES, TypeError)
_XLSX_MEDIA = 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
_REPLAY_LIMIT = 256 * 1024**2
_WINDOW = 4


@dataclass(frozen=True)
class IssueResult:
    issue: str
    dataset: SourceDataset
    accepted: AcceptedUseRef
    original: object | None
    filename: str | None
    entrance: str
    cache_hit: bool = False


def record_failure(context, key, error):
    context.record(key, status='failed',
        diagnostic=getattr(error, 'diagnostic', None) or getattr(error, 'code', type(error).__name__),
        detail=str(error))


def _reference_file(context, basis):
    return context.workspace / 'history_refs' / (fingerprint((context.box.build_identity, basis)) + '.json')


def cached_dataset(context, basis):
    if context.mode not in {'update', 'offline'}:
        return None
    try:
        ref = AcceptedUseRef(**json.loads(_reference_file(context, basis).read_text(encoding='utf-8')))
        value = context.box.evidence.value(ref, max_bytes=_REPLAY_LIMIT)
    except _CACHE_ERRORS:
        return None
    if isinstance(value, SourceDataset):
        return value, ref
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


def resolved_history(context, target, refs, requested, revision_policy, *, max_rows=1_000_000):
    requested = tuple(sorted(requested))
    policy = RevisionPolicy(expected_issues=requested, conflicts=revision_policy,
        ordered_issues=requested if revision_policy != 'reject' else (),
        ordering_basis='selected reporting issue date' if revision_policy != 'reject' else None,
        max_rows=max_rows, limits=HistoryLimits(max_candidates=max_rows,
            max_coordinates=max_rows, max_witnesses=max_rows))
    basis = 'operation.observations.history', target, refs, policy
    cached = cached_dataset(context, basis)
    if cached is not None:
        return cached
    box = context.box
    with box.invoke('operation.observations.history', target=target,
            inputs={'datasets': tuple(box.evidence.bind(ref) for ref in refs), 'policy': policy}) as history:
        history.require()
        data = history.output('dataset')
        reference = history.accepted_use('dataset')
    remember_dataset(context, basis, reference)
    return data, reference


def product_reference(context, target, ref, parameters):
    box = context.box
    destination = context.relative(context.workspace / 'retained' / 'workbooks')
    with box.invoke('operation.product.retain', target=target,
            inputs={'dataset': box.evidence.bind(ref), 'destination': destination},
            parameters={'format': 'xlsx', **parameters}) as rendered:
        return rendered.require().output('reference')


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


def _select_issues(context, target, date_from, date_to, issues, supplied, source_inputs, pool):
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
    if explicit and not outstanding or not explicit and selected_supplied and context.mode == 'offline' and not source_inputs:
        return tuple(sorted(explicit or selected_supplied)), {}, set(), 'explicit_requested_issues'
    query = IssueQuery(
        mode='exact' if explicit else ('range' if first or last else 'observed'),
        issues=outstanding, date_from=first, date_to=last, formats=('xlsx',),
        ambiguity='report', max_items=1000,
    )
    assets, ambiguous = _publication_selection(context, target, query, source_inputs, pool)
    return tuple(sorted(explicit or selected_supplied | assets.keys() | ambiguous)), assets, ambiguous, (
        'explicit_requested_issues' if explicit else 'observed_index_window')


def _filename(asset):
    return PurePosixPath(urlsplit(asset.locator).path).name


def _start_receive(context, asset, retained):
    destination = context.workspace / 'retained' / 'originals' / fingerprint(
        (asset.source_id, asset.issue_id, asset.asset_id))
    inputs = {'locator': asset, 'destination': context.relative(destination)}
    if retained is not None and retained.baseline is not None:
        inputs['retained'] = retained.baseline
    return context.box.submit('operation.material.receive', target=asset.source_id, inputs=inputs)


def _local_original(target, issue, supplied):
    if isinstance(supplied, (str, Path)):
        path = Path(supplied).expanduser()
        material = Material(path.read_bytes(), _XLSX_MEDIA, target,
            metadata={'issue_id': issue, 'name': path.name})
        return {'material': material}, path.name
    if isinstance(supplied, Material):
        return {'material': supplied}, supplied.metadata.get('name')
    entrances = dict(supplied)
    material = entrances.get('material')
    return entrances, getattr(material, 'metadata', {}).get('name')


def _start_refresh(context, target, issue, entrances, filename, original, entrance):
    material = entrances.get('material')
    name = filename or getattr(material, 'metadata', {}).get('name')
    if material is not None:
        basis = 'scenario.series.refresh', target, issue, material.identity, name
        cached = cached_dataset(context, basis)
        if cached is not None:
            data, ref = cached
            return IssueResult(issue, data, ref, original, filename, entrance, cache_hit=True)
    else:
        basis = None
    params = {'format': 'xlsx'}
    if name and target.startswith('cbr.corporate_lending.'):
        params['source_name'] = name
    handle = context.box.submit('scenario.series.refresh', target=target,
        inputs={**entrances, 'issue': issue}, parameters=params)
    return handle, basis, original, filename, entrance


def _finish_refresh(context, target, issue, pending):
    if isinstance(pending, IssueResult):
        return pending
    handle, basis, original, filename, entrance = pending
    with handle.result() as result:
        result.require()
        data, ref = result.output('dataset'), result.accepted_use('dataset')
    if data.issue_id != issue or data.source_id != target:
        raise ValueError('The accepted data belong to another source or issue.')
    if basis is not None:
        remember_dataset(context, basis, ref)
    return IssueResult(issue, data, ref, original, filename, entrance)


def iter_issues(context, target, requested, assets, ambiguous, originals, accepted, *, coverage_prefix=''):
    """Yield per-issue results while keeping only one bounded window active."""
    def asset_key(asset):
        return SourceStateKey(asset.source_id, asset.issue_id, asset.asset_id)

    keys = [asset_key(asset) for asset in assets.values()]
    retained = retained_materials(context.box, keys) if keys and context.mode != 'refresh' else {}
    for start in range(0, len(requested), _WINDOW):
        receives, pending = {}, {}
        window = requested[start:start + _WINDOW]
        for issue in window:
            key = coverage_prefix + issue
            try:
                if issue in accepted:
                    ref = accepted[issue]
                    data = context.box.evidence.value(ref, max_bytes=_REPLAY_LIMIT)
                    if not isinstance(data, SourceDataset) or data.source_id != target or data.issue_id != issue:
                        raise ValueError('The supplied accepted data belong to another source or issue.')
                    pending[issue] = IssueResult(issue, data, ref, None, None, 'accepted_dataset', cache_hit=True)
                elif issue in originals:
                    entrances, filename = _local_original(target, issue, originals[issue])
                    pending[issue] = _start_refresh(context, target, issue, entrances, filename,
                        entrances.get('material'), 'supplied_original')
                elif issue in ambiguous:
                    context.record(key, status='failed', diagnostic='publication.ambiguous_asset',
                        detail='The issue has multiple unqualified alternatives.')
                elif issue in assets:
                    asset = assets[issue]
                    saved = retained.get(asset_key(asset))
                    if context.mode in {'rebuild', 'offline'}:
                        if saved is None:
                            context.record(key, status='missing', diagnostic='original_not_retained')
                        else:
                            pending[issue] = _start_refresh(context, target, issue,
                                {'material': saved.reference}, _filename(asset), saved.reference, 'retained_original')
                    else:
                        receives[issue] = (asset, _start_receive(context, asset, saved))
                else:
                    context.record(key, status='missing', diagnostic='publication_not_observed')
            except FAILURES as error:
                record_failure(context, key, error)
        for issue, (asset, handle) in receives.items():
            try:
                with handle.result() as result:
                    result.require()
                    pending[issue] = _start_refresh(context, target, issue,
                        {'material': result.output('material')}, _filename(asset),
                        result.output('reference'), 'observed_source_asset')
            except FAILURES as error:
                record_failure(context, coverage_prefix + issue, error)
        for issue in window:
            if issue not in pending:
                continue
            try:
                value = _finish_refresh(context, target, issue, pending[issue])
            except FAILURES as error:
                record_failure(context, coverage_prefix + issue, error)
            else:
                yield value


def collect_issues(context, target, *, date_from, date_to, issues, original_inputs, accepted_issues,
                   source_inputs=None, coverage_prefix='', pool=None):
    originals = _normalize_inputs(original_inputs)
    accepted = _normalize_inputs(accepted_issues)
    requested, assets, ambiguous, coverage_scope = _select_issues(
        context, target, date_from, date_to, issues, originals.keys() | accepted.keys(), source_inputs, pool)
    return requested, coverage_scope, iter_issues(
        context, target, requested, assets, ambiguous, originals, accepted, coverage_prefix=coverage_prefix)


def issue_summary(result):
    return {'issue': result.issue, 'entrance': result.entrance, 'reused': result.cache_hit,
        'accepted_use': asdict(result.accepted), 'findings': result.dataset.assessment.findings,
        'sha256': tuple(sorted({use.coordinate.material_identity.sha256 for use in result.dataset.source_uses
            if use.coordinate.material_identity is not None}))}
