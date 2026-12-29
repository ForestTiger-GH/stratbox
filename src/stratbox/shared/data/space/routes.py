"""Portable, inert placement contracts. Publisher identifiers are opaque."""
from __future__ import annotations

from dataclasses import dataclass, field, replace
from hashlib import sha256
import json
import re
from types import MappingProxyType
from collections.abc import Mapping
from stratbox.shared.data.space.source_profiles import SourceProfile


from stratbox.shared.data.space.layout import LAYOUT_VERSION, SOURCE_ROLES, coordinate

_PARTITIONS = frozenset(('day', 'month', 'quarter', 'year', 'rolling', 'capture', 'native', 'delivery'))
_RESERVED = frozenset(('incoming', 'exports'))


def validate_token(token: str) -> None:
    if (type(token) is not str or len(token) > 48 or not re.fullmatch('[a-z0-9]+(?:-[a-z0-9]+)*', token)
            or token in _RESERVED):
        raise ValueError(f'Invalid directory token: {token!r}')
    coordinate(token)


def _identity(value: str) -> bool:
    return type(value) is str and 0 < len(value) <= 256 and value.strip() == value


@dataclass(frozen=True, slots=True)
class AssetBinding:
    """One physical publication slot and all its declared scientific users.

    For a numbered feed, asset_id and slot are literal prefixes. A positive
    digit count admits a fixed width, a negative count admits canonical decimal
    suffixes of up to that width. Exact bindings may identify reviewed members.
    """

    __semantic_type_id__ = 'space.asset_binding'
    publication_id: str
    asset_id: str
    slot: str
    partition: str
    uses: tuple[str, ...] = ()
    entry_role: str = 'originals'
    purposes: tuple[tuple[str, str], ...] = ()
    digits: int = 0
    profile: SourceProfile | None = None

    def __post_init__(self):
        if self.profile is not None and not isinstance(self.profile, SourceProfile):
            raise ValueError('Invalid asset profile')
        if not _identity(self.publication_id) or not _identity(self.asset_id):
            raise ValueError('Missing source or asset identity')
        if type(self.digits) is not int or abs(self.digits) > 4 or (self.digits and self.uses):
            raise ValueError('Invalid numbered feed declaration')
        validate_token(self.slot + '0' * abs(self.digits))
        if self.partition not in _PARTITIONS or self.entry_role not in SOURCE_ROLES:
            raise ValueError('Invalid partition or entry role')
        uses = tuple(sorted(self.uses))
        if len(set(uses)) != len(uses) or not all(_identity(use) for use in uses):
            raise ValueError('Invalid publication consumers')
        purposes = tuple(sorted((purpose, role) for purpose, role in self.purposes))
        if (len(dict(purposes)) != len(purposes) or
                any(not _identity(p) or r not in SOURCE_ROLES for p, r in purposes)):
            raise ValueError('Invalid purpose binding')
        object.__setattr__(self, 'uses', uses)
        object.__setattr__(self, 'purposes', purposes)


@dataclass(frozen=True, slots=True)
class SourceCollection:
    """A stable four-segment destination shared across source roles."""

    __semantic_type_id__ = 'space.source_collection'
    prefix: str
    assets: tuple[AssetBinding, ...]
    profile: SourceProfile | None = None

    def __post_init__(self):
        if self.profile is not None and not isinstance(self.profile, SourceProfile):
            raise ValueError('Invalid collection profile')
        parts = self.prefix.split('/')
        if (len(parts) != 4 or parts[0] not in {'russia', 'world'} or
                parts[1] not in {'authorities', 'corporate-disclosures', 'surveys'}):
            raise ValueError('Invalid source collection')
        for part in parts:
            validate_token(part)
        assets = tuple(self.assets)
        if not assets or not all(isinstance(asset, AssetBinding) for asset in assets):
            raise ValueError('A source collection requires declared assets')
        object.__setattr__(self, 'assets', tuple(sorted(assets, key=lambda a: (a.publication_id, a.asset_id))))


