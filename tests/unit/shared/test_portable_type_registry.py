"""Portable epochs, explicit type admission and exact scientific identity."""
from dataclasses import dataclass, field, replace
from datetime import datetime, time
from decimal import Decimal
from hashlib import sha256
import json
import struct
from zoneinfo import ZoneInfo

import pytest

from stratbox.shared.data.codecs.canonical import canonical_tree
from stratbox.shared.data.codecs.identity import exact_fingerprint
from stratbox.shared.data.codecs.immutable import immutable
from stratbox.shared.data.codecs.portable import restore_tree, validate_portable_tree
from stratbox.shared.data.codecs.registry import TypeCodec, TypeRegistry, standard_type_registry
from stratbox.shared.data.codecs.schema import CodecError, VALUE_SCHEMA, IDENTITY_ALGORITHM
from stratbox.shared.data.materials.carriers import Material, StagedMaterialRef
from stratbox.shared.data.datasets.models import SourceDataset
from stratbox.shared.evidence import SourcePayload
from stratbox.shared.identity import ByteIdentity


def encoded_digest(value):
    return sha256(json.dumps(canonical_tree(value), ensure_ascii=False,
                             sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def test_registry_is_explicit_immutable_and_has_no_python_discriminators():
    registry = standard_type_registry()
    assert registry is standard_type_registry()
    assert all(":" not in name and "stratbox" not in name for name in registry.by_id)
    assert len(registry.by_class) == len(registry.by_id)
    assert registry.by_id["data.material"].cls is Material
    assert "data.staged_material_ref" not in registry.by_id
    with pytest.raises(TypeError):
        registry.by_id["other"] = registry.by_id["data.material"]


def test_explicit_value_and_type_epochs_reject_foreign_data():
    tree = canonical_tree(Material(b"original"))
    assert tree["schema"] == VALUE_SCHEMA == "stratbox.value/2"
    assert IDENTITY_ALGORITHM == "stratbox.value.sha256/2"
    assert tree["value"]["type"] == "data.material"
    assert tree["value"]["schema"] == 1
    for invalid in (tree["value"], {**tree, "schema": "stratbox.value/1"},
                    {**tree, "value": {**tree["value"], "schema": 2}},
                    {**tree, "value": {**tree["value"], "type": "unknown.scientific_value"}},
                    {"schema": VALUE_SCHEMA, "value": {"unknown_scalar": "value"}}):
        for method in (validate_portable_tree, restore_tree):
            with pytest.raises(CodecError):
                method(invalid)


def test_trusted_extension_retains_identity_when_its_python_module_moves(monkeypatch):
    @dataclass(frozen=True)
    class ScientificValue:
        __semantic_type_id__ = "fixture.scientific_value"
        amount: Decimal
    value = ScientificValue(Decimal("1.2300"))
    registry = standard_type_registry().with_types({"fixture.scientific_value": ScientificValue})
    before = canonical_tree(value), exact_fingerprint(value)
    with pytest.raises(CodecError, match="type_not_admitted"):
        restore_tree(before[0])
    monkeypatch.setattr(ScientificValue, "__module__", "moved.scientific_owner")
    assert (canonical_tree(value), exact_fingerprint(value)) == before
    assert restore_tree(before[0], admitted_types=registry) == value
    assert before[1] == encoded_digest(value)


def test_registry_rejects_collisions_mutable_classes_and_session_carriers():
    @dataclass(frozen=True)
    class Conflict:
        __semantic_type_id__ = "data.material"
        amount: int
    @dataclass
    class Mutable:
        __semantic_type_id__ = "fixture.mutable"
        amount: int
    with pytest.raises(CodecError, match="conflicting_type"):
        standard_type_registry().with_types({"data.material": Conflict})
    with pytest.raises(CodecError, match="mutable_type"):
        TypeCodec("fixture.mutable", Mutable)
    with pytest.raises(CodecError, match="session_local"):
        TypeCodec("data.staged_material_ref", StagedMaterialRef)
    staged = StagedMaterialRef("stage", "scope", "session", ByteIdentity.of(b"bytes"))
    for method in (restore_tree, validate_portable_tree):
        with pytest.raises(CodecError, match="session_local"):
            method(canonical_tree({"nested": (staged,)}))


def test_derived_physical_identity_is_recomputed_and_forgery_rejected():
    payload = SourcePayload(b"exact", "text/plain", "source")
    tree = canonical_tree(payload)
    assert restore_tree(tree) == payload
    tree["value"]["fields"]["identity"] = canonical_tree(ByteIdentity.of(b"forged"))["value"]
    with pytest.raises(CodecError, match="derived_field_mismatch"):
        restore_tree(tree)


def test_exact_streaming_and_canonical_trees_keep_float_bits_and_scientific_types():
    import numpy as np
    import pandas as pd
    nan = struct.unpack(">d", bytes.fromhex("7ff8000000000042"))[0]
    frame = pd.DataFrame({"count": pd.array([1, None], dtype="Int64"),
                          "raw": pd.Series([None, nan], dtype=object)})
    frame.index = pd.MultiIndex.from_tuples([("A", 1), ("B", 2)], names=["region", "rank"])
    samples = [None, True, 17, -0.0, nan, Decimal("1.000"), b"x"*70_000,
               datetime(2026, 10, 25, 3, 30, tzinfo=ZoneInfo("Europe/Helsinki"), fold=1),
               time(3, 30, tzinfo=ZoneInfo("Europe/Helsinki"), fold=1),
               np.arange(24, dtype=">i4").reshape(4, 6)[:, ::2], np.float64(-0.0),
               np.int16(-27), frame,
               SourceDataset("series", ({"value": Decimal("17.250")},))]
    for value in samples:
        assert exact_fingerprint(value) == encoded_digest(value)
        restored = restore_tree(validate_portable_tree(json.loads(json.dumps(canonical_tree(value)))))
        assert exact_fingerprint(restored) == exact_fingerprint(value)
    assert exact_fingerprint(np.int16(1)) != exact_fingerprint(np.int64(1))
    assert exact_fingerprint(np.float64(1.0)) != exact_fingerprint(1.0)


def test_identity_and_portable_traversal_stop_cycles_and_excessive_depth():
    cyclic = []; cyclic.append(cyclic)
    for encoder in (canonical_tree, exact_fingerprint, immutable):
        with pytest.raises(ValueError, match="cyclic"):
            encoder(cyclic)
        with pytest.raises(ValueError, match="limit"):
            encoder((((1,),),), max_depth=2)
    tree = canonical_tree((((1,),),))
    for decoder in (restore_tree, validate_portable_tree):
        with pytest.raises(CodecError, match="limit"):
            decoder(tree, max_depth=2)


def test_frame_object_cells_preserve_numpy_scalar_types_bytes_and_decimal_infinity():
    import numpy as np
    import pandas as pd
    values = [np.int16(1), np.int64(1), np.float32(-0.0),
              np.longdouble("1.0000000000000000001"), np.complex128(complex(1, -0.0)),
              np.datetime64("2026-11-29", "D"), np.timedelta64(17, "h"),
              Decimal("Infinity"), Decimal("-Infinity"), Decimal("1.2300")]
    frame = pd.DataFrame({"value": pd.Series(values, dtype=object)})
    restored = restore_tree(json.loads(json.dumps(canonical_tree(frame))))
    for original, actual in zip(values, restored["value"]):
        assert type(actual) is type(original)
        if isinstance(original, np.generic):
            assert actual.dtype == original.dtype
            assert actual.tobytes() == original.tobytes()
        else:
            assert actual.as_tuple() == original.as_tuple()
    assert exact_fingerprint(restored) == exact_fingerprint(frame) == encoded_digest(frame)
    narrow = pd.DataFrame({"value": pd.Series([np.int16(1)], dtype=object)})
    wide = pd.DataFrame({"value": pd.Series([np.int64(1)], dtype=object)})
    assert exact_fingerprint(narrow) != exact_fingerprint(wide)


def test_float32_frame_preserves_signaling_nan_bits_without_scalar_widening():
    import numpy as np
    import pandas as pd
    values = np.asarray([0x7f800042, 0xffc00042, 0x80000000], dtype="u4").view("f4")
    frame = pd.DataFrame({"value": values})
    frame.index = pd.Index(values, dtype="float32", name="exact_index")
    frame.columns = pd.Index(values[:1], dtype="float32", name="exact_columns")
    restored = restore_tree(json.loads(json.dumps(canonical_tree(frame))))
    assert restored.iloc[:, 0].dtype == frame.iloc[:, 0].dtype
    assert restored.iloc[:, 0].to_numpy().tobytes() == values.tobytes()
    for original_axis, actual_axis in ((frame.index, restored.index), (frame.columns, restored.columns)):
        assert actual_axis.dtype == original_axis.dtype
        assert actual_axis.to_numpy().tobytes() == original_axis.to_numpy().tobytes()
    assert exact_fingerprint(restored) == exact_fingerprint(frame) == encoded_digest(frame)


def test_diagnostics_are_portable_occurrences_with_their_original_identity():
    from stratbox.shared.errors.occurrence import Diagnostic, DiagnosticLocation, SafeCauseSnapshot
    value = Diagnostic("internal.error", DiagnosticLocation(action_id="command.value.encode"),
                       safe_cause=SafeCauseSnapshot("ValueError"), cause_refs=("earlier",))
    restored = restore_tree(validate_portable_tree(json.loads(json.dumps(canonical_tree(value)))))
    assert restored == value
    assert restored.diagnostic_id == value.diagnostic_id
    assert exact_fingerprint(value) == encoded_digest(value)


def test_packaged_binary_scientific_resources_contribute_to_build_identity(tmp_path, monkeypatch):
    from stratbox.shared import build
    package = tmp_path / "package"
    assets = package / "reference" / "_resources"
    assets.mkdir(parents=True)
    (package / "__init__.py").write_text("value = 1\n")
    binary = assets / "scientific.xlsx"
    binary.write_bytes(b"first exact workbook")
    monkeypatch.setattr(build.resources, "files", lambda _: package)
    before = build.implementation_identity()
    binary.write_bytes(b"another exact workbook")
    assert build.implementation_identity() != before


def test_registry_and_plain_temporal_replay_do_not_import_optional_backends():
    import os
    from pathlib import Path
    import subprocess
    import sys
    code = '''
import sys
from datetime import datetime
from stratbox.shared.data.codecs.canonical import canonical_tree
from stratbox.shared.data.codecs.portable import restore_tree
from stratbox.shared.data.codecs.registry import standard_type_registry
standard_type_registry()
assert restore_tree(canonical_tree(datetime(2026, 11, 29))) == datetime(2026, 11, 29)
assert not set(("numpy", "pandas", "openpyxl", "highspy")) & sys.modules.keys()
'''
    env = dict(os.environ, PYTHONPATH=str(Path(__file__).resolve().parents[3] / "src"))
    result = subprocess.run([sys.executable, "-c", code], env=env, capture_output=True, text=True)
    assert result.returncode == 0, result.stderr
