"""One bounded material grammar across carriers, decoding evidence and ports."""
from dataclasses import replace

import pytest

from stratbox.actions.model.contracts import SourceRequirement
from stratbox.shared.data.materials.attribution import (
    IdentifiedMaterial, SourceClaim, resolve_material_semantics,
)
from stratbox.shared.data.materials.carriers import Material, ImmutableMaterialRef, StagedMaterialRef
from stratbox.shared.data.physical import (
    WorkbookEvidence, JsonEvidence, DocumentEvidence, DocumentStructure, TableEvidenceSet,
)
from stratbox.shared.data.dbf import DbfEvidence
from stratbox.shared.data.workbook_cells import WorkbookCells
from stratbox.shared.data.source_context import SourceCoordinate, SourceUse
from stratbox.shared.identity import ByteIdentity


IDENTITY = ByteIdentity.of(b"identical original")
CLAIM = SourceClaim("publisher.series", "2026-11", "main", "identified")
USE = SourceUse(SourceCoordinate("publisher.series", issue_id="2026-11", asset_id="main",
                                material_identity=IDENTITY), "input", "domain_validated", "evidence.original")


def carriers():
    return [Material(b"identical original", source_id="publisher.series"),
            ImmutableMaterialRef("objects/original", IDENTITY, provider_scope="store",
                                 metadata={"source_id": "publisher.series"}),
            StagedMaterialRef("original", "stage-store", "session", IDENTITY, source_id="publisher.series")]


def wrappers(original):
    return [original, WorkbookEvidence(original, WorkbookCells((), IDENTITY)),
            JsonEvidence(original, {"value": 1}), TableEvidenceSet((("value", 1),), original),
            DocumentEvidence(original, DocumentStructure("txt", (), IDENTITY)),
            DbfEvidence(original, (), ())]


@pytest.mark.parametrize("carrier", carriers())
def test_ram_staging_and_retention_share_source_and_physical_contracts(carrier):
    original = IdentifiedMaterial(carrier, CLAIM, source_uses=(USE,))
    requirement = SourceRequirement(frozenset({"publisher.series"}), issue_id="2026-11",
                                    asset_id="main", material_identity=IDENTITY,
                                    input_role="input", qualifications=frozenset({"domain_validated"}))
    for value in wrappers(original):
        semantics = resolve_material_semantics(value)
        assert semantics.carrier is carrier
        assert semantics.physical_identity == IDENTITY
        assert semantics.attribution == CLAIM and semantics.source_uses == (USE,)
        assert requirement.validate(value) is value


def test_decoded_evidence_cannot_substitute_another_physical_identity():
    original = IdentifiedMaterial(carriers()[0], CLAIM)
    forged = WorkbookEvidence(original, WorkbookCells((), ByteIdentity.of(b"different")))
    with pytest.raises(ValueError, match="decoded_identity_mismatch"):
        resolve_material_semantics(forged)


def test_wrong_source_issue_and_unqualified_attribution_still_reject():
    original = IdentifiedMaterial(carriers()[0], CLAIM)
    value = WorkbookEvidence(original, WorkbookCells((), IDENTITY))
    with pytest.raises(ValueError, match="context_conflict"):
        SourceRequirement(frozenset({"another.series"})).validate(value)
    with pytest.raises(ValueError, match="issue_conflict"):
        SourceRequirement(frozenset({"publisher.series"}), issue_id="2026-10").validate(value)
    asserted = replace(original, claim=replace(CLAIM, attribution="asserted"))
    with pytest.raises(ValueError, match="identified_attribution_required"):
        SourceRequirement(frozenset({"publisher.series"})).validate(wrappers(asserted)[1])
    with pytest.raises(ValueError, match="qualified_use_required"):
        SourceRequirement(frozenset({"publisher.series"}), material_identity=IDENTITY).validate(value)


def test_independent_source_uses_share_original_without_collapsing_relations():
    second = replace(USE, coordinate=replace(USE.coordinate, source_id="another.series"))
    original = IdentifiedMaterial(replace(carriers()[0], source_uses=(USE,)), CLAIM, source_uses=(second, USE))
    semantics = resolve_material_semantics(original)
    assert set(semantics.source_uses) == {USE, second}
    with pytest.raises(ValueError, match="undeclared_use"):
        SourceRequirement(frozenset({"publisher.series"}), allow_additional_sources=False).validate(original)


def test_inner_claim_cannot_replace_conflicting_table_source_or_issue():
    original = IdentifiedMaterial(carriers()[0], CLAIM, source_uses=(USE,))
    requirement = SourceRequirement(frozenset({"publisher.series"}), issue_id="2026-11")
    wrong_source = TableEvidenceSet((), original, source_id="another.series", issue_id="2026-11")
    wrong_issue = TableEvidenceSet((), original, source_id="publisher.series", issue_id="2026-10")
    with pytest.raises(ValueError, match="source.context_conflict"):
        requirement.validate(wrong_source)
    with pytest.raises(ValueError, match="source.issue_conflict"):
        requirement.validate(wrong_issue)


def test_unknown_wrappers_are_rejected_without_getattr_or_property_execution():
    class Untrusted:
        @property
        def material(self):
            raise AssertionError("An unknown wrapper must not execute properties")
        @property
        def identity(self):
            raise AssertionError("An unknown wrapper must not execute properties")
    with pytest.raises(TypeError, match="readable_carrier_required"):
        resolve_material_semantics(Untrusted())


def test_wrapper_cycles_depth_and_conflicting_claims_are_bounded():
    original = IdentifiedMaterial(carriers()[0], CLAIM)
    object.__setattr__(original, "material", original)
    with pytest.raises(ValueError, match="wrapper_cycle"):
        resolve_material_semantics(original)
    nested = IdentifiedMaterial(IdentifiedMaterial(carriers()[0], CLAIM), CLAIM)
    with pytest.raises(ValueError, match="depth_limit"):
        resolve_material_semantics(nested, max_depth=2)
    conflicting = IdentifiedMaterial(IdentifiedMaterial(carriers()[0], CLAIM),
                                   replace(CLAIM, source_id="another.series"))
    with pytest.raises(ValueError, match="context_conflict"):
        resolve_material_semantics(conflicting)
