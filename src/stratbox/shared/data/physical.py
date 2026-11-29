"""Physical semantic contracts."""
from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, field, fields, is_dataclass, replace
from stratbox.shared.data.assessment import Assessment
from stratbox.shared.data.codecs.immutable import immutable
from stratbox.shared.data.materials.carriers import Material
from stratbox.shared.identity import ByteIdentity




@dataclass(frozen=True)
class WorkbookEvidence:
    __semantic_type_id__ = 'data.workbook_evidence'
    material: Material
    workbook: object
    assessment: Assessment = Assessment()


@dataclass(frozen=True)
class JsonEvidence:
    __semantic_type_id__ = 'data.json_evidence'
    material: Material
    value: object
    assessment: Assessment = Assessment()
    tokens: Mapping[tuple[object, ...], str] = field(default_factory=dict)

    def __post_init__(self):
        object.__setattr__(self, "value", immutable(self.value))
        object.__setattr__(self, "tokens", immutable(self.tokens))


@dataclass(frozen=True)
class DocumentEvidence:
    __semantic_type_id__ = 'data.document_evidence'
    material: Material
    document: object
    assessment: Assessment = Assessment()


@dataclass(frozen=True)
class TableEvidenceSet:
    __semantic_type_id__ = 'data.table_evidence_set'
    tables: tuple[object, ...]
    material: Material | None = None
    source_id: str | None = None
    issue_id: str = ""
    assessment: Assessment = Assessment()
    metadata: Mapping[str, object] = field(default_factory=dict)

    def __post_init__(self):
        object.__setattr__(self, "metadata", immutable(self.metadata))


@dataclass(frozen=True)
class DocumentBlock:
    __semantic_type_id__ = 'data.document_block'
    ordinal: int
    kind: str
    text: str = ""
    page: int | None = None
    rows: tuple[tuple[str, ...], ...] = ()
    locator: str = ""


@dataclass(frozen=True)
class DocumentStructure:
    __semantic_type_id__ = 'data.document_structure'
    format: str
    blocks: tuple[DocumentBlock, ...]
    source_identity: ByteIdentity
    assessment: Assessment = Assessment()


@dataclass(frozen=True)
class ConvertedMaterial:
    __semantic_type_id__ = 'data.converted_material'
    material: Material
    original_identity: ByteIdentity
    provider_id: str
    assessment: Assessment = Assessment()
