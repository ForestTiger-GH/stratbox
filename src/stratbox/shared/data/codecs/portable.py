"""Bounded replay of explicitly admitted portable schemas."""
from stratbox.shared.errors import StratboxValueError
from datetime import date, datetime, time, timedelta
from decimal import Decimal

from stratbox.shared.data.codecs.canonical import canonical_tree
from stratbox.shared.data.codecs.registry import standard_type_registry
from stratbox.shared.data.codecs.schema import VALUE_SCHEMA, CodecError


def _payload(tree):
    if not isinstance(tree, dict) or set(tree) != {"schema", "value"} or tree["schema"] != VALUE_SCHEMA:
        raise CodecError("codec.unsupported_schema", schema=tree.get("schema") if isinstance(tree, dict) else None)
    return tree["value"]


def validate_portable_tree(tree, *, admitted_types=None, max_nodes=10_000_000, max_depth=128):
    """Validate the typed grammar without constructing scientific buffers."""
    payload = _payload(tree)
    registry = standard_type_registry().with_types(admitted_types)
    atomic_tags = {"decimal", "decimal_infinity", "float_bits", "bytes", "date", "datetime",
                   "time", "timedelta", "pandas_timestamp", "pandas_timedelta_ns", "missing_scalar",
                   "numpy_scalar", "ndarray", "dataframe"}
    pending, nodes = [(payload, 0, True)], 0
    while pending:
        value, depth, typed = pending.pop()
        nodes += 1
        if nodes > max_nodes or depth > max_depth:
            raise CodecError("codec.structure_limit")
        if value is None or type(value) in {str, int, bool}:
            continue
        if not typed:
            if isinstance(value, dict):
                if any(type(key) is not str for key in value):
                    raise CodecError("codec.envelope_not_admitted")
                pending.extend((part, depth + 1, False) for part in value.values())
            elif isinstance(value, (tuple, list)):
                pending.extend((part, depth + 1, False) for part in value)
            else:
                raise CodecError("codec.envelope_not_admitted")
            continue
        if not isinstance(value, dict):
            raise CodecError("codec.envelope_not_admitted")
        if "competent_identity" in value:
            raise CodecError("codec.explicit_scientific_codec_required")
        if set(value) == {"type", "schema", "fields"}:
            descriptor = registry.resolve(value["type"], value["schema"])
            from dataclasses import fields
            expected = {field.name for field in fields(descriptor.cls)}
            if isinstance(value["fields"], dict) and "schema" in expected and "schema" not in value["fields"]:
                raise CodecError("codec.unsupported_schema", type_id=descriptor.type_id)
            if not isinstance(value["fields"], dict) or set(value["fields"]) != expected:
                raise CodecError("codec.fields_invalid", type_id=descriptor.type_id)
            pending.extend((part, depth + 1, True) for part in value["fields"].values())
        elif set(value) in ({"tuple"}, {"set"}):
            parts = next(iter(value.values()))
            if not isinstance(parts, (tuple, list)):
                raise CodecError("codec.envelope_not_admitted")
            pending.extend((part, depth + 1, True) for part in parts)
        elif set(value) == {"mapping"}:
            if not isinstance(value["mapping"], (tuple, list)):
                raise CodecError("codec.mapping_invalid")
            for pair in value["mapping"]:
                if not isinstance(pair, (tuple, list)) or len(pair) != 2:
                    raise CodecError("codec.mapping_invalid")
                pending.extend((part, depth + 1, True) for part in pair)
        elif len(value) == 1 and next(iter(value)) in atomic_tags:
            pending.extend((part, depth + 1, False) for part in value.values())
        else:
            raise CodecError("codec.envelope_not_admitted")
    return tree


