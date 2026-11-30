"""Bounded source-evidence views of committed graph-container members.

These views carry the parent accepted-use owner, never a new output authority.
Only graph containers are walked; scientific payloads remain opaque leaves.
"""
from collections.abc import Mapping
from types import MappingProxyType

from stratbox.core.execution.values.owned import input_values
from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.errors import StratboxValueError


MAX_COMPONENT_NODES = 10000
MAX_COMPONENT_LINKS = 100000


def _evidence(value):
    """Read declared evidence and finite material wrappers without hashing bytes."""
    from stratbox.shared.data.materials.attribution import IdentifiedMaterial
    from stratbox.shared.data.materials.acquisition import RetainedRepresentation
    from stratbox.shared.data.physical import (
        WorkbookEvidence, JsonEvidence, DocumentEvidence, TableEvidenceSet, ConvertedMaterial,
    )
    from stratbox.shared.data.dbf import DbfEvidence
    wrappers = (IdentifiedMaterial, WorkbookEvidence, JsonEvidence,
                DocumentEvidence, TableEvidenceSet, ConvertedMaterial, DbfEvidence)
    uses, seen = [], set()
    for _ in range(32):
        if id(value) in seen:
            raise StratboxValueError('value.source_metadata_limit')
        seen.add(id(value))
        uses.extend(getattr(value, 'source_uses', ()))
        if isinstance(value, wrappers):
            value = value.material
        elif isinstance(value, RetainedRepresentation):
            value = value.reference
        else:
            return tuple(dict.fromkeys(uses))
    raise StratboxValueError('value.source_metadata_limit')


def component_view(record, identity):
    component = record.get('components', {}).get(identity)
    return MappingProxyType({**record, **component}) if component is not None else None


class EvidenceScope:
    """Effective evidence compiled once for one immutable input snapshot.

    A complete input includes its members' restrictions. Exact member selection
    retains that member's narrower witnesses, without importing its siblings.
    Cached selections are bounded by identities already present in the inputs.
    """

    def __init__(self, records):
        expanded = {}
        for record in records:
            expanded[(record['id'], record.get('component_identity'))] = record
            if record.get('component_identity') is None:
                for identity in record.get('components', ()):
                    expanded[(record['id'], identity)] = component_view(record, identity)
        self.records = tuple(expanded.values())
        sources, certificates, bindings = {}, {}, {}
        for record in self.records:
            identity = record.get('component_identity', record['value_identity'])
            bindings.setdefault(identity, []).append(record)
            trusted = frozenset(record['trusted_source_use_ids'])
            for use, key in zip(record['source_uses'], record['source_use_ids']):
                previous = sources.get(key)
                sources[key] = (use, key in trusted and (previous is None or previous[1]))
            trusted = frozenset(record.get('trusted_validation_certificates', ()))
            for key in record.get('certificate_ids', ()):
                certificates[key] = certificates.get(key, True) and key in trusted
        self.sources, self.certificates = MappingProxyType(sources), MappingProxyType(certificates)
        self._bindings = {key: tuple(records) for key, records in bindings.items()}
        self._selected = {}

    def select(self, identity):
        records = self._bindings.get(identity)
        if records is None:
            return None
        if len(records) == len(self.records) and all(left is right for left, right in zip(records, self.records)):
            return self
        if identity not in self._selected:
            self._selected[identity] = EvidenceScope(records)
        return self._selected[identity]


def describe_components(values, value, record, scope):
    """Describe exact leaves using only their existing sealed identities."""
    if (not isinstance(value, (Mapping, tuple, list))
            or not (record['source_uses'] or record['certificate_ids']
                    or record['trusted_validation_certificates'] or record['certificate_dependencies']
                    or scope.certificates)):
        return MappingProxyType({})
    known_uses = {use: identity for identity, (use, _) in scope.sources.items()}
    known_uses.update(zip(record['source_uses'], record['source_use_ids']))
    components = {}
    for item in input_values((value,), max_nodes=MAX_COMPONENT_NODES):
        if isinstance(item, (Mapping, tuple, list)):
            continue
        identity = values.identity(item)
        if identity is None or identity in components:
            continue
        uses = _evidence(item)
        if len(uses) > 10000:
            raise StratboxValueError('value.source_metadata_limit')
        use_ids = tuple(known_uses[use] if use in known_uses else fingerprint(use) for use in uses)
        selected = scope.select(identity)
        witness = selected if selected is not None else scope
        # Exact child identity can reuse its existing certificate metadata.
        # A containing output neither mints child certificates nor scans their
        # potentially large scientific row bindings to create new identities.
        # Unknown derived identities preserve relevant denials but acquire no
        # new certificate authority through their containing output.
        certificate_ids = tuple(witness.certificates) if selected is not None else tuple(
            key for key, qualified in witness.certificates.items() if not qualified)
        trusted_uses = tuple(key for key in use_ids if witness.sources.get(key, (None, False))[1])
        trusted_certificates = tuple(key for key in certificate_ids if witness.certificates[key])
        trusted_ids = frozenset(trusted_uses)
        components[identity] = MappingProxyType({
            'component_identity': identity, 'authority': 'none',
            'source_uses': uses, 'source_use_ids': use_ids,
            'trusted_source_uses': tuple(use for use, identity in zip(uses, use_ids) if identity in trusted_ids),
            'trusted_source_use_ids': trusted_uses,
            'certificate_ids': certificate_ids, 'validation_certificates': (),
            'trusted_validation_certificates': trusted_certificates,
        })
    return MappingProxyType(components)
