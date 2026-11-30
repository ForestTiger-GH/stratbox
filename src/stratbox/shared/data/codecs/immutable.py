"""Bounded immutable copies of semantic metadata containers."""
from collections.abc import Mapping
from types import MappingProxyType

from stratbox.shared.data.codecs.schema import CodecError


def immutable(value, *, max_nodes=10_000_000, max_depth=128):
    """Freeze container structure; runtime ownership isolates scientific buffers."""
    if type(max_nodes) is not int or max_nodes < 1 or type(max_depth) is not int or max_depth < 1:
        raise CodecError("codec.invalid_limits")
    active, nodes = set(), 0
    def freeze(item, depth=0):
        nonlocal nodes
        nodes += 1
        if nodes > max_nodes or depth > max_depth:
            raise CodecError("codec.structure_limit")
        if not isinstance(item, (Mapping, list, tuple, set, frozenset)):
            return item
        marker = id(item)
        if marker in active:
            raise CodecError("codec.cyclic_value")
        active.add(marker)
        try:
            if isinstance(item, Mapping):
                return MappingProxyType({key: freeze(part, depth + 1) for key, part in item.items()})
            if isinstance(item, (list, tuple)):
                return tuple(freeze(part, depth + 1) for part in item)
            return frozenset(freeze(part, depth + 1) for part in item)
        finally:
            active.remove(marker)
    return freeze(value)
