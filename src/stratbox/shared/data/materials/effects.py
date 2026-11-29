"""Materials effects semantic contracts."""
from __future__ import annotations
from stratbox.shared.errors import StratboxValueError

from dataclasses import dataclass, field, fields, is_dataclass, replace
from stratbox.shared.data.codecs.immutable import immutable
from stratbox.shared.identity import ByteIdentity




@dataclass(frozen=True)
class NamedEffectIntent:
    """Durable postconditions for a provider-qualified mutable transition."""
    __semantic_type_id__ = 'data.named_effect_intent'
    operation: str
    provider_scope: str
    destination: str
    identity: ByteIdentity | None = None
    source: str | None = None
    expected_source: ByteIdentity | None = None
    expected_destination: ByteIdentity | None = None
    policy: str = "create_only"
    retained_ancestor: object = None
    source_provider_scope: str | None = None
    expected_source_revision: str | None = None
    expected_destination_revision: str | None = None
    prerequisites: tuple[object, ...] = ()

    def __post_init__(self):
        if self.operation not in {"copy", "move", "delete"} or self.policy not in {"create_only", "replace_if_matches"}:
            raise StratboxValueError("storage.invalid_named_intent")
        if not self.provider_scope or not self.destination:
            raise StratboxValueError("storage.named_intent_scope_required")
        object.__setattr__(self, "prerequisites", immutable(self.prerequisites))
        for name in ("identity", "expected_source", "expected_destination"):
            value = getattr(self, name)
            if value is not None and not isinstance(value, ByteIdentity):
                raise StratboxValueError("storage.named_intent_identity_required")
        if self.operation == "copy" and self.identity is None:
            raise StratboxValueError("storage.named_intent_identity_required")
        if self.operation in {"move", "delete"} and (not self.source or self.expected_source is None):
            raise StratboxValueError("storage.named_intent_source_required")


@dataclass(frozen=True)
class NamedMaterialReceipt:
    __semantic_type_id__ = 'data.named_material_receipt'
    destination: str
    identity: ByteIdentity | None
    provider_scope: str
    operation: str = "copy"
    status: str = "confirmed"
    guarantee: str = "verified_postcondition"