def restore_tree(value, *, admitted_types=None, max_nodes=10_000_000, max_depth=128,
                 dataclass_restorer=None):
    """Restore trusted schema entries; artifact bytes never select Python imports.

    An owned validation pass may wrap dataclass construction to reuse an exact
    subtree it has already restored. The optional trusted callback receives the
    resolved descriptor, raw typed node, default constructor and immutable
    registry identity. Reuse must come from its own prior successful restoration
    of the exact canonical subtree under the same registry. It owns bounded,
    private reuse; this decoder retains full grammar and structure validation
    before consulting it.
    """
    validate_portable_tree(value, admitted_types=admitted_types, max_nodes=max_nodes, max_depth=max_depth)
    payload = _payload(value)
    registry = standard_type_registry().with_types(admitted_types)
    registry_identity = tuple(registry.by_id.values()) if dataclass_restorer is not None else ()
    # JSON restores each occurrence separately. Keep repeated labels and keys
    # shared across rows and object columns, just as in an in-memory dataset.
    # This pool belongs to one replay. Unique or long text cannot grow it unboundedly.
    labels = {}

    def share_label(item):
        if type(item) is not str or len(item) > 256:
            return item
        if len(labels) >= 4096:
            return labels.get(item, item)
        return labels.setdefault(item, item)

    nodes = 0
    def decode(item, depth=0):
        nonlocal nodes
        nodes += 1
        if nodes > max_nodes or depth > max_depth:
            raise CodecError("codec.structure_limit")
        def child(part):
            return decode(part, depth + 1)
        if type(item) is str: return share_label(item)
        if item is None or type(item) in {int, bool}: return item
        if not isinstance(item, dict): raise CodecError("codec.envelope_not_admitted")
        if set(item) in ({"decimal"}, {"decimal_infinity"}):
            tag = next(iter(item))
            result = Decimal(item[tag])
            if (tag == "decimal" and not result.is_finite() or tag == "decimal_infinity" and not result.is_infinite()
                    or str(result) != item[tag]):
                raise CodecError("codec.scalar_noncanonical")
            return result
        if set(item) == {"float_bits"}:
            import struct
            return struct.unpack(">d", bytes.fromhex(item["float_bits"]))[0]
        if set(item) == {"bytes"}: return bytes.fromhex(item["bytes"])
        if set(item) == {"tuple"}: return tuple(child(x) for x in item["tuple"])
        if set(item) == {"set"}: return frozenset(child(x) for x in item["set"])
        if set(item) == {"date"}: return date.fromisoformat(item["date"])
        if set(item) == {"datetime"}:
            from stratbox.shared.data.codecs.frames import _temporal_from
            return _temporal_from(item["datetime"], kind="datetime")
        if set(item) == {"time"}:
            from stratbox.shared.data.codecs.frames import _temporal_from
            return _temporal_from(item["time"], kind="time")
        if set(item) == {"timedelta"}: return timedelta(days=item["timedelta"][0], seconds=item["timedelta"][1], microseconds=item["timedelta"][2])
        if set(item) == {"pandas_timestamp"}:
            from stratbox.shared.data.codecs.frames import _temporal_from
            return _temporal_from(item["pandas_timestamp"], kind="timestamp")
        if set(item) == {"pandas_timedelta_ns"}:
            import pandas as pd
            return pd.Timedelta(int(item["pandas_timedelta_ns"]), unit="ns")
        if set(item) == {"missing_scalar"}:
            import pandas as pd
            if item["missing_scalar"] not in {"NAType", "NaTType"}:
                raise CodecError("codec.scalar_noncanonical")
            return pd.NA if item["missing_scalar"] == "NAType" else pd.NaT
        if set(item) == {"mapping"}:
            result = {}
            for pair in item["mapping"]:
                if not isinstance(pair, (tuple, list)) or len(pair) != 2:
                    raise CodecError("codec.mapping_invalid")
                key, value = child(pair[0]), child(pair[1])
                if key in result:
                    raise CodecError("codec.mapping_duplicate_key")
                result[key] = value
            return result
        if set(item) == {"numpy_scalar"}:
            import numpy as np
            descriptor = item["numpy_scalar"]
            if not isinstance(descriptor, dict) or set(descriptor) != {"dtype", "bytes"}:
                raise CodecError("codec.ndarray_descriptor_invalid")
            dtype = np.dtype(descriptor["dtype"])
            if dtype.hasobject or dtype.kind not in "biufcmM":
                raise CodecError("codec.ndarray_dtype_not_admitted")
            raw = bytes.fromhex(descriptor["bytes"])
            if len(raw) != dtype.itemsize:
                raise CodecError("codec.ndarray_descriptor_invalid")
            result = np.frombuffer(raw, dtype=dtype)[0]
            if canonical_tree(result)["value"] != item:
                raise CodecError("codec.ndarray_noncanonical")
            return result
        if set(item) == {"ndarray"}:
            import numpy as np
            descriptor = item["ndarray"]
            if set(descriptor) != {"dtype", "shape", "bytes"}: raise StratboxValueError("codec.ndarray_descriptor_invalid")
            dtype = np.dtype(descriptor["dtype"])
            if dtype.hasobject or dtype.kind not in "biufcmM" or any(type(n) is not int or n < 0 for n in descriptor["shape"]):
                raise StratboxValueError("codec.ndarray_dtype_not_admitted")
            result = np.frombuffer(bytes.fromhex(descriptor["bytes"]), dtype=dtype).reshape(descriptor["shape"]).copy()
            if canonical_tree(result)["value"] != item: raise StratboxValueError("codec.ndarray_noncanonical")
            return result
        if set(item) == {"type", "schema", "fields"}:
            descriptor = registry.resolve(item["type"], item["schema"])
            if dataclass_restorer is None:
                result = descriptor.decode_fields(item["fields"], child)
            else:
                result = dataclass_restorer(descriptor, item,
                    lambda: descriptor.decode_fields(item["fields"], child),
                    registry_identity=registry_identity)
                if type(result) is not descriptor.cls:
                    raise CodecError("codec.type_mismatch", type_id=descriptor.type_id)
            from stratbox.shared.data.datasets.models import SourceDataset
            if isinstance(result, SourceDataset) and result.history_membership is not None:
                from stratbox.shared.data.history.validation import validate_history_view
                validate_history_view(result)
            return result
        if set(item) == {"dataframe"}:
            import pandas as pd
            from stratbox.shared.data.codecs.frames import _unatom, _axis_from, _dtype_from
            frame = item["dataframe"]
            if not isinstance(frame, dict) or set(frame) != {"columns", "index", "dtypes", "rows"}:
                raise StratboxValueError("dataframe.descriptor_invalid")
            columns, index = _axis_from(frame["columns"]), _axis_from(frame["index"])
            rows = [[share_label(_unatom(part)) for part in row] for row in frame["rows"]]
            if len(frame["dtypes"]) != len(columns) or len(rows) != len(index) or any(len(row) != len(columns) for row in rows):
                raise StratboxValueError("dataframe.geometry_mismatch")
            result = pd.DataFrame(rows, columns=columns, index=index, dtype=object)
            for position, dtype in enumerate(frame["dtypes"]):
                result.isetitem(position, result.iloc[:, position].astype(_dtype_from(dtype)))
            if canonical_tree(result)["value"] != item: raise StratboxValueError("dataframe.noncanonical_values")
            return result
        raise StratboxValueError("codec.envelope_not_admitted")
    try:
        return decode(payload)
    finally:
        labels.clear()
