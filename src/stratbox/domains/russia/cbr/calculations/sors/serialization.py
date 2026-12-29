"""Bounded data-only snapshots of SORS values and resumable numerical states.

The type vocabulary is local and explicit. Encoded data never selects an import
or creates a solver session. The current Stratbox build owns this contract.
"""
from __future__ import annotations
from stratbox.shared.errors import StratboxTypeError, StratboxValueError

from collections.abc import Mapping
from dataclasses import fields, is_dataclass
import json
from types import MappingProxyType

import numpy as np
import pandas as pd

from stratbox.shared.data.codecs.frames import _atom, _unatom, _axis_value, _axis_from, _dtype_value, _dtype_from, _frame_rows
from stratbox.shared.data.codecs.schema import CodecError, semantic_type_id, semantic_schema
from stratbox.shared.identity import ByteIdentity
from stratbox.shared.evidence import UsedInputReceipt
from stratbox.shared.data.coverage import SnapshotCoverage, CoverageDimension
from stratbox.shared.data.source_context import SourceCoordinate, SourceUse, ValueContext
from stratbox.shared.data.assessment import Assessment
from stratbox.shared.data.datasets.models import DerivedDataset, SourceDataset, IntegratedDataset
from stratbox.shared.data.products import EncodedProduct, View

from stratbox.domains.russia.cbr.products.corporate_lending.sors.contracts import SorsWorkbookRequest, SorsPivotRequest
from stratbox.domains.russia.cbr.products.corporate_lending.sors.results import SorsViewPack, SorsPivotResult
from stratbox.domains.russia.cbr.calculations.sors.identity import SorsContentEvidence
from stratbox.domains.russia.cbr.calculations.sors.crosswalk.problem import CrosswalkCompilation
from stratbox.domains.russia.cbr.calculations.sors.crosswalk.analysis import _ScenarioExecution
from stratbox.domains.russia.cbr.calculations.sors.crosswalk.stages import (CrosswalkModel, CrosswalkState, CrosswalkCandidates,
                               CrosswalkProblem, CrosswalkFeasibility, CrosswalkOptimization)
from stratbox.domains.russia.cbr.calculations.sors.contracts import (SorsRunConfig, SorsCrosswalkConfig, SorsDeterministicConfig,
                        SorsOptimizationConfig, SorsSelectionPolicy, SorsTargetScope)
from stratbox.domains.russia.cbr.calculations.sors.inputs.contracts import SorsSourceBundle
from stratbox.domains.russia.cbr.calculations.sors.results import SorsRestorationResult, SorsCrosswalkResult, SorsRunSummary
from stratbox.domains.russia.cbr.calculations.sors.strict.quantities import SorsQuantityGraph
from stratbox.domains.russia.cbr.calculations.sors.strict.compiler import StrictCompilation
from stratbox.domains.russia.cbr.calculations.sors.strict.solver import StrictFeasibilityExecution
from stratbox.domains.russia.cbr.calculations.sors.strict.interval_closure import SorsIntervalClosureState
from stratbox.domains.russia.cbr.calculations.sors.publication.partitions import SorsPublicationGraph
from stratbox.domains.russia.cbr.calculations.sors.publication.ledger import SorsPublicationLedger
from stratbox.domains.russia.cbr.calculations.sors.linear.contracts import CsrMatrixData, SorsLinearProblem, LinearTarget
from stratbox.domains.russia.cbr.calculations.sors.linear.highs import SolveResult
from stratbox.domains.russia.cbr.calculations.sors.stages import (SorsModelInputs, SorsConstraintModel, SorsInferenceState,
                     SorsCandidateFacts, SorsCompiledProblem, SorsFeasibilityAssessment,
                     SorsOptimizationProposal, SorsOptimizationRecord, SorsCertifiedValues)


