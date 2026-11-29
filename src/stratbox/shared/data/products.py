"""Products semantic contracts."""
from __future__ import annotations
from stratbox.shared.errors import StratboxTypeError

from collections.abc import Mapping
from dataclasses import dataclass, field, fields, is_dataclass, replace
from stratbox.shared.data.assessment import Assessment
from stratbox.shared.data.codecs.immutable import immutable
from stratbox.shared.identity import ByteIdentity




@dataclass(frozen=True)
class View:
    __semantic_type_id__ = 'data.view'
    value: object
    settings: Mapping[str, object] = field(default_factory=dict)
    lineage: tuple[object, ...] = ()
    source_uses: tuple[object, ...] = ()
    assessment: Assessment | None = None

    def __post_init__(self):
        object.__setattr__(self, "settings", immutable(self.settings))
        assessment = self.assessment if self.assessment is not None else getattr(self.value, "assessment", None)
        if assessment is not None and not isinstance(assessment, Assessment):
            raise StratboxTypeError("view.assessment_required")
        object.__setattr__(self, "assessment", assessment)


@dataclass(frozen=True)
class EncodedProduct:
    __semantic_type_id__ = 'data.encoded_product'
    data: bytes
    media_type: str
    lineage: tuple[object, ...] = ()
    descriptor: Mapping[str, object] = field(default_factory=dict)
    source_uses: tuple[object, ...] = ()
    assessment: Assessment | None = None

    def __post_init__(self):
        object.__setattr__(self, "descriptor", immutable(self.descriptor))
        if self.assessment is not None and not isinstance(self.assessment, Assessment):
            raise StratboxTypeError("product.assessment_required")

    @property
    def identity(self):
        return ByteIdentity.of(self.data)
