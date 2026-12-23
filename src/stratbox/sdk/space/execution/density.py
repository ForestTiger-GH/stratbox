"""One checked CSV edition of a verified January calculation."""
import csv
from datetime import date, datetime, timezone
from decimal import Decimal
from hashlib import sha256
from io import StringIO
from tempfile import TemporaryDirectory

from stratbox.actions.products.office_density import FIELDS, RECORD_SCHEMA, TABLE_ID, direct_content
from stratbox.core.storage.filestore import LocalFileStore
from stratbox.sdk.space.acquisition.sources import invoke
from stratbox.sdk.space.execution.staged import _read
from stratbox.sdk.space.derivations import inspect_derivation
from stratbox.sdk.space.results.receipts import receipt
from stratbox.shared.data.assessment import Assessment
from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.data.space.refs import FileRef
from stratbox.shared.data.datasets.comparison import DENSITY_ID
from stratbox.shared.data.datasets.models import DerivedDataset
from stratbox.shared.data.product_lifecycle import ProductScope
from stratbox.shared.data.qualifications import ScopeRef


def _content(space, snapshot, check):
    rows = []
    for row in space.universe.iter_slice(snapshot.pin, checkpoint=check):
        if (row['status'] != 'derived' or row['measure'] != DENSITY_ID
                or not row['period_start'].endswith('-01-01') or not row['parents']):
            raise ValueError('space.density_coordinate_invalid')
        terms = row['terms']
        rows.append(dict(subject=row['entity'], perimeter=row['perimeter'], period=row['period_start'],
            metric=DENSITY_ID, value=row['value'], unit=row['unit'],
            offices=terms['numerator_value'], population=terms['denominator_value'],
            fact_id=row['fact_id'], snapshot_id=snapshot.snapshot_id))
    if len(rows) != snapshot.facts:
        raise ValueError('space.density_count_mismatch')
    rows.sort(key=lambda row: (row['period'], row['subject'], row['perimeter']))
    return DerivedDataset(DENSITY_ID, tuple(rows), {'model_method': DENSITY_ID,
        'universe_pin': snapshot.pin.to_dict()}, assessment=Assessment('complete'))


def _inputs(query):
    return tuple(ref for role in ('offices', 'population')
                 for refs in (query.get(role, ()),)
                 for ref in ((refs,) if isinstance(refs, FileRef) else refs))


def _basis(meta):
    return fingerprint((RECORD_SCHEMA, meta['comparison_scope'], meta['input_evidence'],
                        meta['table_sha256'], meta['row_count']))


def density_names(info, prefix, basis, digest):
    """The calculation owns its destination independently of any publisher route."""
    period, scope = info['issue'], info['comparison_scope']
    expected = f'russia/derived/regional/office-density/{period[:4]}/{period}/{scope[:24]}'
    names = {'office-density.csv': f'{period[:4]}/{period}--{scope[:16]}--office-density.csv'}
    if (info.get('target') != DENSITY_ID or info.get('schema') != RECORD_SCHEMA
            or info.get('kind') != 'derived' or info.get('coverage') != 'complete'
            or not period.endswith('-01-01') or date.fromisoformat(period).isoformat() != period
            or prefix != expected or _basis(info) != basis or info['table_sha256'] != digest
            or info.get('source_sha256') != info['input_evidence']
            or type(info['row_count']) is not int or not 1 <= info['row_count'] <= 10000
            or info['record_names'] != names):
        raise ValueError('space.density_records_required')
    return names


def retain_density(space, run, outputs, query):
    data = direct_content(outputs)
    stream = StringIO(newline='')
    writer = csv.DictWriter(stream, fieldnames=FIELDS, extrasaction='ignore', lineterminator='\n')
    writer.writeheader()
    writer.writerows(data.rows)
    raw = stream.getvalue().encode('utf-8')
    period = max(row['period'] for row in data.rows)
    digest = outputs['proof']['scope_identity']
    name = 'office-density.csv'
    inputs = fingerprint((tuple((ref.key, ref.sha256) for ref in _inputs(query)), outputs['proof']['snapshot']))
    info = dict(target=DENSITY_ID, asset_id='main', kind='derived', schema=RECORD_SCHEMA, issue=period,
                comparison_scope=digest, table_sha256=sha256(raw).hexdigest(), input_evidence=inputs,
                source_sha256=inputs, row_count=len(data.rows), coverage='complete',
                record_names={name: f'{period[:4]}/{period}--{digest[:16]}--{name}'})
    if parents := _inputs(query):
        info['inputs'] = space.store.snapshot(parents, metadata={'target': DENSITY_ID})
    else:
        info['basis_snapshot'] = list(outputs['proof']['snapshot'])
    run.check_cancelled()
    prefix = f'russia/derived/regional/office-density/{period[:4]}/{period}/{digest[:24]}'
    return space.store.publish('records', prefix, {name: raw}, metadata=info, basis=_basis(info))