_CLASSES = (
    SorsRunConfig, SorsCrosswalkConfig, SorsDeterministicConfig, SorsOptimizationConfig,
    SorsSelectionPolicy, SorsTargetScope, SorsSourceBundle, SorsRestorationResult,
    SorsCrosswalkResult, SorsRunSummary, SorsQuantityGraph, StrictCompilation,
    StrictFeasibilityExecution, SorsPublicationGraph, SorsPublicationLedger,
    CsrMatrixData, SorsLinearProblem, LinearTarget, SolveResult,
    SorsModelInputs, SorsConstraintModel, SorsInferenceState, SorsCandidateFacts,
    SorsCompiledProblem, SorsFeasibilityAssessment, SorsOptimizationProposal, SorsOptimizationRecord,
    SorsCertifiedValues, ByteIdentity, UsedInputReceipt, SorsContentEvidence,
    SnapshotCoverage, CoverageDimension, SourceCoordinate, SourceUse, ValueContext,
    Assessment, DerivedDataset, SourceDataset, IntegratedDataset, View,
    SorsWorkbookRequest, SorsPivotRequest, SorsViewPack, SorsPivotResult,
    CrosswalkCompilation, _ScenarioExecution, CrosswalkModel, CrosswalkState,
    CrosswalkCandidates, CrosswalkProblem, CrosswalkFeasibility, CrosswalkOptimization,
)
SNAPSHOT_SCHEMA = "stratbox.sors.value/2"
_CLOSURE_TYPE_ID = "domain.cbr.sors.interval_closure_state"
_TYPES = MappingProxyType({semantic_type_id(cls): cls for cls in _CLASSES})
assert len(_TYPES) == len(_CLASSES)


def _option(settings, context, name, default):
    params = getattr(context, "parameters", {}) if context is not None else {}
    return params.get(name, settings.get(name, default) if isinstance(settings, Mapping) else default)


def _checkpoint(context):
    if context is not None and hasattr(context, "checkpoint"):
        context.checkpoint()


def encode(value, *, max_bytes=256 * 1024 * 1024, max_cells=80_000_000, context=None):
    cells = 0

    def pack(item, depth=0):
        nonlocal cells
        if depth > 128:
            raise StratboxValueError("sors.snapshot_depth_limit")
        if isinstance(item, pd.DataFrame):
            cells += item.size
            if cells > max_cells:
                raise StratboxValueError("sors.snapshot_cell_limit")
            _checkpoint(context)
            return {"frame": {
                "columns": _axis_value(item.columns), "index": _axis_value(item.index),
                "dtypes": [_dtype_value(dtype) for dtype in item.dtypes],
                "rows": [[pack(v, depth + 1) for v in row] for row in _frame_rows(item)],
            }}
        if isinstance(item, np.ndarray):
            if item.dtype.kind not in "biuf":
                raise StratboxTypeError("sors.snapshot_array_dtype")
            cells += item.size
            if cells > max_cells:
                raise StratboxValueError("sors.snapshot_cell_limit")
            return {"array": {"dtype": item.dtype.str, "shape": list(item.shape),
                              "bytes": item.tobytes(order="C").hex()}}
        if isinstance(item, SorsIntervalClosureState):
            closure = {
                "quantities": item.quantities_grid, "relations": item._relations_grid,
                "bindings": item._bindings_grid, "derivations": item.derivations_grid,
                "conflicts": item.conflicts_grid, "tolerance": item.tolerance,
                "max_passes": item.max_passes, "total_passes": item.total_passes,
                "total_bound_updates": item.total_bound_updates,
            }
            return {"type": _CLOSURE_TYPE_ID, "schema": 1,
                    "fields": {name: pack(value, depth + 1) for name, value in closure.items()}}
        if type(item) in _CLASSES:
            return {"type": semantic_type_id(type(item)), "schema": semantic_schema(type(item)), "fields": {
                field.name: pack(getattr(item, field.name), depth + 1) for field in fields(item) if field.init}}
        if is_dataclass(item):
            raise StratboxTypeError("sors.snapshot_unadmitted_type")
        if isinstance(item, Mapping):
            if any(type(key) is not str for key in item):
                raise StratboxTypeError("sors.snapshot_string_keys_required")
            # Row dictionaries also determine table column order when a ledger
            # is materialized. Retain their order explicitly in the data format.
            return {"mapping": [[key, pack(value, depth + 1)] for key, value in item.items()]}
        if isinstance(item, (tuple, list)):
            return {"tuple" if isinstance(item, tuple) else "list": [pack(v, depth + 1) for v in item]}
        if isinstance(item, (set, frozenset)):
            values = [pack(v, depth + 1) for v in item]
            return {"set": sorted(values, key=lambda x: json.dumps(x, sort_keys=True))}
        return {"scalar": _atom(item)}

    data = json.dumps({"schema": SNAPSHOT_SCHEMA, "value": pack(value)}, ensure_ascii=False,
                      sort_keys=True, separators=(",", ":"), allow_nan=False).encode("utf-8")
    if len(data) > max_bytes:
        raise StratboxValueError("sors.snapshot_byte_limit")
    return data


