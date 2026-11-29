"""Exact scalar, dtype and axis data for portable scientific pandas values.

The vocabulary is explicit data. Descriptors never import classes or select a
component release. The Stratbox repository build owns this encoding.
"""
from __future__ import annotations
from stratbox.shared.errors import StratboxTypeError, StratboxValueError
from datetime import date, datetime, time, timedelta, timezone
from decimal import Decimal
import re
import struct


_DTYPES = frozenset({
    "object", "bool", "boolean", "string", "str", "int8", "int16", "int32", "int64",
    "uint8", "uint16", "uint32", "uint64", "float32", "float64",
    "Int8", "Int16", "Int32", "Int64", "UInt8", "UInt16", "UInt32", "UInt64",
    "Float32", "Float64", "datetime64[ns]", "datetime64[us]", "datetime64[ms]",
    "datetime64[s]", "timedelta64[ns]", "timedelta64[us]", "timedelta64[ms]", "timedelta64[s]",
})


def _temporal_value(value):
    """Preserve wall time, actual offset, named-zone rules and fold separately."""
    tz = value.tzinfo
    zone = None
    if tz is not None:
        key = getattr(tz, "key", None) or getattr(tz, "zone", None)
        if isinstance(key, str) and key:
            zone = {"kind": "named", "key": key}
        else:
            offset = value.utcoffset()
            if offset is None:
                raise StratboxValueError("dataframe.timezone_unsupported")
            micros = (offset.days * 86400 + offset.seconds) * 1_000_000 + offset.microseconds
            zone = {"kind": "fixed", "offset_us": micros, "name": value.tzname()}
    return {"iso": value.isoformat(), "zone": zone, "fold": value.fold}


def _temporal_from(value, *, kind="datetime"):
    from zoneinfo import ZoneInfo
    if (not isinstance(value, dict) or set(value) != {"iso", "zone", "fold"}
            or not isinstance(value["iso"], str) or type(value["fold"]) is not int
            or value["fold"] not in {0, 1}):
        raise StratboxValueError("dataframe.temporal_invalid")
    zone = value["zone"]
    tz = None
    if zone is not None:
        if not isinstance(zone, dict):
            raise StratboxValueError("dataframe.timezone_invalid")
        if set(zone) == {"kind", "key"} and zone["kind"] == "named":
            if not isinstance(zone["key"], str) or not 0 < len(zone["key"]) <= 512:
                raise StratboxValueError("dataframe.timezone_invalid")
            tz = ZoneInfo(zone["key"])
        elif set(zone) == {"kind", "offset_us", "name"} and zone["kind"] == "fixed":
            if (type(zone["offset_us"]) is not int or not isinstance(zone["name"], str)
                    or not 0 < len(zone["name"]) <= 512):
                raise StratboxValueError("dataframe.timezone_invalid")
            tz = timezone(timedelta(microseconds=zone["offset_us"]), zone["name"])
        else:
            raise StratboxValueError("dataframe.timezone_invalid")
    if kind == "timestamp":
        import pandas as pd
        result = pd.Timestamp(value["iso"])
        result = result.tz_convert(tz) if tz is not None and result.tzinfo is not None else result.replace(tzinfo=tz)
    elif kind == "datetime":
        result = datetime.fromisoformat(value["iso"])
        result = result.astimezone(tz) if tz is not None and result.tzinfo is not None else result.replace(tzinfo=tz)
    elif kind == "time":
        result = time.fromisoformat(value["iso"]).replace(tzinfo=tz)
    else:
        raise StratboxValueError("dataframe.temporal_kind_invalid")
    result = result.replace(fold=value["fold"])
    if _temporal_value(result) != value:
        raise StratboxValueError("dataframe.temporal_noncanonical")
    return result


