"""Portable identities for exact managed members and model commitments."""
from collections.abc import Mapping
from dataclasses import dataclass

from stratbox.shared.data.space.layout import DATA_ROLES, relative_path
from stratbox.shared.identity import ByteIdentity


@dataclass(frozen=True, slots=True)
class MemberPin:
    __semantic_type_id__ = 'data.space_member_pin'

    space_id: str
    key: str
    position: str
    basis: str
    sha256: str
    size: int

    def __post_init__(self):
        if (self.position not in DATA_ROLES or not self.space_id or not self.basis
                or relative_path(self.key).partition('/')[0] != self.position):
            raise ValueError('Invalid data member pin.')
        ByteIdentity(self.sha256, self.size)

    @classmethod
    def from_member(cls, ref):
        return cls(ref.space_id, ref.key, ref.role, ref.basis, ref.sha256, ref.size)


def matches_snapshot(kind, intent, evidence):
    """Match the exact bound request, owning space and committed content."""
    if not isinstance(intent, Mapping) or not isinstance(evidence, Mapping):
        return False
    snapshot = evidence.get('snapshot')
    if not isinstance(snapshot, Mapping):
        return False
    from stratbox.shared.data.space.universe import UniversePin
    try:
        pin = UniversePin(*(snapshot[key] for key in ('space_id', 'snapshot_id', 'content_sha256',
                                                      'basis_sha256', 'kind', 'scope')))
    except (KeyError, TypeError, ValueError):
        return False
    expected = {'universe.integrate': 'integration', 'universe.derive': 'derivation'}
    return (pin.kind == expected.get(kind) and pin.space_id == intent.get('provider_scope')
            and intent.get('operation') == kind and evidence.get('status') == 'confirmed'
            and all(isinstance(intent.get(k), str) and intent[k] and intent[k] == evidence.get(k)
                    for k in ('provider_scope', 'request', 'operation'))
            and isinstance(snapshot.get('snapshot_id'), str)
            and 1 <= len(snapshot['snapshot_id']) <= 256
            and isinstance(snapshot.get('content_sha256'), str)
            and len(snapshot['content_sha256']) == 64
            and all(c in '0123456789abcdef' for c in snapshot['content_sha256'])
            and evidence.get('snapshot_id') == snapshot['snapshot_id']
            and evidence.get('content_sha256') == snapshot['content_sha256'])