def decode(data, *, max_bytes=256 * 1024 * 1024, max_cells=80_000_000, context=None):
    if type(data) is not bytes or len(data) > max_bytes:
        raise StratboxValueError("sors.snapshot_byte_limit")
    cells = 0

    def pairs(items):
        result = {}
        for key, value in items:
            if key in result:
                raise StratboxValueError("sors.snapshot_duplicate_key")
            result[key] = value
        return result

    def unpack(item, depth=0):
        nonlocal cells
        if depth > 128 or not isinstance(item, dict):
            raise StratboxValueError("sors.snapshot_structure_invalid")
        if set(item) == {"scalar"}:
            return _unatom(item["scalar"])
        if set(item) == {"mapping"} and isinstance(item["mapping"], list):
            result = {}
            for pair in item["mapping"]:
                if not isinstance(pair, list) or len(pair) != 2 or type(pair[0]) is not str or pair[0] in result:
                    raise StratboxValueError("sors.snapshot_mapping_invalid")
                result[pair[0]] = unpack(pair[1], depth + 1)
            return result
        for tag, constructor in (("tuple", tuple), ("list", list), ("set", frozenset)):
            if set(item) == {tag} and isinstance(item[tag], list):
                return constructor(unpack(value, depth + 1) for value in item[tag])
        if set(item) == {"type", "schema", "fields"}:
            if item["type"] == _CLOSURE_TYPE_ID:
                if type(item["schema"]) is not int or item["schema"] != 1:
                    raise CodecError("codec.unsupported_type_schema", type_id=_CLOSURE_TYPE_ID, schema=item["schema"])
                values = item["fields"]
                if not isinstance(values, dict) or set(values) != {
                        "quantities", "relations", "bindings", "derivations", "conflicts", "tolerance",
                        "max_passes", "total_passes", "total_bound_updates"}:
                    raise StratboxValueError("sors.snapshot_closure_invalid")
                value = {name: unpack(part, depth + 1) for name, part in values.items()}
                result = SorsIntervalClosureState(SorsQuantityGraph(value["quantities"], value["relations"], value["bindings"]),
                                                  tolerance=value["tolerance"], max_passes=value["max_passes"])
                result.derivations_grid, result.conflicts_grid = value["derivations"], value["conflicts"]
                result.total_passes, result.total_bound_updates = value["total_passes"], value["total_bound_updates"]
                return result
            cls = _TYPES.get(item["type"]) if isinstance(item["type"], str) else None
            if cls is None or not isinstance(item["fields"], dict):
                raise StratboxValueError("sors.snapshot_unadmitted_type")
            if type(item["schema"]) is not int or item["schema"] != semantic_schema(cls):
                raise CodecError("codec.unsupported_type_schema", type_id=item["type"], schema=item["schema"])
            if set(item["fields"]) != {field.name for field in fields(cls) if field.init}:
                raise StratboxValueError("sors.snapshot_record_fields_invalid")
            return cls(**{key: unpack(value, depth + 1) for key, value in item["fields"].items()})
        if set(item) == {"frame"}:
            value = item["frame"]
            if not isinstance(value, dict) or set(value) != {"columns", "index", "dtypes", "rows"}:
                raise StratboxValueError("sors.snapshot_frame_invalid")
            columns, index = _axis_from(value["columns"]), _axis_from(value["index"])
            if not isinstance(value["rows"], list) or len(value["rows"]) != len(index):
                raise StratboxValueError("sors.snapshot_frame_invalid")
            cells += len(columns) * len(index)
            if cells > max_cells:
                raise StratboxValueError("sors.snapshot_cell_limit")
            if len(value["dtypes"]) != len(columns) or any(len(row) != len(columns) for row in value["rows"]):
                raise StratboxValueError("sors.snapshot_frame_invalid")
            _checkpoint(context)
            # Construct each column in its declared dtype. Building an inferred
            # frame first would turn object-column None into NaN irreversibly.
            restored = [[unpack(v, depth + 1) for v in row] for row in value["rows"]]
            series = [pd.Series([row[position] for row in restored], index=index,
                                dtype=_dtype_from(dtype))
                      for position, dtype in enumerate(value["dtypes"])]
            result = pd.concat(series, axis=1) if series else pd.DataFrame(index=index)
            result.columns = columns
            return result
        if set(item) == {"array"}:
            value = item["array"]
            if not isinstance(value, dict) or set(value) != {"dtype", "shape", "bytes"}:
                raise StratboxValueError("sors.snapshot_array_invalid")
            dtype = np.dtype(value["dtype"])
            if dtype.kind not in "biuf" or not isinstance(value["shape"], list):
                raise StratboxValueError("sors.snapshot_array_invalid")
            shape = tuple(value["shape"])
            if any(type(n) is not int or n < 0 for n in shape):
                raise StratboxValueError("sors.snapshot_array_invalid")
            size = 1
            for n in shape:
                size *= n
            cells += size
            if cells > max_cells:
                raise StratboxValueError("sors.snapshot_cell_limit")
            if (not isinstance(value["bytes"], str) or len(value["bytes"]) != size * dtype.itemsize * 2
                    or dtype.str != value["dtype"]):
                raise StratboxValueError("sors.snapshot_array_invalid")
            try:
                raw = bytes.fromhex(value["bytes"])
            except ValueError as exc:
                raise StratboxValueError("sors.snapshot_array_invalid") from exc
            if raw.hex() != value["bytes"]:
                raise StratboxValueError("sors.snapshot_array_invalid")
            result = np.frombuffer(raw, dtype=dtype).reshape(shape).copy()
            if result.tobytes(order="C") != raw:
                raise StratboxValueError("sors.snapshot_array_invalid")
            return result
        raise StratboxValueError("sors.snapshot_structure_invalid")

    try:
        payload = json.loads(data.decode("utf-8"), object_pairs_hook=pairs,
                             parse_constant=lambda value: (_ for _ in ()).throw(StratboxValueError("sors.snapshot_nonfinite")))
    except (UnicodeError, json.JSONDecodeError, RecursionError) as exc:
        raise StratboxValueError("sors.snapshot_structure_invalid") from exc
    if not isinstance(payload, dict) or set(payload) != {"schema", "value"} or payload["schema"] != SNAPSHOT_SCHEMA:
        raise CodecError("codec.unsupported_schema", schema=payload.get("schema") if isinstance(payload, dict) else None)
    return unpack(payload["value"])


