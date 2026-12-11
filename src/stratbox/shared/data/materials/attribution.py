"""Materials attribution semantic contracts."""
from __future__ import annotations

from dataclasses import dataclass, field, fields, is_dataclass, replace
from stratbox.shared.data.assessment import Assessment
from stratbox.shared.errors.exceptions import StratboxTypeError, StratboxValueError
from stratbox.shared.data.codecs.immutable import immutable




@dataclass(frozen=True)
class SourceClaim:
    __semantic_type_id__ = 'data.source_claim'
    source_id: str
    issue_id: str = ""
    asset_id: str = "main"
    attribution: str = "asserted"


@dataclass(frozen=True)
class IdentifiedMaterial:
    __semantic_type_id__ = 'data.identified_material'
    material: object
    claim: SourceClaim
    assessment: Assessment = Assessment()
    source_uses: tuple[object, ...] = ()

    def __post_init__(self):
        object.__setattr__(self, "source_uses", tuple(self.source_uses))
        metadata = getattr(self.material, "metadata", {})
        for name, expected in (("issue_id",self.claim.issue_id),("asset_id",self.claim.asset_id)):
            if expected and metadata.get(name) not in {None,"",expected}:
                raise StratboxValueError("source.context_conflict")

    @property
    def source_id(self):
        return self.claim.source_id

    @property
    def identity(self):
        return resolve_material_semantics(self).physical_identity

    @property
    def metadata(self):
        return resolve_material_semantics(self).metadata

    @property
    def media_type(self):
        return resolve_material_semantics(self).carrier.media_type

    @property
    def charset(self):
        return resolve_material_semantics(self).carrier.charset

    @property
    def lineage(self):
        return resolve_material_semantics(self).carrier.lineage


@dataclass(frozen=True, slots=True)
class MaterialSemantics:
    """A borrowed semantic view; resolving it proves no provider availability."""
    __semantic_type_id__ = "data.material_semantics"
    __portable__ = False
    carrier: object
    physical_identity: object
    attribution: SourceClaim | None
    source_uses: tuple[object, ...]
    acquisition_evidence: tuple[object, ...]
    parent_links: tuple[object, ...] = ()
    retention_reference: object | None = None
    access_realm: str = "memory"
    representation_scope: tuple[str, ...] = ()

    @property
    def source_id(self):
        return self.attribution.source_id if self.attribution is not None else self.carrier.source_id

    @property
    def metadata(self):
        result = dict(self.carrier.metadata)
        if self.attribution is not None:
            if self.attribution.issue_id:
                result["issue_id"] = self.attribution.issue_id
            result["asset_id"] = self.attribution.asset_id
        return immutable(result)


