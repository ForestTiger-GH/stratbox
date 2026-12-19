"""Finite adapter from a verified space inventory to the regional mart's typed snapshot."""
from __future__ import annotations

from pathlib import Path
import shutil

from stratbox.actions.products.regional_mart.contracts import PREPARED_SCHEMA
from stratbox.actions.products.regional_mart.pilot.profile import SHEETS
from stratbox.shared.data.prepared_inputs.models import InputSnapshot
from stratbox.shared.identity import canonical_manifest_bytes
from stratbox.sdk.space.acquisition.records import regional_profile

_NATIVE = {
    ('cbr.project_finance.escrow', 'xlsx'): 'cbr-escrow-xlsx-v1',
    ('fns.sme', 'json'): 'fns-sme-json-v1',
    ('cbr.service_network.territorial_offices', 'xlsx'): 'cbr-territorial-offices-xlsx-v1',
    ('cbr.service_network.territorial_offices', 'csv'): 'cbr-territorial-offices-csv-v1',
}


def _inputs(space, snapshot_id):
    selected = {}
    if snapshot_id:
        candidates = space.store.load_snapshot(snapshot_id)
    else:
        candidates = (*space.store.list('originals'), *space.store.list('records'))
    order = {} if snapshot_id else space.store.delivery_order(candidates)
    for ref in candidates:
        target = ref.metadata.get('target')
        spec = next((s for s in SHEETS if s.series_id == target), None)
        if not spec:
            continue
        fmt = Path(ref.member).suffix[1:].lower()
        schema = regional_profile(ref) if ref.role == 'records' else None
        if ref.role == 'originals':
            schema = _NATIVE.get((target, fmt))
        elif ref.role != 'records' or fmt != 'csv' or schema != PREPARED_SCHEMA:
            continue
        if not schema:
            continue
        day = ref.metadata.get('source_date', ref.metadata['issue'])
        key = target, day
        previous = selected.get(key)
        if previous:
            prev = previous[0]
            if snapshot_id and prev.role == ref.role:
                raise ValueError(f'Conflicting pinned mart inputs: {key}')
            rank = (order.get(ref.key, 0), ref.revision, ref.build)
            if rank < (order.get(prev.key, 0), prev.revision, prev.build):
                continue
        selected[key] = (ref, spec, day, fmt, schema)
    if not selected:
        raise FileNotFoundError('No admitted regional inputs. Supply dated series or regional-observations-v1.')
    return tuple(selected[key] for key in sorted(selected))


def prepare_mart(space, tmp, options):
    snapshot_id = options.pop('snapshot_id', None)
    if not snapshot_id and space.mode != 'rebuild':
        for sheet in SHEETS:
            space.admit(sheet.series_id)
    selected = _inputs(space, snapshot_id)
    refs = tuple(entry[0] for entry in selected)
    token = space.store.snapshot(refs, metadata={'purpose': 'regional_mart'})
    # This isolated and short-lived view is only for the v1 prepared-input reader.
    root = tmp / 'mart'
    (root / 'catalog/snapshots').mkdir(parents=True)
    (root / 'catalog/layout.json').write_bytes(canonical_manifest_bytes({'layout_version': 1}))
    assets = []
    remaining = 512 * 1024**2
    for i, (ref, spec, day, fmt, schema) in enumerate(selected):
        if ref.size > min(remaining, 16 * 1024**2):
            raise ValueError('Regional input budget exceeded.')
        remaining -= ref.size
        kind = 'original' if ref.role == 'originals' else 'dataset'
        path = f'{kind}s/{i}/data.{fmt}'
        target = root / path
        target.parent.mkdir(parents=True)
        shutil.copyfile(space.store.path(ref), target)
        assets.append(dict(asset_id=f'input-{i}', series_id=spec.series_id, issue_id=ref.metadata['issue'],
                           revision=ref.revision, representation=kind, relative_path=path,
                           size=ref.size, sha256=ref.sha256, format=fmt, schema_id=schema, source_date=day,
                           date_basis=spec.date_basis, source=ref.relative_path, perimeter_id='source-declared',
                           completeness=ref.metadata.get('completeness', 'complete'), selected=True))
    data = canonical_manifest_bytes(dict(schema_version=1, layout_version=1,
                                         snapshot_id=token, status='completed', assets=assets))
    InputSnapshot.from_bytes(data, snapshot_id=token)
    (root / 'catalog/snapshots' / (token + '.json')).write_bytes(data)
    options.update(data_root=root, snapshot_id=token)
    return refs