def _atom(value):
    import numpy as np
    import pandas as pd

    if value is None:
        return ["none"]
    if value is pd.NA:
        return ["na"]
    if value is pd.NaT:
        return ["nat"]
    if isinstance(value, np.generic):
        if value.dtype.hasobject or value.dtype.kind not in "biufcmM":
            raise StratboxTypeError("dataframe.scalar_unsupported")
        return ["numpy_scalar", {"dtype": value.dtype.str, "bytes": value.tobytes().hex()}]
    if type(value) is bool:
        return ["bool", value]
    if type(value) is int:
        return ["int", str(value)]
    if type(value) is float:
        return ["float_bits", struct.pack(">d", value).hex()]
    if isinstance(value, Decimal):
        if value.is_infinite():
            return ["decimal_infinity", str(value)]
        if value.is_finite():
            return ["decimal", str(value)]
    if isinstance(value, pd.Timestamp):
        return ["timestamp", _temporal_value(value)]
    if isinstance(value, datetime):
        return ["datetime", _temporal_value(value)]
    if isinstance(value, date):
        return ["date", value.isoformat()]
    if isinstance(value, time):
        return ["time", _temporal_value(value)]
    if isinstance(value, pd.Timedelta):
        return ["timedelta_ns", str(value.value)]
    if isinstance(value, timedelta):
        return ["timedelta_us", str((value.days * 86400 + value.seconds) * 1_000_000 + value.microseconds)]
    if type(value) is str:
        return ["text", value]
    if isinstance(value, tuple):
        return ["tuple", [_atom(item) for item in value]]
    raise StratboxTypeError("dataframe.scalar_unsupported")


def _unatom(value):
    import pandas as pd

    if not isinstance(value, list) or not value or len(value) > 2:
        raise StratboxValueError("dataframe.scalar_invalid")
    tag = value[0]
    if tag in {"none", "na", "nat"} and len(value) == 1:
        return {"none": None, "na": pd.NA, "nat": pd.NaT}[tag]
    if len(value) != 2:
        raise StratboxValueError("dataframe.scalar_invalid")
    item = value[1]
    if tag == "bool" and type(item) is bool:
        result = item
    elif tag == "int" and isinstance(item, str):
        result = int(item)
    elif tag == "float_bits" and isinstance(item, str) and len(item) == 16:
        result = struct.unpack(">d", bytes.fromhex(item))[0]
    elif tag == "decimal" and isinstance(item, str):
        result = Decimal(item)
        if not result.is_finite():
            raise StratboxValueError("dataframe.scalar_noncanonical")
    elif tag == "decimal_infinity" and isinstance(item, str):
        result = Decimal(item)
        if not result.is_infinite():
            raise StratboxValueError("dataframe.scalar_noncanonical")
    elif tag == "numpy_scalar" and isinstance(item, dict):
        import numpy as np
        if set(item) != {"dtype", "bytes"} or not isinstance(item["dtype"], str) or not isinstance(item["bytes"], str):
            raise StratboxValueError("dataframe.scalar_invalid")
        dtype = np.dtype(item["dtype"])
        if dtype.hasobject or dtype.kind not in "biufcmM":
            raise StratboxValueError("dataframe.scalar_invalid")
        raw = bytes.fromhex(item["bytes"])
        if len(raw) != dtype.itemsize:
            raise StratboxValueError("dataframe.scalar_invalid")
        result = np.frombuffer(raw, dtype=dtype)[0]
    elif tag == "text" and isinstance(item, str):
        result = item
    elif tag == "date" and isinstance(item, str):
        result = date.fromisoformat(item)
    elif tag == "time" and isinstance(item, dict):
        result = _temporal_from(item, kind="time")
    elif tag == "datetime" and isinstance(item, dict):
        result = _temporal_from(item, kind="datetime")
    elif tag == "timestamp" and isinstance(item, dict):
        result = _temporal_from(item, kind="timestamp")
    elif tag == "timedelta_ns" and isinstance(item, str):
        result = pd.Timedelta(int(item), unit="ns")
    elif tag == "timedelta_us" and isinstance(item, str):
        result = timedelta(microseconds=int(item))
    elif tag == "tuple" and isinstance(item, list):
        result = tuple(_unatom(x) for x in item)
    else:
        raise StratboxValueError("dataframe.scalar_invalid")
    if _atom(result) != value:
        raise StratboxValueError("dataframe.scalar_noncanonical")
    return result