@dataclass(frozen=True, slots=True)
class Route:
    """Resolved relative placement for one target and material."""

    __semantic_type_id__ = 'space.route'
    target: str
    prefix: str
    slot: str
    partition: str
    asset_id: str
    publication_id: str
    entry_role: str = 'originals'
    formats: tuple[str, ...] = ()
    purposes: tuple[tuple[str, str], ...] = ()
    aliases: tuple[str, ...] = ()
    digits: int = 0
    profile: SourceProfile | None = field(default=None, compare=False)
    release_only: bool = field(default=False, kw_only=True)

    def for_asset(self, asset: str) -> Route | None:
        if not self.digits or not asset.startswith(self.asset_id):
            return None
        suffix = asset[len(self.asset_id):]
        if not suffix.isascii() or not suffix.isdecimal():
            return None
        if self.digits > 0 and len(suffix) != self.digits:
            return None
        if self.digits < 0 and (len(suffix) > -self.digits or len(suffix) > 1 and suffix.startswith('0')):
            return None
        return replace(self, slot=self.slot + suffix, asset_id=asset, digits=0)

    def for_purpose(self, purpose: str | None) -> Route:
        if purpose is None:
            return self
        purpose = {'dbf_csv': 'dbf-to-csv', 'operation.dbf.export_csv': 'dbf-to-csv',
                   'source-file': 'originals', 'source-observations': 'records'}.get(purpose, purpose)
        role = dict(self.purposes).get(purpose, purpose)
        if self.release_only and role != 'readables':
            raise ValueError(f'Only readable releases are admitted for {self.target}')
        if role not in SOURCE_ROLES:
            raise ValueError(f'Unknown material purpose {purpose!r} for {self.target}')
        return self if role == self.entry_role else replace(self, entry_role=role)

    def descriptor(self) -> dict:
        return dict(target=self.target, prefix=self.prefix, slot=self.slot, partition=self.partition,
                    asset_id=self.asset_id, publication_id=self.publication_id, entry_role=self.entry_role,
                    formats=list(self.formats), purposes=dict(self.purposes), aliases=list(self.aliases),
                    digits=self.digits, **({'release_only': True} if self.release_only else {}))


@dataclass(frozen=True, slots=True)
class RouteIndex:
    """Compiled forward and reverse bindings for the selected catalog."""

    entries: tuple[Route, ...]
    products: Mapping[str, str]
    numbered: tuple[Route, ...] = ()
    digest: str = field(init=False)
    by_prefix: Mapping = field(init=False, repr=False, compare=False)
    _lookup: Mapping = field(init=False, repr=False, compare=False)
    _defaults: Mapping = field(init=False, repr=False, compare=False)
    _families: Mapping = field(init=False, repr=False, compare=False)

    def __post_init__(self):
        key = lambda route: (route.target, route.asset_id)
        entries = tuple(sorted(self.entries, key=key))
        numbered = tuple(sorted(self.numbered, key=key))
        targets, lookup, families, prefixes = {}, {}, {}, {}
        for route in entries:
            for asset in (route.asset_id, *route.aliases):
                if (route.target, asset) in lookup:
                    raise ValueError(f'Duplicate route for {route.target}, {asset}')
                lookup[route.target, asset] = route
            targets.setdefault(route.target, []).append(route)
            prefixes.setdefault(route.prefix, []).append(route)
        for route in numbered:
            targets.setdefault(route.target, []).append(route)
            families.setdefault(route.target, []).append(route)
            prefixes.setdefault(route.prefix, []).append(route)
        defaults = {target: choices[0] if len(choices) == 1 and not choices[0].digits else None
                    for target, choices in targets.items()}
        for name, value in (('entries', entries), ('numbered', numbered),
                ('products', MappingProxyType(dict(sorted(self.products.items())))),
                ('by_prefix', MappingProxyType({k: tuple(v) for k, v in prefixes.items()})),
                ('_lookup', MappingProxyType(lookup)), ('_defaults', MappingProxyType(defaults)),
                ('_families', MappingProxyType({k: tuple(v) for k, v in families.items()}))):
            object.__setattr__(self, name, value)
        payload = json.dumps(self._payload(), sort_keys=True, separators=(',', ':')).encode()
        object.__setattr__(self, 'digest', sha256(payload).hexdigest())

    def resolve(self, target: str, asset_id: str | None = None, *, purpose: str | None = None) -> Route:
        if asset_id is None:
            if target in self._defaults and self._defaults[target] is None:
                raise ValueError(f'A specific asset is required for {target}')
            route = self._defaults.get(target)
        else:
            route = self._lookup.get((target, asset_id))
            if route is None and _identity(asset_id):
                for family in self._families.get(target, ()):
                    route = family.for_asset(asset_id)
                    if route is not None:
                        break
        if route is None:
            raise ValueError(f'No registered material route for {target!r}, asset {asset_id!r}')
        return route.for_purpose(purpose)

    def _payload(self) -> dict:
        return {'schema': 1, 'layout_version': LAYOUT_VERSION, 'entries': [r.descriptor() for r in self.entries],
                'numbered': [r.descriptor() for r in self.numbered], 'products': dict(self.products)}

    def manifest(self) -> dict:
        return {**self._payload(), 'digest': self.digest}
