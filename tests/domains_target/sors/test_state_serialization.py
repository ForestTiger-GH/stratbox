"""Portable continuation is data-only and preserves scientific distinctions."""
from dataclasses import fields
from pathlib import Path
from runpy import run_path
import json

import pandas as pd
import pytest

from stratbox.domains.russia.cbr.calculations.sors import stages
from stratbox.domains.russia.cbr.calculations.sors.contracts import SorsRunConfig
from stratbox.domains.russia.cbr.calculations.sors.inputs.contracts import SorsSourceBundle
from stratbox.domains.russia.cbr.calculations.sors.publication import SorsPublicationLedger, build_publication_graph
from stratbox.domains.russia.cbr.calculations.sors.strict.interval_closure import SorsIntervalClosureState
from stratbox.domains.russia.cbr.calculations.sors.serialization import SNAPSHOT_SCHEMA, encode, decode


def _state():
    fixture = Path(__file__).parents[2] / "cbr_sors_restoration/test_publication_fixed_point.py"
    graph = run_path(str(fixture))["_udmurtia_like_graph"](with_cascade=True)
    bundle = SorsSourceBundle(**{
        field.name: pd.DataFrame() for field in fields(SorsSourceBundle) if field.name.endswith("_grid")})
    inputs = stages.SorsModelInputs(bundle, SorsRunConfig("2026-07-01"), ("d", "m", "r"))
    model = stages.SorsConstraintModel(inputs, graph, build_publication_graph(graph))
    closure = SorsIntervalClosureState(graph, tolerance=1e-7)
    ledger = SorsPublicationLedger()
    ledger.seed_source_facts(closure.quantities_grid)
    return stages.SorsInferenceState(model, closure, ledger)


def test_state_snapshot_resumes_same_next_scientific_action():
    original = _state()
    original = stages.bounds_propagate({"state": original}, None, None)["state"]
    restored = decode(encode(original))
    assert restored.fingerprint == original.fingerprint
    pd.testing.assert_frame_equal(restored.quantities, original.quantities)
    pd.testing.assert_frame_equal(restored.facts, original.facts)
    left = stages.facts_inherit({"state": original}, None, None)["candidates"]
    right = stages.facts_inherit({"state": restored}, None, None)["candidates"]
    assert left.fingerprint == right.fingerprint


def test_shared_exact_identity_hashes_scientific_state_and_ignores_only_derived_cache():
    from copy import deepcopy
    from stratbox.shared.data.codecs.identity import fingerprint
    from stratbox.domains.russia.cbr.calculations.sors.strict.interval_closure import _compile_closure_topology
    state = _state()
    original = fingerprint(state)
    state._closure._topology = _compile_closure_topology(
        state._closure.quantities_grid, state._closure._relations_grid)
    assert fingerprint(state) == original
    assert fingerprint(decode(encode(state))) == original
    changed = deepcopy(state)
    changed._closure.total_bound_updates += 1
    assert fingerprint(changed) != original
    changed = deepcopy(state)
    changed._ledger.feasibility_confirmed = True
    assert fingerprint(changed) != original


def test_owned_scientific_copy_rebuilds_omitted_derived_cache_before_next_action():
    from stratbox.shared.data.codecs.isolation import isolate
    original = _state()
    copied = isolate(original)
    assert not hasattr(copied._closure, '_topology')
    expected = stages.bounds_propagate({'state': original}, None, None)['state']
    actual = stages.bounds_propagate({'state': copied}, None, None)['state']
    assert actual.fingerprint == expected.fingerprint


def test_snapshot_preserves_open_bounds_exact_scalars_and_nullable_dtypes():
    frame = pd.DataFrame({"value": pd.Series([None, 0], dtype="Float64"),
                          "bound": [float("inf"), -float("inf")],
                          "proofs": [("a", "b"), ()]})
    restored = decode(encode(frame))
    pd.testing.assert_frame_equal(restored, frame)


def test_snapshot_cannot_select_an_import_or_unknown_python_class():
    payload = {"schema": SNAPSHOT_SCHEMA, "value": {"type": "os:system", "schema": 1, "fields": {}}}
    with pytest.raises(ValueError, match="unadmitted_type"):
        decode(json.dumps(payload).encode())


def test_snapshot_limits_cover_frames_and_arrays():
    data = encode(pd.DataFrame({"x": list(range(20))}))
    with pytest.raises(ValueError, match="cell_limit"):
        decode(data, max_cells=10)
    with pytest.raises(ValueError, match="byte_limit"):
        decode(data, max_bytes=10)


def test_duplicate_json_keys_are_rejected():
    with pytest.raises(ValueError, match="duplicate_key"):
        decode(b'{"schema":"stratbox.sors.value/2","schema":"duplicate","value":{}}')


def test_snapshot_epoch_and_record_tokens_are_explicit_and_relocation_stable(monkeypatch):
    value = SorsRunConfig("2026-07-01")
    encoded = encode(value)
    tree = json.loads(encoded)
    assert tree["schema"] == SNAPSHOT_SCHEMA == "stratbox.sors.value/2"
    assert tree["value"]["type"] == SorsRunConfig.__semantic_type_id__
    assert tree["value"]["schema"] == 1
    monkeypatch.setattr(SorsRunConfig, "__module__", "relocated.scientific_owner")
    original_name = SorsRunConfig.__name__
    try:
        SorsRunConfig.__name__ = "RelocatedConfiguration"
        assert encode(value) == encoded
        assert decode(encoded) == value
    finally:
        SorsRunConfig.__name__ = original_name
    for invalid in ({"kind": "sors.value", "value": tree["value"]},
                    {**tree, "schema": "stratbox.sors.value/1"},
                    {**tree, "value": {**tree["value"], "schema": 2}}):
        with pytest.raises(ValueError, match="unsupported.*schema"):
            decode(json.dumps(invalid).encode())
    with pytest.raises(ValueError, match="unadmitted_type"):
        decode(json.dumps({**tree, "value": {**tree["value"], "type": "SorsRunConfig"}}).encode())


def test_snapshot_arrays_preserve_endianness_shape_extended_precision_and_ieee_bits():
    import numpy as np
    arrays = [np.arange(24, dtype=">i4").reshape(4, 6)[:, ::2],
              np.asarray(["1.0000000000000000001", "-0.0"], dtype=np.longdouble),
              np.asarray([0x7f800042, 0xffc00042, 0x80000000], dtype="u4").view("f4")]
    for original in arrays:
        payload = encode(original)
        restored = decode(payload)
        assert restored.dtype == original.dtype and restored.shape == original.shape
        assert restored.tobytes(order="C") == original.tobytes(order="C")
        assert encode(restored) == payload
        assert "values" not in json.loads(payload)["value"]["array"]
    altered = json.loads(encode(arrays[0]))
    altered["value"]["array"]["bytes"] = "00"
    with pytest.raises(ValueError, match="snapshot_array_invalid"):
        decode(json.dumps(altered).encode())
