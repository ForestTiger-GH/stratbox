"""Materials inspection semantic contracts."""
from __future__ import annotations
from stratbox.shared.errors import StratboxValueError

from collections.abc import Mapping
from dataclasses import dataclass, field, fields, is_dataclass, replace
from stratbox.shared.data.codecs.immutable import immutable
from stratbox.shared.identity import ByteIdentity




@dataclass(frozen=True)
class MaterialInspection:
    __semantic_type_id__ = 'data.material_inspection'
    material_identity: ByteIdentity
    format: str
    media_type: str = "application/octet-stream"
    provider_scope: str | None = None
    qualifications: frozenset[str] = frozenset()
    findings: tuple[str, ...] = ()
    metadata: Mapping[str, object] = field(default_factory=dict)

    def __post_init__(self):
        if not isinstance(self.material_identity, ByteIdentity) or not self.format:
            raise StratboxValueError("inspection.identity_and_format_required")
        object.__setattr__(self, "qualifications", frozenset(self.qualifications))
        object.__setattr__(self, "findings", tuple(self.findings))
        object.__setattr__(self, "metadata", immutable(self.metadata))

    @property
    def identity(self):
        return self.material_identity
