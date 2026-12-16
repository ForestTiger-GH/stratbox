"""Portable data-space references. Possession alone grants no read authority."""
from __future__ import annotations

from dataclasses import dataclass, field
import json
from types import MappingProxyType
from typing import Mapping

from stratbox.shared.data.space.layout import SpaceLayout, relative_path
from stratbox.shared.identity import ByteIdentity, canonical_manifest_bytes


def _freeze(value):
    if isinstance(value, dict):
        return MappingProxyType({k: _freeze(v) for k, v in value.items()})
    if isinstance(value, list):
        return tuple(_freeze(v) for v in value)
    return value


@dataclass(frozen=True, slots=True)
class FileRef:
    """One exact, confirmed member of a source revision, build or wiki edition."""

    space_id: str
    role: str
    prefix: str
    revision: str
    build: str
    member: str
    sha256: str
    size: int
    basis: str
    metadata: Mapping[str, object] = field(hash=False)
    parent_path: str | None = None

    def __post_init__(self):
        relative_path(self.key)
        relative_path(self.relative_path)
        ByteIdentity(self.sha256, self.size)
        if self.parent_path is not None:
            relative_path(self.parent_path)
        object.__setattr__(self, "metadata", _freeze(json.loads(canonical_manifest_bytes(self.metadata))))

    @property
    def key(self) -> str:
        """Immutable versioned catalog address, independent of any visible alias."""
        root = SpaceLayout.edition(self.role, self.prefix, self.revision, self.build)
        return f"{root}/{self.member}"

    @property
    def relative_path(self) -> str:
        """User-facing path. The most recent delivery owns a shared original name."""
        if self.role == "originals" and "original_names" in self.metadata:
            name = self.metadata["original_names"][self.member]
            if "/" in relative_path(name) or name.startswith("."):
                raise ValueError("An original must have a single portable filename")
            return "/".join(("originals", *self.prefix.split("/")[:4], name))
        return self.key

    def to_dict(self) -> dict:
        return {
            "space_id": self.space_id,
            "role": self.role,
            "prefix": self.prefix,
            "revision": self.revision,
            "build": self.build,
            "member": self.member,
            "relative_path": self.relative_path,
            **({"key": self.key} if self.key != self.relative_path else {}),
            "sha256": self.sha256,
            "size": self.size,
            "basis": self.basis,
            "metadata": json.loads(canonical_manifest_bytes(self.metadata)),
            "parent_path": self.parent_path,
        }
