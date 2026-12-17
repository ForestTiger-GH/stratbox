"""Exact typed canonical trees, independent of the portable type registry."""
from stratbox.shared.errors import StratboxValueError
from collections.abc import Mapping
from dataclasses import fields, is_dataclass
from datetime import date, datetime, time, timedelta
from decimal import Decimal
from enum import Enum
import json

from stratbox.shared.data.codecs.schema import VALUE_SCHEMA, CodecError, semantic_type_id, semantic_schema


def _sort_token(node):
    # The canonical order uses ASCII escapes even for UTF-8 output.
    return json.encoder.encode_basestring_ascii(node) if type(node) is str else json.dumps(node, sort_keys=True)


def canonical_tree(value, *, max_nodes=10_000_000, max_depth=128):
    """Encode a bounded semantic tree in the current explicit value epoch."""
    if type(max_nodes) is not int or max_nodes < 1 or type(max_depth) is not int or max_depth < 1:
        raise CodecError("codec.invalid_limits")
    active, count = set(), 0
    def encode(item, depth=0):
        nonlocal count
        count += 1
        if count > max_nodes or depth > max_depth:
            raise CodecError("codec.structure_limit")
        if item is None or type(item) in {str, int, bool}:
            return item
        key = id(item)
        if key in active:
            raise CodecError("codec.cyclic_value")
        active.add(key)
        try:
            return _node(item, lambda part: encode(part, depth + 1))
        finally:
            active.remove(key)
    return {"schema": VALUE_SCHEMA, "value": encode(value)}


def _node(value, encode):
    if isinstance(value, Enum) and isinstance(value.value, str):
        return value.value
    if type(value).__module__.startswith("numpy") and hasattr(value, "dtype") and type(value).__name__ != "ndarray":
        if value.dtype.hasobject or value.dtype.kind not in "biufcmM": raise CodecError("codec.ndarray_dtype_not_admitted")
        return {"numpy_scalar": {"dtype": value.dtype.str, "bytes": value.tobytes().hex()}}
    if value is None or type(value) in {str, int, bool}:
        return value
    if isinstance(value, Decimal):
        if value.is_infinite(): return {"decimal_infinity": str(value)}
        if not value.is_finite(): raise StratboxValueError("identity.decimal_nan")
        return {"decimal": str(value)}
    if isinstance(value, float):
        import struct
        return {"float_bits": struct.pack(">d", value).hex()}
    if isinstance(value, bytes):
        return {"bytes": value.hex()}
    if type(value).__module__.startswith("pandas") and type(value).__name__ in {"NAType", "NaTType"}:
        return {"missing_scalar": type(value).__name__}
    if type(value).__module__.startswith("pandas") and type(value).__name__ == "Timestamp":
        from stratbox.shared.data.codecs.frames import _temporal_value
        return {"pandas_timestamp": _temporal_value(value)}
    if type(value).__module__.startswith("pandas") and type(value).__name__ == "Timedelta":
        return {"pandas_timedelta_ns": str(value.value)}
    if isinstance(value, datetime):
        from stratbox.shared.data.codecs.frames import _temporal_value
        return {"datetime": _temporal_value(value)}
    if isinstance(value, time):
        from stratbox.shared.data.codecs.frames import _temporal_value
        return {"time": _temporal_value(value)}
    if isinstance(value, date):
        return {"date": value.isoformat()}
    if isinstance(value, timedelta):
        return {"timedelta": (value.days, value.seconds, value.microseconds)}
    if type(value).__module__.startswith("numpy") and type(value).__name__ == "ndarray":
        if value.dtype.hasobject or value.dtype.kind not in "biufcmM": raise StratboxValueError("codec.ndarray_dtype_not_admitted")
        return {"ndarray": {"dtype":value.dtype.str, "shape":list(value.shape), "bytes":value.tobytes(order="C").hex()}}
    if type(value).__module__.startswith("numpy") and hasattr(value, "dtype"):
        if value.dtype.hasobject or value.dtype.kind not in "biufcmM": raise CodecError("codec.ndarray_dtype_not_admitted")
        return {"numpy_scalar": {"dtype": value.dtype.str, "bytes": value.tobytes().hex()}}
    if type(value).__module__.startswith("pandas"):
        if type(value).__name__ in {"NAType", "NaTType"}:
            return {"missing_scalar": type(value).__name__}
        if hasattr(value, "columns") and hasattr(value, "itertuples"):
            from stratbox.shared.data.codecs.frames import _atom, _axis_value, _dtype_value, _frame_rows
            return {"dataframe": {"columns": _axis_value(value.columns),
                "index": _axis_value(value.index), "dtypes": [_dtype_value(x) for x in value.dtypes],
                "rows": [[_atom(item) for item in row] for row in _frame_rows(value)]}}
        if hasattr(value, "isoformat"):
            return {"timestamp": value.isoformat()}
    if isinstance(value, Mapping):
        pairs = [(encode(key), encode(item)) for key, item in value.items()]
        return {"mapping": sorted(pairs, key=lambda pair: _sort_token(pair[0]))}
    if isinstance(value, (tuple, list)):
        return {"tuple": [encode(item) for item in value]}
    if isinstance(value, (set, frozenset)):
        return {"set": sorted((encode(item) for item in value), key=_sort_token)}
    if is_dataclass(value) and not isinstance(value, type):
        return {"type": semantic_type_id(type(value)), "schema": semantic_schema(type(value)),
                "fields": {item.name: encode(getattr(value, item.name)) for item in fields(value)}}
    raise StratboxValueError("identity.opaque_value")


