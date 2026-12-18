"""Write and verify managed run receipts against exact storage snapshots."""
from __future__ import annotations

from uuid import uuid4

from stratbox.shared.data.space.layout import relative_path
from stratbox.sdk._requests import logical, request_digest
from stratbox.sdk.analytical.execution.run_state import read_json, write_json
from stratbox.sdk.space.contracts import SpaceResult, _reports, _report_digest
from stratbox.sdk.space.results.lineage import _action_path, _action_rows, _validate_keys


def _manifest(store, task, run_id):
    _validate_keys(task, run_id)
    return store.checked(f'.stratbox/runs/{task}/{run_id}/manifest.json')


def _lineage_digest(doc):
    fields = ('space_lineage', 'outcome', 'children', 'failures', 'batch_result_keys')
    return request_digest({k: doc[k] for k in fields if k in doc})


def receipt(space, task, refs, *, manifest=None, roles=None, dataset=None, assessment=None,
            children=(), run_id=None, outcome='succeeded', request=None):
    """Only exact, verified members appear in the reopenable run receipt."""
    refs = tuple({r.key: r for r in refs}.values())
    doc = dict(manifest or {})
    access = getattr(space, '_publisher_access', None)
    if access is not None and (summary := access.summary()):
        # Cumulative within a top-level plan, including nested source tasks.
        doc['publisher_access'] = summary
    if access is not None and (failures := space._index_pool.summary()):
        doc['publisher_index_failures'] = failures
    from stratbox.sdk.space.session import current_run
    run = current_run(space)
    if run is not None:
        run_id = run.run_id
    info = doc.setdefault('task', {'name': task, 'run_id': run_id or uuid4().hex})
    doc.setdefault('outcome', {'execution': outcome})
    doc['space_id'] = space.store.space_id
    doc['routes_digest'] = space.routes.digest
    doc['space_roles'] = roles or {}
    doc['space_members'] = [r.key for r in refs]
    if request is not None:
        doc['space_request'] = logical(request)
    meta = {'task': task, 'routes': space.routes.digest, 'roles': doc['space_roles'],
            'outcome': doc['outcome']['execution']}
    if 'reuse_basis' in doc:
        meta['reuse_basis'] = request_digest(doc['reuse_basis'])
    if _reports(doc):
        meta['reports'] = _report_digest(doc)
    if run is not None:
        if info['run_id'] != run_id or info['name'] != task or run.plan.task != task:
            raise ValueError('Mismatched managed run identity.')
        lineage, rows = run.lineage(doc)
        if len(rows) > 32:
            write_json(_action_path(space.store, task, run_id), rows)
            lineage['actions_sha256'] = request_digest(rows)
        elif rows:
            lineage['actions'] = rows
        doc['space_lineage'] = lineage
        meta['lineage'] = _lineage_digest(doc)
    doc['space_snapshot'] = space.store.snapshot(refs, metadata=meta)
    path = _manifest(space.store, task, info['run_id'])
    write_json(path, doc)
    return SpaceResult(space.store, path, doc, refs, dataset, assessment, tuple(children))


def reopen(space, task, run_id, *, preview=False):
    path = _manifest(space.store, task, run_id)
    doc = read_json(path)
    if (doc['task']['name'] != task or doc['task']['run_id'] != run_id
            or doc['space_id'] != space.store.space_id):
        raise ValueError('Run does not belong to this space.')
    snapshot = doc['space_snapshot']
    refs = (space.store.inspect_snapshot if preview else space.store.load_snapshot)(snapshot)
    original = space.store.snapshot_info(snapshot)
    metadata = original['metadata']
    expected = {'task': task, 'routes': doc['routes_digest'], 'roles': doc['space_roles'],
                'outcome': doc['outcome']['execution']}
    if 'reuse_basis' in metadata:
        expected['reuse_basis'] = request_digest(doc['reuse_basis'])
    if 'reports' in metadata:
        expected['reports'] = _report_digest(doc)
    if 'space_lineage' in doc or 'batch_result_keys' in doc:
        expected['lineage'] = _lineage_digest(doc)
    if metadata != expected or doc['space_members'] != [r.key for r in refs]:
        raise ValueError('Run differs from its verified inventory.')
    _action_rows(space.store, doc)
    if task == 'regional_mart':
        products = tuple(ref for ref in refs if ref.role == 'wiki')
        if products and products[0].prefix.split('/')[-1].removesuffix('-partial') in {'ru-core', 'ru-macro'}:
            from stratbox.actions.products.regional_mart.periods.publication import check_edition
            index = check_edition(space.store, products)
            if (index['outcome']['execution'] != doc['outcome']['execution']
                    or index['input_snapshot'] != doc.get('input_snapshot', index['input_snapshot'])
                    or index['scope'] != doc.get('scope', index['scope'])
                    or index['profile'] != doc.get('settings', {}).get('profile', index['profile'])):
                raise ValueError('Regional receipt differs from the verified edition.')
    # A migrated snapshot retains immutable keys but may now present shorter paths.
    roles = doc['space_roles']
    if roles:
        doc['space_roles'] = {ref.relative_path: roles[item['relative_path']]
                              for ref, item in zip(refs, original['members']) if item['relative_path'] in roles}
    assessment = None
    if task == "scenario.series.refresh" and any(
            ref.role == "records" and ref.metadata.get("tables")
            and ref.metadata.get("publication_channel") in {"bulletin", "operational"} for ref in refs):
        from stratbox.sdk.space.acquisition.population import pair_assessment
        assessment = pair_assessment(tuple(r for r in refs if r.role == "records"))
    return SpaceResult(space.store, path, doc, refs, assessment=assessment)
