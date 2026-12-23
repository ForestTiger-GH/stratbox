"""One visible directory per publisher or dated series. Logical keys never move."""
from __future__ import annotations

from stratbox.shared.data.space.layout import coordinate, relative_path


def mode(routes, route):
    """Split dated slots out of mixed collections. Keep peer editions together."""
    if route.partition in {'rolling', 'capture', 'delivery'}:
        return 'domain'
    if any(item.partition == 'rolling' for item in routes.by_prefix[route.prefix]):
        return 'series'
    return 'collection'


def directory(prefix, placement, slot):
    parts = coordinate(prefix).split('/')
    if len(parts) != 4 or placement not in ('domain', 'collection', 'series'):
        raise ValueError('Invalid publication route.')
    if placement == 'collection':
        return prefix
    root = '/'.join(parts[:3])
    if placement == 'domain':
        return root
    if '/' in coordinate(slot):
        raise ValueError('Invalid dated series.')
    return root + '/' + slot


def folder(routes, route):
    return directory(route.prefix, mode(routes, route), route.slot)


def projected(role, prefix, metadata, leaf):
    """Only the registered logical coordinates can determine a public directory."""
    parts = prefix.split('/')
    parent = '/'.join(parts[:4])
    if role in ('originals', 'readables') and 'publication_mode' in metadata:
        placement = metadata['publication_mode']
        if (len(parts) < 6 or '/' in relative_path(leaf)
                or parts[-1] != metadata.get('slot')
                or parts[4] == 'rolling' and placement != 'domain'):
            raise ValueError('Inconsistent public source alias.')
        parent = directory(parent, placement, parts[-1])
    return relative_path('/'.join((role, parent, leaf)))