def canonical_chunks(tree, *, ensure_ascii, block_size=65536):
    """Emit the verified JSON tree without a generator hop per lexical token.

    Only completed blocks bubble through the recursive walk. Dictionary keys in
    the typed tree are schema tags and field names, all text. User mapping keys
    are nodes inside the ordered pair array. The wire encoding retains the
    distinction between ASCII escapes for storage and UTF-8 for history limits.
    """
    if type(block_size) is not int or block_size < 1:
        raise CodecError("codec.invalid_limits")
    encoder = json.JSONEncoder(sort_keys=True, separators=(',', ':'), ensure_ascii=ensure_ascii,
                               allow_nan=False)
    quote = json.encoder.encode_basestring_ascii if ensure_ascii else json.encoder.encode_basestring
    parts, size, tail = [], 0, b""
    width = max(1, block_size // 16)

    def append(text):
        nonlocal size
        parts.append(text)
        size += len(text)

    def flush():
        nonlocal size, tail
        data = tail + ''.join(parts).encode('utf-8')
        size = 0
        parts.clear()
        stop = len(data) - len(data) % block_size
        tail = data[stop:]
        for start in range(0, stop, block_size):
            yield data[start:start + block_size]

    def visit(value):
        if type(value) is str:
            if len(value) <= width:
                append(quote(value))
            else:
                append('"')
                for start in range(0, len(value), width):
                    append(quote(value[start:start + width])[1:-1])
                    if size >= block_size:
                        yield from flush()
                append('"')
        elif isinstance(value, (tuple, list)):
            append('[')
            for i, part in enumerate(value):
                if i:
                    append(',')
                yield from visit(part)
            append(']')
        elif isinstance(value, dict):
            append('{')
            for i, key in enumerate(sorted(value)):
                if i:
                    append(',')
                append(quote(key))
                append(':')
                yield from visit(value[key])
            append('}')
        elif value is None:
            append('null')
        elif type(value) is bool:
            append('true' if value else 'false')
        elif type(value) is int:
            append(str(value))
        else:
            append(encoder.encode(value))
        if size >= block_size:
            yield from flush()

    yield from visit(tree)
    if parts:
        yield from flush()
    if tail:
        yield tail
