"""Select survey issues by exact source and current edition, independently of storage."""
from stratbox.domains.russia.cbr.common.escrow import record_method
from stratbox.sdk.analytical.history.naming import SOURCE
from stratbox.sdk.space.acquisition.records import record_eligible, records_dataset
from stratbox.sdk.space.intake.recognition import native_issue
from stratbox.sdk.space.planning.inventory import Candidate, InventoryAccess
from stratbox.sdk.space.planning.resolution import Policy, availability


def _window(options):
    wanted = set(map(str, options.get('issues') or ()))
    first, last = str(options.get('date_from') or ''), str(options.get('date_to') or '9999-12-31')
    return lambda day: first <= day <= last and (not wanted or day in wanted)


def deliveries(route, incoming, options):
    """Exclude unrelated dated files before opening or admitting any body."""
    from datetime import date

    selected = _window(options)
    for item in incoming:
        observed = native_issue(route, item.path.name)
        if observed is None:
            try:
                observed = date.fromisoformat(item.path.stem).isoformat()
            except ValueError:
                pass
        dates = tuple(day for day in (item.declared, observed) if day)
        if not dates or any(selected(day) for day in dates):
            yield item


def _heads(access, options, role):
    route = access.space.routes.resolve(SOURCE)
    selected = _window(options)
    heads = {}
    for ref in access.inventory(route.prefix, role):
        day = ref.metadata.get('issue')
        if (ref.metadata.get('target') != SOURCE or not day or not selected(day)
                or not ref.prefix.endswith('/' + route.slot)):
            continue
        if role == 'originals' and ref.member not in ('source.xlsx', 'source.html', 'source.htm'):
            continue
        heads[day] = ref
    return heads


def record_heads(access, options):
    """Keep the last delivery for every issue. Never fall back to an older edition."""
    return _heads(access, options, 'records')


def _valid_method(ref):
    meta = ref.metadata
    day, digest, layout = meta.get('issue'), meta.get('source_sha256'), meta.get('escrow_layout')
    return bool(day and digest and layout and meta.get('escrow_method') == record_method(day, digest, layout))


def eligible(space, ref):
    """Metadata check only. The reader verifies the selected body on demand."""
    return _valid_method(ref) and record_eligible(space, ref, SOURCE)


def prefer_record(space, record, original, save, candidate=None):
    if record is None or not eligible(space, record):
        return False
    digest = record.metadata['source_sha256']
    if candidate is not None:
        return candidate.digest == digest
    if original is not None and original.sha256 != digest:
        order = space.store.delivery_order((original, record))
        return order.get(record.key, 0) > order.get(original.key, 0)
    return not save or original is None or space.store.probe(original) not in {'ready', 'restorable'}


def inputs(space, options):
    access = InventoryAccess(space)
    if options.get('records_only'):
        return record_heads(access, options)
    policy = Policy.for_source(space, SOURCE)
    save = options.get('save_originals', True)
    candidates = {}
    if policy.refresh:
        return {}
    route = space.routes.resolve(SOURCE)
    selected = _window(options)
    inspected = deliveries(route, access.scan(route.prefix), options)
    if save:
        space._admit(SOURCE, inspected=inspected)
    else:
        for day, incoming, digest in space._candidates(SOURCE, inspected=inspected, locators=True):
            if selected(day):
                candidates[day] = Candidate(day, incoming, digest)
    originals = _heads(access, options, 'originals')
    records = record_heads(access, options)
    selected = {}
    for day in sorted(originals.keys() | records.keys() | candidates.keys()):
        original, record, candidate = originals.get(day), records.get(day), candidates.get(day)
        if prefer_record(space, record, original, save, candidate):
            selected[day] = record
            continue
        if candidate is not None:
            selected[day] = candidate
        elif original is not None:
            if availability((space.store.probe(original),), compute=True, policy=policy) == 'fetch':
                continue
            selected[day] = original
    return selected


def restore(context, ref, issue):
    """Authenticate CSV, shell, interpretation, original identity and observation date."""
    space = context.capture.space
    if (ref.role != 'records' or ref.metadata.get('target') != SOURCE or ref.metadata.get('issue') != issue
            or not _valid_method(ref)):
        raise ValueError('The selected survey records have no matching dated method.')
    if space.store.probe(ref) == 'restorable':
        space.store.restore(ref)
    if not record_eligible(space, ref, SOURCE):
        raise ValueError('The selected survey records are incomplete or no longer replayable.')
    data = records_dataset(space, ref, box=context.box)
    digest = ref.metadata['source_sha256']
    edition = data.semantics.get('source_issues', {}).get(issue, {})
    if (data.source_id != SOURCE or data.issue_id != issue or data.semantics.get('source') != 'escrow'
            or any(edition.get(k) != ref.metadata.get(k) for k in ('escrow_layout', 'escrow_method'))
            or len(data.lineage) != 1 or getattr(data.lineage[0], 'sha256', None) != digest
            or not data.source_uses or any(use.coordinate.material_identity != data.lineage[0]
                                         for use in data.source_uses)
            or not data.rows or any(row.get('reporting_date') != issue for row in data.rows)):
        raise ValueError('The retained survey has a conflicting issue or origin.')
    context.capture.select(ref)
    return data