def decoded_rows(raw, ref):
    info = ref.metadata
    if (ref.role != 'records' or info.get('schema') != RECORD_SCHEMA or info.get('target') != DENSITY_ID
            or info.get('coverage') != 'complete' or info.get('table_sha256') != ref.sha256
            or sha256(raw).hexdigest() != ref.sha256 or _basis(info) != ref.basis
            or not 1 <= info['row_count'] <= 10000):
        raise ValueError('space.density_records_required')
    reader = csv.DictReader(StringIO(raw.decode('utf-8'), newline=''), strict=True)
    if tuple(reader.fieldnames or ()) != FIELDS:
        raise ValueError('space.density_header_invalid')
    last = ()
    count = 0
    for count, row in enumerate(reader, 1):
        key = row['period'], row['subject'], row['perimeter']
        if (count > info['row_count'] or None in row or not all(key) or key <= last
                or not key[0].endswith('-01-01') or date.fromisoformat(key[0]).isoformat() != key[0]
                or not row['offices'].isdigit() or not row['population'].isdigit() or not int(row['population'])
                or not Decimal(row['value']).is_finite() or Decimal(row['value']) < 0):
            raise ValueError('space.density_coordinate_invalid')
        last = key
        yield dict(row, metric=DENSITY_ID, unit='offices/100000-persons')
    if count != info['row_count'] or last[0] != info['issue']:
        raise ValueError('space.density_count_mismatch')


def publish(space, run, snapshot_id=None, reference=None, **query):
    snapshot = None
    parents = ()
    if snapshot_id:
        snapshot = inspect_derivation(space, snapshot_id)
        data = _content(space, snapshot, run.check_cancelled)
        source = {'snapshot': snapshot.pin.to_dict()}
        request = {'snapshot_id': snapshot_id}
    elif reference is not None:
        if space.store.member(reference.key) != reference:
            raise ValueError('space.density_records_required')
        rows = tuple(decoded_rows(space.read(reference), reference))
        key = reference.metadata['comparison_scope']
        data = DerivedDataset(DENSITY_ID, rows, {'model_method': DENSITY_ID, 'comparison_scope': key},
                              assessment=Assessment('complete'))
        parents = (reference,)
        source = {'comparison_scope': key}
        request = {'reference': reference}
    else:
        from stratbox.sdk.space.comparison import stationary_offices_per_100k
        data = direct_content(stationary_offices_per_100k(space, run=run, **query))
        parents = _inputs(query)
        source = {'comparison_scope': data.semantics['comparison_scope']}
        request = query
    contract = space._catalog.domains.get(TABLE_ID, kind='product').product_contract
    scope = ProductScope(TABLE_ID, 'fixed_scope', (), 'selected', ScopeRef('source', DENSITY_ID),
                         knowledge_policy='pinned', evaluated_at=datetime.now(timezone.utc))
    spec = contract.requirements(scope, space._catalog.identity)
    with TemporaryDirectory(prefix='stratbox-density-') as tmp:
        store = LocalFileStore(tmp)
        with run.open_box(extra_providers={'filestore': store}) as box:
            plan = box.prepare('command.observations.validate', inputs={'dataset': data},
                               parameters={'grain': ('period', 'subject', 'perimeter')})
            accepted = run.record_prepared(box, plan, 'validate', lambda result: result.accepted_use('dataset'))
            member = invoke(box, 'operation.product.member', {'dataset': box.evidence.bind(accepted),
                'key': spec.member_rules[0].key, 'profile': spec.profiles[0], 'destination': 'objects'})
            built = invoke(box, 'operation.product.build', {'requirements': spec, 'members': (member['member'],)})
            body = _read(store, member['reference'])
            edition = built['edition'].identity
    run.check_cancelled()
    if snapshot is not None and space.universe.snapshot(snapshot_id) != snapshot:
        raise ValueError('universe.snapshot_changed')
    info = {**source, 'profile': spec.profiles[0].identity,
            'content': data.identity, 'coverage': 'complete', 'rows': len(data.rows)}
    label = snapshot_id or 'r-' + source['comparison_scope'][:24]
    refs = space.publish_product(TABLE_ID, label, {'office-density.csv': body}, parents=parents, metadata=info)
    return receipt(space, TABLE_ID, refs, request=request,
                   manifest={'model_input': info, 'product_edition': edition,
                             'outcome': {'execution': 'succeeded', 'coverage': 'complete'}})
