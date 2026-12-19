"""One checked CSV edition of a verified January calculation."""
from datetime import datetime, timezone
from tempfile import TemporaryDirectory

from stratbox.actions.products.office_density import TABLE_ID
from stratbox.core.storage.filestore import LocalFileStore
from stratbox.sdk.space.acquisition.sources import invoke
from stratbox.sdk.space.execution.staged import _read
from stratbox.sdk.space.derivations import inspect_derivation
from stratbox.sdk.space.results.receipts import receipt
from stratbox.shared.data.assessment import Assessment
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


def publish(space, run, snapshot_id):
    snapshot = inspect_derivation(space, snapshot_id)
    contract = space._catalog.domains.get(TABLE_ID, kind='product').product_contract
    scope = ProductScope(TABLE_ID, 'fixed_scope', (), 'selected', ScopeRef('source', DENSITY_ID),
                         knowledge_policy='pinned', evaluated_at=datetime.now(timezone.utc))
    spec = contract.requirements(scope, space._catalog.identity)
    data = _content(space, snapshot, run.check_cancelled)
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
    if space.universe.snapshot(snapshot_id) != snapshot:
        raise ValueError('universe.snapshot_changed')
    info = {'snapshot': snapshot.pin.to_dict(), 'profile': spec.profiles[0].identity,
            'content': data.identity, 'coverage': 'complete', 'rows': len(data.rows)}
    refs = space.publish_product(TABLE_ID, snapshot_id, {'office-density.csv': body}, metadata=info)
    return receipt(space, TABLE_ID, refs, request={'snapshot_id': snapshot_id},
                   manifest={'model_input': info, 'product_edition': edition,
                             'outcome': {'execution': 'succeeded', 'coverage': 'complete'}})
