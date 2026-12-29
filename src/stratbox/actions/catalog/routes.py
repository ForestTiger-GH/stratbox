"""Compile placement from the same immutable publisher records that own methods."""
from __future__ import annotations

from dataclasses import replace

from stratbox.shared.data.space.routes import Route, RouteIndex


def _check_numeric_selectors(routes, numbered):
    """Exact declarations may refine a numbered feed, never redirect it."""
    for selector in numbered:
        for other in numbered:
            if other is selector:
                continue
            if (other.target == selector.target and
                    (other.asset_id.startswith(selector.asset_id) or selector.asset_id.startswith(other.asset_id))):
                raise ValueError(f'Overlapping asset selectors for {selector.target}')
            if (other.prefix == selector.prefix and
                    (other.slot.startswith(selector.slot) or selector.slot.startswith(other.slot))):
                raise ValueError(f'Overlapping numbered slots for {selector.prefix}')
        for route in routes:
            if route.target == selector.target:
                generated = selector.for_asset(route.asset_id)
                if generated is not None and generated != route:
                    raise ValueError(f'Conflicting numbered asset {route.asset_id}')
            if route.prefix == selector.prefix and route.slot.startswith(selector.slot):
                suffix = route.slot[len(selector.slot):]
                generated = selector.for_asset(selector.asset_id + suffix)
                if generated and (route.publication_id, route.asset_id) != (generated.publication_id, generated.asset_id):
                    raise ValueError(f'Conflicting numbered slot {route.slot}')


def compile_routes(catalog) -> RouteIndex:
    entries, numbered, products = [], [], {}
    prefixes, slots = set(), set()
    for product in catalog.products():
        if product.placement is not None:
            if product.placement in products.values():
                raise ValueError(f'Duplicate product placement {product.placement}')
            products[product.id] = product.placement
    for domain in catalog.domains.values():
        feeds = domain.common.get('publications', {})
        for feed in feeds.values():
            if feed.purpose == 'data':
                continue
            bindings = [asset for collection in domain.collections for asset in collection.assets
                        if asset.publication_id == feed.id]
            if feed.purpose == 'observation_only' and bindings:
                raise ValueError(f'Observation feed cannot have a material placement: {feed.id}')
            if feed.purpose == 'readable_release' and (len(bindings) != 1
                    or any(asset.entry_role != 'readables' or asset.asset_id != 'main'
                           or asset.partition != 'native' or asset.digits or asset.uses or asset.purposes
                           for asset in bindings)):
                raise ValueError(f'Release requires a single readable placement: {feed.id}')
        # A calculation-only or unmanaged extension need not own a data space.
        if not domain.collections:
            continue
        sources = {**domain.series, **{key: feed for key, feed in feeds.items()
                                      if feed.purpose != 'observation_only'}}
        covered = set()
        for collection in domain.collections:
            prefix = collection.prefix
            if prefix in prefixes:
                raise ValueError(f'Duplicate source collection {prefix}')
            prefixes.add(prefix)
            for asset in collection.assets:
                owner = asset.publication_id
                if owner not in sources or (asset.digits and owner not in feeds):
                    raise ValueError(f'Unknown publication {owner} in {domain.id}')
                if (prefix, asset.slot) in slots:
                    raise ValueError(f'Duplicate material slot {prefix}/{asset.slot}')
                slots.add((prefix, asset.slot))
                for target in (owner, *asset.uses):
                    if target != owner and target not in domain.series:
                        raise ValueError(f'Unknown series {target} in {domain.id}')
                    record = sources[target]
                    publication = getattr(record, 'publication', None)
                    feed = getattr(publication, 'feed_id', None)
                    if feed and (owner, asset.asset_id) != (feed, publication.feed_asset_id):
                        raise ValueError(f'Conflicting publication binding for {target}')
                    formats = tuple(sorted(record.descriptor.formats))
                    aliases = ('main',) if target != owner and asset.asset_id != 'main' else ()
                    profile = asset.profile or collection.profile
                    if profile and target in feeds:
                        profile = replace(profile, reader=None, calculable=False, requires=())
                    route = Route(target, prefix, asset.slot, asset.partition, asset.asset_id,
                                  owner, asset.entry_role, formats, asset.purposes, aliases, asset.digits, profile,
                                  release_only=record.descriptor.purpose == 'readable_release')
                    (numbered if asset.digits else entries).append(route)
                    covered.add(target)
        missing = sources.keys() - covered
        if missing:
            raise ValueError(f'Missing source placements: {sorted(missing)}')
    _check_numeric_selectors(entries, numbered)
    return RouteIndex(tuple(entries), products, tuple(numbered))
