"""Close the records stage before pinning the managed regional projection."""
from __future__ import annotations

from dataclasses import replace
from types import SimpleNamespace

from stratbox.actions.products.regional_mart.periods.catalog import POPULATION
from stratbox.actions.products.regional_mart.periods.evidence import _layout_failure
from stratbox.actions.products.regional_mart.periods.inputs import economy_materials, finance
from stratbox.sdk.space.acquisition.failures import session_failed
from stratbox.sdk.space.acquisition.sources import original
from stratbox.sdk.space.acquisition.tables import records
from stratbox.sdk.space.execution.series import _extract
from stratbox.shared.errors import StratboxValueError
from stratbox.shared.errors.failures import ExecutionFailure

from .inputs import _compatible_escrow


def _retained(space, source):
    candidates = []
    for ref in space.inventory(source.target, role='records'):
        meta = ref.metadata
        if (meta.get('source_sha256') == source.sha256 and meta.get('schema') == 'source-observations.v1'
                and meta.get('method_identity') and not meta.get('period_selection')
                and (meta.get('issue') or 'rolling') == source.issue and _compatible_escrow(ref)):
            from stratbox.sdk.space.acquisition.writer import record_method
            if meta['method_identity'] == record_method(space, space.routes.resolve(source.target)):
                candidates.append(ref)
    if not candidates:
        return None
    rank = space.store.delivery_order(candidates)
    chosen = max(candidates, key=lambda ref: rank.get(ref.key, 0))
    state = space.store.probe(chosen)
    if state == 'missing':
        return None
    if state == 'restorable':
        space.store.restore(chosen)
    space.store.verify(chosen)
    return chosen


def _admit(space, ref, source, check, notices):
    target = source.target
    if target == POPULATION:
        raise ValueError('population.regional_records_required')
    retained = _retained(space, source)
    if retained is not None:
        return retained
    if space.mode == 'rebuild':
        raise ValueError('Rebuild requires a records snapshot.')
    route = space.routes.resolve(target)
    item = original(space, target, ref, route.asset_id)
    if target in finance.TARGETS:
        with space.box() as box:
            dataset = _extract(box, route, item, {})
    else:
        sink = SimpleNamespace(checkpoint=check, warn=notices.append)
        dataset, prefix = economy_materials._decode(source, sink)
        if prefix:
            dataset = replace(dataset, rows=tuple(dict(row, evidence_ref=prefix + row['evidence_ref'])
                                                  for row in dataset.rows))
    result, = records(space, target, route, item, dataset)
    if result.role != 'records' or not _compatible_escrow(result):
        raise ValueError('The retained table failed regional qualification.')
    space.store.verify(result)
    return result


def seal(space, refs, selected, checkpoint, notices):
    """Replace originals only by exact authenticated descendants. Retain layout failures in the pin."""
    prepared, rejected = [], []
    by_key = {source.key: source for source in selected}
    for ref in refs:
        checkpoint()
        if ref.role == 'records':
            prepared.append(ref)
            continue
        if ref.role != 'originals':
            raise ValueError('Unexpected input to regional records preparation.')
        source = by_key[ref.key]
        try:
            prepared.append(_admit(space, ref, source, checkpoint, notices))
        except (StratboxValueError, ExecutionFailure) as exc:
            if session_failed(exc) or getattr(exc, 'outcome', None) in ('cancelled', 'unknown'):
                raise
            if isinstance(exc, StratboxValueError) and not _layout_failure(source, exc):
                raise
            condition = getattr(exc, 'context', {}).get('condition', '')
            rejected.append(dict(target=source.target, issue=source.issue, name=source.name,
                                 key=ref.key, sha256=ref.sha256, code=exc.code, condition=condition))
            notices.append(f'{source.target} {source.name}: {exc.code}')
    return tuple(prepared), rejected
