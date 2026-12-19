"""Logical data positions, independent from physical directories and action stages."""
from enum import Enum
from types import MappingProxyType


class Position(str, Enum):
    EXTERNAL = 'external'
    ORIGINALS = 'originals'
    READABLES = 'readables'
    RECORDS = 'records'
    UNIVERSE = 'universe'
    WIKI = 'wiki'


class Relation(str, Enum):
    DIRECT = 'direct'
    COMPOSED = 'composed'
    DISCOVERY = 'discovery'
    DELIVERY = 'delivery'
    FORBIDDEN = 'forbidden'


def _matrix():
    lookup = dict(zip('EOTRUW', Position))
    pairs = {}
    for kind, codes in (
        (Relation.DIRECT, 'EO ET ER OO OT OR TT TR RR RU RW UU UW WW'),
        (Relation.COMPOSED, 'EU EW OU OW TU TW'),
        (Relation.DISCOVERY, 'EE'),
        (Relation.DELIVERY, 'OE TE RE UE WE'),
        (Relation.FORBIDDEN, 'TO RO RT UO UT UR WO WT WR WU'),
    ):
        for left, right in codes.split():
            pair = lookup[left], lookup[right]
            if pair in pairs:
                raise RuntimeError('Duplicated data position pair')
            pairs[pair] = kind
    if len(pairs) != len(Position) ** 2:
        raise RuntimeError('Incomplete data position matrix')
    return MappingProxyType(pairs)


MATRIX = _matrix()
