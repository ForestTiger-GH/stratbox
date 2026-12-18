"""Replay verified evidence using exact dependency and request identities."""
from collections import Counter, defaultdict
from dataclasses import asdict, replace
from datetime import date
from importlib.metadata import PackageNotFoundError, version
import json
from pathlib import Path
from tempfile import NamedTemporaryFile
from time import monotonic
from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.data.datasets.models import SourceDataset
from stratbox.shared.data.history import HistoryLimits, RevisionPolicy
from stratbox.shared.data.materials.carriers import ImmutableMaterialRef
from stratbox.shared.data.state_evidence import AcceptedUseRef
from stratbox.shared.errors import StratboxError
from stratbox.sdk.analytical.execution.measurements import phase
from stratbox.sdk.analytical._retained import _available


FAILURES = (StratboxError, OSError, ValueError, RuntimeError)
_CACHE_ERRORS = (*FAILURES, TypeError)
_REPLAY_LIMIT = 256 * 1024**2
_EXTRACT_WORKBOOK = 'operation.series.extract_workbook'
_EXTRACT_DOCUMENT = 'operation.series.extract_document'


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
