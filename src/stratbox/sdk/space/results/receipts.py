"""Write and verify managed run receipts against exact storage snapshots."""
from __future__ import annotations

from uuid import uuid4

from stratbox.shared.data.space.layout import relative_path
from stratbox.sdk._requests import logical, request_digest
from stratbox.sdk.analytical.execution.run_state import read_json, write_json
from stratbox.sdk.space.contracts import SpaceResult, _reports, _report_digest
from stratbox.sdk.space.results.uses import bind_outputs, check_outputs, result_digest
from stratbox.sdk.space.results.lineage import _action_path, _action_rows, _validate_keys


def _manifest(store, task, run_id):
    _validate_keys(task, run_id)
    return store.checked(f'.stratbox/runs/{task}/{run_id}/manifest.json')


def _lineage_digest(doc):
    fields = ('space_lineage', 'outcome', 'children', 'failures', 'batch_result_keys')
    return request_digest({k: doc[k] for k in fields if k in doc})


def receipt(space, task, refs, *, manifest=None, roles=None, dataset=None, assessment=None,
            children=(), run_id=None, outcome='succeeded', request=None, values=None):
    """Only exact, verified members appear in the reopenable run receipt."""
    ordered = tuple(refs)
    members = {}
    for ref in ordered:
        if members.setdefault(ref.key, ref) != ref or ref.space_id != space.store.space_id:
            raise ValueError('Conflicting or foreign member.')
    refs = tuple(members.values())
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
    doc['catalog_identity'] = space._catalog.identity
    bind_outputs(doc, refs, children)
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
    meta['result_digest'] = result_digest(doc)
    doc['space_snapshot'] = space.store.snapshot(refs, metadata=meta)
    path = _manifest(space.store, task, info['run_id'])
    _write_result(space.store, path, doc)
    return SpaceResult(space.store, path, doc, refs, dataset, assessment, tuple(children), values)


_PAGE_ROWS = 512
_PAGE_LIMIT = 16384


def _page(store, task, run_id, index):
    _validate_keys(task, run_id)
    return store.checked(f'.stratbox/runs/{task}/{run_id}/uses-{index:05}.json')


def _write_result(store, path, doc):
    rows = doc['output_uses']
    if len(rows) <= _PAGE_ROWS:
        write_json(path, doc)
        return
    if len(rows) > _PAGE_ROWS * _PAGE_LIMIT:
        raise ValueError('Too many managed output uses.')
    entry = dict(doc)
    entry.pop('output_uses')
    pages = []
    for i, start in enumerate(range(0, len(rows), _PAGE_ROWS)):
        page = rows[start:start + _PAGE_ROWS]
        write_json(_page(store, doc['task']['name'], doc['task']['run_id'], i), page)
        pages.append([len(page), request_digest(page)])
    entry['output_pages'] = pages
    write_json(path, entry)


def _read_result(store, path, task, run_id):
    doc = read_json(path)
    if 'output_pages' in doc:
        pages = doc.pop('output_pages')
        if not isinstance(pages, list) or not 1 <= len(pages) <= _PAGE_LIMIT or 'output_uses' in doc:
            raise ValueError('Invalid output manifest.')
        rows = []
        for i, (count, digest) in enumerate(pages):
            source = _page(store, task, run_id, i)
            if source.is_symlink() or source.stat().st_size > 64 * 1024**2:
                raise ValueError('Invalid output page.')
            part = read_json(source)
            if (not isinstance(part, list) or not 1 <= len(part) <= _PAGE_ROWS or len(part) != count
                    or request_digest(part) != digest):
                raise ValueError('Corrupt output page.')
            rows.extend(part)
        doc['output_uses'] = rows
    if 'output_uses' not in doc:
        raise ValueError('Historical receipt. Inspect it with the migration audit before reusing data.')
    return doc


def reopen(space, task, run_id, *, preview=False):
    path = _manifest(space.store, task, run_id)
    doc = _read_result(space.store, path, task, run_id)
    if (doc['task']['name'] != task or doc['task']['run_id'] != run_id
            or doc['space_id'] != space.store.space_id):
        raise ValueError('Run does not belong to this space.')
    snapshot = doc['space_snapshot']
    refs = space.store.inspect_snapshot(snapshot)
    original = space.store.snapshot_info(snapshot)
    metadata = original['metadata']
    expected = {'task': task, 'routes': doc['routes_digest'], 'roles': doc['space_roles'],
                'outcome': doc['outcome']['execution']}
    check_outputs(doc, refs, original)
    expected['result_digest'] = metadata['result_digest']
    if 'reuse_basis' in metadata:
        expected['reuse_basis'] = request_digest(doc['reuse_basis'])
    if 'reports' in metadata:
        expected['reports'] = _report_digest(doc)
    if 'space_lineage' in doc or 'batch_result_keys' in doc:
        expected['lineage'] = _lineage_digest(doc)
    if metadata != expected or doc['space_members'] != [r.key for r in refs]:
        raise ValueError('Run differs from its verified inventory.')
    _action_rows(space.store, doc)
    if not preview:
        for ref in refs:
            space.store.verify(ref)
    if task == 'regional_mart':
        products = tuple(ref for ref in refs if ref.role == 'wiki')
        from stratbox.actions.products.regional_mart.contracts import PERIOD_PROFILES
        if products and products[0].prefix.split('/')[-1].removesuffix('-partial') in PERIOD_PROFILES:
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
    values = None
    proof = doc.get('value_proof', {})
    if 'snapshot' in proof:
        stored = proof['snapshot']
        if not preview:
            actual = space.universe.snapshot(stored['snapshot_id'])
            if logical(actual.to_dict()) != stored:
                raise ValueError('Universe receipt no longer matches the committed snapshot.')
        values = {'snapshot': stored}
    result = SpaceResult(space.store, path, doc, refs, assessment=assessment, values=values)
    if task == 'statistical.goals':
        from .leases import NamedResult
        return NamedResult(result)
    return result