def value_encode(inputs, settings, context):
    data = encode(inputs["value"], max_bytes=_option(settings, context, "max_bytes", 256 * 1024 * 1024),
                  max_cells=_option(settings, context, "max_cells", 80_000_000), context=context)
    value = inputs["value"]
    lineage = tuple(getattr(value, "lineage", ()))
    if not lineage and isinstance(value, (SorsRestorationResult, SorsCrosswalkResult)):
        strict = value.strict_result if isinstance(value, SorsCrosswalkResult) else value
        lineage = tuple(strict.source_bundle.lineage) if strict.source_bundle else ()
    uses = tuple(getattr(value, "source_uses", ()))
    if not uses and isinstance(value, (SorsRestorationResult, SorsCrosswalkResult)):
        from stratbox.domains.russia.cbr.calculations.sors.identity import source_uses
        uses = source_uses(value)
    return {"representation": EncodedProduct(data, "application/vnd.stratbox.sors+json", lineage, source_uses=uses,
        assessment=getattr(value, "assessment", None))}


def value_decode(inputs, settings, context):
    from stratbox.core.materials.access import bounded_material_bytes
    data = bounded_material_bytes(inputs["representation"], context,
        max_bytes=_option(settings, context, "max_materialized_bytes", 32 * 1024 * 1024))
    return {"value": decode(data, max_bytes=_option(settings, context, "max_bytes", 256 * 1024 * 1024),
                             max_cells=_option(settings, context, "max_cells", 80_000_000), context=context)}
