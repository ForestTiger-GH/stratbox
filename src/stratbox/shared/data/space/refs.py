"""Portable data-space references. Possession alone grants no read authority."""
from __future__ import annotations

from dataclasses import dataclass, field
import json
import re
from types import MappingProxyType
from typing import Mapping

from stratbox.shared.data.space.layout import SpaceLayout, relative_path
from stratbox.shared.data.space.publication import projected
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
    # A per-member alias avoids repeating an entire large group's name map
    # on every reference, receipt and snapshot.
    display_name: str | None = None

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
        """User-facing path. History and references are pinned by key, independently of this path."""
        if self.display_name is not None:
            name = relative_path(self.display_name)
            parts = name.split("/")
            # A private evidence address is derived from the exact edition.
            # A caller cannot supply a path outside that edition.
            if (self.role == "wiki" and name == ".evidence/" + self.member
                    and "/" not in self.member and not self.member.startswith(".")):
                return f".stratbox/editions/{self.prefix}/{self.build}/{self.member}"
            if any(part.startswith(".") for part in parts):
                raise ValueError("A published member must be visible.")
            if self.role == "originals":
                if len(parts) != 1:
                    raise ValueError("An original must have one filename.")
                return projected(self.role, self.prefix, self.metadata, name)
            if self.role in {"readables", "technical", "records"}:
                if len(parts) > 2 or (len(parts) == 2 and not re.fullmatch(r"[0-9]{4}", parts[0])):
                    raise ValueError("A readable needs a filename and at most one year directory.")
                return projected(self.role, self.prefix, self.metadata, name)
            if self.role == "wiki":
                return "/".join(("wiki", self.prefix.rsplit("/", 1)[0], name))
            raise ValueError("Unexpected display name on this role.")
        if self.role == "originals" and "original_names" in self.metadata:
            name = self.metadata["original_names"][self.member]
            if "/" in relative_path(name) or name.startswith("."):
                raise ValueError("An original must have a single portable filename")
            return projected(self.role, self.prefix, self.metadata, name)
        if self.role == "records" and "record_names" in self.metadata:
            name = relative_path(self.metadata["record_names"][self.member])
            parts = name.split("/")
            if (len(parts) > 2 or (len(parts) == 2 and not re.fullmatch(r"[0-9]{4}", parts[0]))
                    or parts[-1].startswith(".")):
                raise ValueError("A record needs a filename and at most one year directory")
            return "/".join(("records", *self.prefix.split("/")[:4], name))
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
