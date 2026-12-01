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
    __semantic_schema__ = 2
    material_identity: ByteIdentity
    format: str
    media_type: str = "application/octet-stream"
    provider_scope: str | None = None
    qualifications: frozenset[str] = frozenset()
    findings: tuple[str, ...] = ()
    metadata: Mapping[str, object] = field(default_factory=dict)
    declared_format: str | None = None
    status: str = "recognized"

    def __post_init__(self):
        if not isinstance(self.material_identity, ByteIdentity) or not self.format:
            raise StratboxValueError("inspection.identity_and_format_required")
        if self.status not in {"recognized", "unknown", "mismatch", "ambiguous", "encrypted", "corrupted", "unsupported"}:
            raise StratboxValueError("inspection.status_invalid")
        if self.declared_format is not None and (not isinstance(self.declared_format, str) or not self.declared_format):
            raise StratboxValueError("inspection.declared_format_invalid")
        object.__setattr__(self, "qualifications", frozenset(self.qualifications))
        object.__setattr__(self, "findings", tuple(self.findings))
        object.__setattr__(self, "metadata", immutable(self.metadata))

    @property
    def identity(self):
        return self.material_identity
