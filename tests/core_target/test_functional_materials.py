"""Consumer attribution and exact material access independent of executor state."""
from dataclasses import replace
from io import BytesIO
from types import SimpleNamespace

import pytest

from stratbox.actions.model.binding import LogicalOutputPolicy
from stratbox.core.materials.access import open_verified_material
from stratbox.core.materials.attribution import apply_logical_output_policy
from stratbox.core.materials.references import provider_scope
from stratbox.core.materials.selection import select_dispatch
from stratbox.core.storage.filestore.types import FileStat
from stratbox.core.storage.streams import open_provider
from stratbox.sdk import StrategyBox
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


def test_open_only_adapter_uses_binary_shim_and_preserves_implicit_scope():
    body = b"name,value\na,1\n"

    class OpenOnly:
        def __init__(self):
            self.opened = []

        def open(self, path, mode):
            stream = BytesIO(body)
            self.opened.append((path, mode, stream))
            return stream

    store = OpenOnly()
    with open_provider(store, "publication.csv") as streamed:
        assert streamed.read() == body
    with StrategyBox(providers={"filestore": store}) as box:
        for placement in ("buffered", "staged"):
            with box.invoke("command.material.read", inputs={"location": "publication.csv"},
                    parameters={"placement": placement}) as result:
                result.require()
                evidence = result.output("evidence")
                assert evidence.provider_scope == provider_scope(store, "publication.csv")
                assert evidence.material_identity == ByteIdentity.of(body)
                assert evidence.assurance == "observed_copy"
        assert [(path, mode) for path, mode, _ in store.opened] == [("publication.csv", "rb")] * 3
        assert all(stream.closed for _, _, stream in store.opened)


@pytest.mark.parametrize("metadata", [True, False])
def test_listdir_inventory_uses_only_declared_file_metadata(metadata):
    class NamesOnly:
        def listdir(self, directory):
            assert directory == "source"
            return ["b.csv", "a.csv"]

    class WithFileMetadata(NamesOnly):
        def stat(self, path):
            return FileStat(path, True, False, size=len(path), mtime=1.5)

    store = WithFileMetadata() if metadata else NamesOnly()
    with StrategyBox(providers={"filestore": store}) as box:
        with box.invoke("command.material.list", inputs={"location": "source"}) as result:
            result.require()
            rows = result.output("inventory")
            assert [row["filename"] for row in rows] == ["a.csv", "b.csv"]
            for row in rows:
                assert row["path"] == f"source/{row['filename']}"
                if metadata:
                    assert row["size"] == len(row["path"]) and row["mtime"] == 1.5
                else:
                    assert set(row) == {"path", "filename"}
        with box.invoke("command.material.list", inputs={"location": "source"},
                parameters={"max_items": 1}) as limited:
            assert limited.outcome == "failed" and "storage.inventory_limit" in limited.diagnostic_codes


def test_inspection_dispatch_checks_identity_and_returns_the_original_logical_value():
    original = Material(b"a,b\n1,2", metadata={"filename": "source.csv"})
    inspection = MaterialInspection(original.identity, "csv", "text/csv")
    selected = select_dispatch("material_format", inspection, original)
    assert selected.key == "csv" and selected.value is original
    assert selected.missing_code == "format.unsupported"
    with pytest.raises(Exception, match="format.inspection_identity_mismatch"):
        select_dispatch("material_format", inspection, Material(b"another"))