def _frame_rows(frame):
    """Keep narrow IEEE bits and object scalars without copying column buffers."""
    if not len(frame.columns):
        return (() for _ in frame.index)
    columns = (frame.iloc[:, position] for position in range(len(frame.columns)))
    # Ordinary int and float64 columns expose exact Python values. Narrow
    # floats need native scalar access: widening can quiet signaling NaNs.
    return zip(*(column.array if column.dtype.kind == "f" and column.dtype.itemsize < 8
                 else column for column in columns))


def _dtype_value(dtype):
    import pandas as pd

    if isinstance(dtype, pd.CategoricalDtype):
        return {"kind": "category", "dtype": _dtype_value(dtype.categories.dtype),
                "ordered": dtype.ordered, "categories": [_atom(x) for x in dtype.categories]}
    text = str(dtype)
    if text not in _DTYPES and not re.fullmatch(r"datetime64\[(?:ns|us|ms|s), [A-Za-z0-9_+/:. -]+\]", text):
        raise StratboxValueError("dataframe.dtype_unsupported")
    return {"kind": "scalar", "dtype": text}


def _dtype_from(value):
    import pandas as pd

    if not isinstance(value, dict):
        raise StratboxValueError("dataframe.dtype_invalid")
    if value.get("kind") == "category" and set(value) == {"kind", "dtype", "ordered", "categories"}:
        if type(value["ordered"]) is not bool or not isinstance(value["categories"], list):
            raise StratboxValueError("dataframe.dtype_invalid")
        categories = pd.Index([_unatom(x) for x in value["categories"]],
                              dtype=_dtype_from(value["dtype"]), tupleize_cols=False)
        result = pd.CategoricalDtype(categories, ordered=value["ordered"])
    elif value.get("kind") == "scalar" and set(value) == {"kind", "dtype"}:
        text = value["dtype"]
        if not isinstance(text, str) or (text not in _DTYPES and not re.fullmatch(
                r"datetime64\[(?:ns|us|ms|s), [A-Za-z0-9_+/:. -]+\]", text)):
            raise StratboxValueError("dataframe.dtype_unsupported")
        result = pd.api.types.pandas_dtype(text)
    else:
        raise StratboxValueError("dataframe.dtype_invalid")
    if _dtype_value(result) != value:
        raise StratboxValueError("dataframe.dtype_noncanonical")
    return result


def _axis_value(axis):
    import pandas as pd

    multi = isinstance(axis, pd.MultiIndex)
    dtypes = tuple(axis.dtypes) if multi else (axis.dtype,)
    labels = axis.array if not multi and axis.dtype.kind == "f" and axis.dtype.itemsize < 8 else axis
    return {"multi": multi, "names": [_atom(x) for x in axis.names],
            "dtypes": [_dtype_value(dtype) for dtype in dtypes],
            "values": [_atom(x) for x in labels]}


def _axis_from(value):
    import pandas as pd

    if not isinstance(value, dict) or set(value) != {"multi", "names", "dtypes", "values"}:
        raise StratboxValueError("dataframe.axis_invalid")
    if type(value["multi"]) is not bool or any(not isinstance(value[key], list) for key in ("names", "dtypes", "values")):
        raise StratboxValueError("dataframe.axis_invalid")
    names = [_unatom(x) for x in value["names"]]
    dtypes = [_dtype_from(x) for x in value["dtypes"]]
    labels = [_unatom(x) for x in value["values"]]
    if not names or len(names) != len(dtypes):
        raise StratboxValueError("dataframe.axis_invalid")
    if value["multi"]:
        if any(not isinstance(x, tuple) or len(x) != len(names) for x in labels):
            raise StratboxValueError("dataframe.axis_invalid")
        arrays = [pd.Index([x[index] for x in labels], dtype=dtype, tupleize_cols=False)
                  for index, dtype in enumerate(dtypes)]
        result = pd.MultiIndex.from_arrays(arrays, names=names)
    else:
        if len(names) != 1:
            raise StratboxValueError("dataframe.axis_invalid")
        result = pd.Index(labels, dtype=dtypes[0], name=names[0], tupleize_cols=False)
    if _axis_value(result) != value:
        raise StratboxValueError("dataframe.axis_noncanonical")
    return result