def resolve_material_semantics(value, *, max_depth=32, max_links=10000, required=True):
    """Resolve one typed material chain without I/O or arbitrary object traversal.

    Decoding evidence is checked against exact carrier identity. Retained and
    staged descriptors remain references: their bytes, session ownership and
    confirmed retention are verified by the physical reader at access time.
    Optional resolution returns None only for an unwrapped nonmaterial value.
    """
    from stratbox.shared.identity import ByteIdentity
    from stratbox.shared.data.source_context import SourceUse
    from stratbox.shared.data.physical import (
        WorkbookEvidence, JsonEvidence, DocumentEvidence, TableEvidenceSet,
        DocumentStructure, ConvertedMaterial,
    )
    from stratbox.shared.data.dbf import DbfEvidence, DBFHeaderEvidence
    from stratbox.shared.data.workbook_cells import SelectedWorkbookCells, WorkbookCells
    from stratbox.shared.data.products import EncodedProduct
    from stratbox.shared.evidence import AcquisitionReceipt
    from stratbox.shared.data.materials.carriers import Material, ImmutableMaterialRef, StagedMaterialRef
    from stratbox.shared.data.materials.acquisition import RetainedRepresentation, FetchEvidence, ReadEvidence
    if type(max_depth) is not int or not 1 <= max_depth <= 128:
        raise StratboxValueError("material.wrapper_limit_invalid")
    if type(max_links) is not int or not 1 <= max_links <= 100000:
        raise StratboxValueError("material.wrapper_limit_invalid")
    seen, claims, uses, acquisition, expected, parents = set(), [], [], [], [], []
    current = value
    for depth in range(max_depth + 1):
        if depth == max_depth:
            raise StratboxValueError("material.wrapper_depth_limit")
        if len(uses) + len(acquisition) + len(parents) > max_links:
            raise StratboxValueError("material.wrapper_links_limit")
        marker = id(current)
        if marker in seen:
            raise StratboxValueError("material.wrapper_cycle")
        seen.add(marker)
        if type(current) is bytes:
            current = Material(current)
        if isinstance(current, IdentifiedMaterial):
            if not isinstance(current.claim, SourceClaim):
                raise StratboxTypeError("source.claim_required")
            claims.append(current.claim)
            uses.extend(current.source_uses)
            current = current.material
            continue
        if isinstance(current, ConvertedMaterial):
            if not isinstance(current.original_identity, ByteIdentity):
                raise StratboxTypeError("material.byte_identity_required")
            parents.append(("conversion", current.original_identity, current.provider_id))
            current = current.material
            continue
        if isinstance(current, RetainedRepresentation):
            if current.evidence is not None:
                acquisition.append(current.evidence)
            current = current.reference
            continue
        if isinstance(current, (WorkbookEvidence, JsonEvidence, DocumentEvidence, TableEvidenceSet, DbfEvidence)):
            if depth == 0 and not required and isinstance(current, TableEvidenceSet) and current.material is None:
                return None
            if isinstance(current, WorkbookEvidence) and isinstance(current.workbook, (WorkbookCells, SelectedWorkbookCells)):
                expected.append(current.workbook.identity)
            if isinstance(current, DocumentEvidence) and isinstance(current.document, DocumentStructure):
                expected.append(current.document.source_identity)
            if isinstance(current, DbfEvidence) and isinstance(current.header, DBFHeaderEvidence):
                expected.append(current.header.source_identity)
            current = current.material
            continue
        if isinstance(current, EncodedProduct):
            current = Material(current.data, current.media_type, metadata=current.descriptor,
                               lineage=current.lineage, source_uses=current.source_uses)
        if not isinstance(current, (Material, ImmutableMaterialRef, StagedMaterialRef)):
            if depth == 0 and not required:
                return None
            raise StratboxTypeError("material.readable_carrier_required")
        identity = current.identity
        if not isinstance(identity, ByteIdentity):
            raise StratboxTypeError("material.byte_identity_required")
        if any(candidate != identity for candidate in expected):
            raise StratboxValueError("material.decoded_identity_mismatch")
        if len(set(claims)) > 1:
            raise StratboxValueError("source.context_conflict")
        claim = claims[0] if claims else None
        if claim is not None:
            for name, candidate in (("issue_id", claim.issue_id), ("asset_id", claim.asset_id)):
                actual = current.metadata.get(name)
                if candidate and actual not in (None, "", candidate):
                    raise StratboxValueError("source.context_conflict")
        uses.extend(current.source_uses)
        if len(uses) + len(current.lineage) + len(acquisition) + len(parents) > max_links:
            raise StratboxValueError("material.wrapper_links_limit")
        parents.extend(item for item in current.lineage
            if not isinstance(item, (FetchEvidence, ReadEvidence, AcquisitionReceipt)))
        if any(not isinstance(use, SourceUse) for use in uses):
            raise StratboxTypeError("source.typed_uses_required")
        for evidence in current.lineage:
            if isinstance(evidence, (FetchEvidence, ReadEvidence, AcquisitionReceipt)):
                acquisition.append(evidence)
        # Preserve independent logical uses; equality only removes duplicate
        # references to the same qualified relation introduced by wrappers.
        unique_uses = tuple(dict.fromkeys(uses))
        unique_evidence = []
        for evidence in acquisition:
            if not isinstance(evidence, (FetchEvidence, ReadEvidence, AcquisitionReceipt)):
                raise StratboxTypeError("material.acquisition_evidence_required")
            if evidence not in unique_evidence:
                unique_evidence.append(evidence)
        realm = ("session:" + current.session_id if isinstance(current, StagedMaterialRef)
            else "provider:" + str(current.provider_scope) if isinstance(current, ImmutableMaterialRef) else "memory")
        representation = tuple(str(current.metadata[key]) for key in ("issue_id", "asset_id", "member")
            if current.metadata.get(key) is not None)
        return MaterialSemantics(current, identity, claim, unique_uses, tuple(unique_evidence),
            tuple(parents), current if isinstance(current, ImmutableMaterialRef) else None, realm, representation)
    raise StratboxValueError("material.wrapper_depth_limit")
