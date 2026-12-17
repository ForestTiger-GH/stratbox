"""Materials carriers semantic contracts."""
from __future__ import annotations
from stratbox.shared.errors import StratboxTypeError, StratboxValueError

from collections.abc import Mapping
from dataclasses import dataclass, field, fields, is_dataclass, replace
from stratbox.shared.data.assessment import Assessment
from stratbox.shared.data.codecs.immutable import immutable
from stratbox.shared.identity import ByteIdentity




@dataclass(frozen=True)
class Material:
    __semantic_type_id__ = 'data.material'
    data: bytes
    media_type: str = "application/octet-stream"
    source_id: str | None = None
    charset: str | None = None
    metadata: Mapping[str, object] = field(default_factory=dict)
    lineage: tuple[object, ...] = ()
    source_uses: tuple[object, ...] = ()

    def __post_init__(self):
        if not isinstance(self.data, bytes):
            raise StratboxTypeError("material.bytes_required")
        object.__setattr__(self, "metadata", immutable(self.metadata))
        object.__setattr__(self, "lineage", immutable(self.lineage))
        object.__setattr__(self, "source_uses", immutable(self.source_uses))

    @property
    def identity(self):
        return ByteIdentity.of(self.data)


@dataclass(frozen=True)
class ImmutableMaterialRef:
    __semantic_type_id__ = 'data.immutable_material_ref'
    location: str
    identity: ByteIdentity
    provider_id: str = "filestore"
    lineage: tuple[object, ...] = ()
    guarantee: str = "immutable_content"
    accepted_value_id: str | None = None
    effect_id: str | None = None
    provider_scope: str | None = None
    source_uses: tuple[object, ...] = ()
    metadata: Mapping[str, object] = field(default_factory=dict)
    assessment: Assessment | None = None

    def __post_init__(self):
        object.__setattr__(self, "metadata", immutable(self.metadata))
        object.__setattr__(self, "lineage", immutable(self.lineage))
        object.__setattr__(self, "source_uses", immutable(self.source_uses))
        if self.assessment is not None and not isinstance(self.assessment, Assessment):
            raise StratboxTypeError("material.assessment_required")

    @property
    def source_id(self):
        return self.metadata.get("source_id")

    @property
    def media_type(self):
        return self.metadata.get("media_type", "application/octet-stream")

    @property
    def charset(self):
        return self.metadata.get("charset")


@dataclass(frozen=True)
class StagedMaterialRef:
    """An immutable complete object borrowed from a session-owned result."""
    __semantic_type_id__ = 'data.staged_material_ref'
    __portable__ = False
    stage_id: str
    provider_scope: str
    session_id: str
    identity: ByteIdentity
    media_type: str = "application/octet-stream"
    source_id: str | None = None
    charset: str | None = None
    metadata: Mapping[str, object] = field(default_factory=dict)
    lineage: tuple[object, ...] = ()
    source_uses: tuple[object, ...] = ()

    def __post_init__(self):
        if not all(isinstance(x, str) and x for x in (self.stage_id, self.provider_scope, self.session_id)):
            raise StratboxValueError("stage.identity_required")
        if not isinstance(self.identity, ByteIdentity):
            raise StratboxTypeError("stage.byte_identity_required")
        object.__setattr__(self, "metadata", immutable(self.metadata))
        object.__setattr__(self, "lineage", immutable(self.lineage))
        object.__setattr__(self, "source_uses", immutable(self.source_uses))


def staged_references(value, *, _owned=None):
    """Visit bounded graph containers without traversing scientific buffers."""
    seen, found = set(), {}
    def remember(item):
        key = (item.session_id, item.stage_id)
        previous = found.get(key)
        if previous is not None and previous != item:
            raise StratboxValueError("stage.conflicting_descriptor")
        found[key] = item

    def visit(item):
        if _owned is None and (item is None or type(item) in (str, int, bool, bytes, float)):
            return
        if id(item) in seen:
            return
        seen.add(id(item))
        cached = _owned(item) if _owned is not None else None
        if cached is not None:
            for reference in cached:
                remember(reference)
        elif isinstance(item, StagedMaterialRef):
            remember(item)
        elif isinstance(item, Mapping):
            for part in item.values():
                visit(part)
        elif isinstance(item, (tuple, list, set, frozenset)):
            for part in item:
                visit(part)
        elif is_dataclass(item) and not isinstance(item, type):
            for descriptor in fields(item):
                visit(getattr(item, descriptor.name))
    visit(value)
    return tuple(found.values())
