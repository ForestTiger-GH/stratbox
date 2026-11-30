"""Consumer attribution and exact material access independent of executor state."""
from dataclasses import replace
from io import BytesIO
from types import SimpleNamespace

import pytest

from stratbox.actions.model.binding import LogicalOutputPolicy
from stratbox.core.materials.access import open_verified_material
from stratbox.core.materials.attribution import apply_logical_output_policy
from stratbox.core.materials.selection import select_dispatch
from stratbox.shared.data.materials.acquisition import RequestSpec
from stratbox.shared.data.materials.attribution import IdentifiedMaterial, SourceClaim
from stratbox.shared.data.materials.carriers import Material, StagedMaterialRef
from stratbox.shared.data.materials.inspection import MaterialInspection
from stratbox.shared.data.physical import JsonEvidence, TableEvidenceSet
from stratbox.shared.errors import StratboxValueError
from stratbox.shared.identity import ByteIdentity


def test_acquisition_reuse_keeps_independent_logical_request_metadata():
    physical = Material(b'{"value": 1}', source_id="first", metadata={"filename": "source.json"})
    request = RequestSpec("https://example.invalid/source.json", source_id="first", metadata={"issue_id": "old"})
    second = replace(request, source_id="second", metadata={"issue_id": "new"}, observation_id="consumer-2")
    policy = LogicalOutputPolicy("acquisition", "request", ("material",), "request")
    outputs = {"material": physical, "request": request}
    rebound = apply_logical_output_policy(policy, inputs={"request": second}, outputs=outputs)
    assert rebound["material"].data is physical.data
    assert rebound["material"].source_id == "second"
    assert rebound["material"].metadata == {"filename": "source.json", "issue_id": "new"}
    assert rebound["request"].observation_id == "consumer-2"
    assert physical.source_id == "first"
    assert outputs["request"] is request


@pytest.mark.parametrize("build", [lambda material: JsonEvidence(material, {"value": 1}),
                                  lambda material: TableEvidenceSet((("a", "b"),), material)])
def test_decoder_binding_including_csv_separates_source_use_without_copying_payload(build):
    material = Material(b"identical")
    first = IdentifiedMaterial(material, SourceClaim("first"))
    second = IdentifiedMaterial(material, SourceClaim("second"))
    physical = build(first)
    policy = LogicalOutputPolicy("material_binding", "material", ("physical",))
    outputs = apply_logical_output_policy(policy, inputs={"material": second}, outputs={"physical": physical})
    rebound = outputs["physical"]
    assert rebound.material is second
    assert physical.material is first
    if isinstance(physical, JsonEvidence):
        assert rebound.value is physical.value
        assert rebound.tokens is physical.tokens
    else:
        assert rebound.tables is physical.tables


def test_decoder_binding_rejects_foreign_bytes_before_logical_acceptance():
    policy = LogicalOutputPolicy("material_binding", "material", ("physical",))
    with pytest.raises(StratboxValueError, match="material.decoded_identity_mismatch"):
        apply_logical_output_policy(policy, inputs={"material": Material(b"required")},
            outputs={"physical": JsonEvidence(Material(b"foreign"), {"value": 1})})


def test_staged_reader_uses_only_material_lease_port():
    value = StagedMaterialRef("stage-1", "provider-1", "session-1", ByteIdentity.of(b"payload"))
    seen = []
    def open_staged(reference):
        seen.append(reference)
        return BytesIO(b"payload")
    context = SimpleNamespace(open_staged=open_staged)
    with open_verified_material(value, context) as stream:
        assert stream.read() == b"payload"
    assert seen == [value]


def test_inspection_dispatch_checks_identity_and_returns_the_original_logical_value():
    original = Material(b"a,b\n1,2", metadata={"filename": "source.csv"})
    inspection = MaterialInspection(original.identity, "csv", "text/csv")
    selected = select_dispatch("material_format", inspection, original)
    assert selected.key == "csv" and selected.value is original
    assert selected.missing_code == "format.unsupported"
    with pytest.raises(Exception, match="format.inspection_identity_mismatch"):
        select_dispatch("material_format", inspection, Material(b"another"))
