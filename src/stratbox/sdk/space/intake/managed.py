"""Admit one unambiguous publisher delivery per source slot."""
from collections import defaultdict


def _heads(space, prefixes):
    groups = defaultdict(list)
    for prefix in sorted(set(prefixes)):
        refs = space.store.list('originals', prefix)
        order = space.store.delivery_order(refs)
        for ref in sorted(refs, key=lambda ref: order.get(ref.key, 0)):
            if ref.member.startswith('source.'):
                groups[ref.metadata['target']].append(ref)
    return groups


def rolling_candidates(space, target, inspected):
    """Only an unambiguous publisher or route name identifies a rolling slot."""
    from stratbox.sdk.space.acquisition.sources import matches_publisher
    route = space.routes.resolve(target)
    allowed = {route.slot, *route.aliases}
    return tuple(item for item in inspected if item.path.stem.lower().replace('_', '-') in allowed
                 or matches_publisher(space._catalog, route, item.path.name))


def intake(space, target, scans):
    if space.mode == 'rebuild':
        return ()
    route = space.routes.resolve(target)
    if route.prefix not in scans:
        scans[route.prefix] = space._scan_collection(route.prefix)
    rows = scans[route.prefix]
    if route.partition == 'rolling':
        rows = rolling_candidates(space, target, rows)
    return space._admit(target, inspected=rows)
