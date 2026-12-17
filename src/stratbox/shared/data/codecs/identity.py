"""Bounded streaming of the canonical typed identity representation.

The byte stream matches the canonical JSON representation for admitted values.
No caller-provided digest substitutes for content, and large byte bodies never
become a full hexadecimal string or a complete temporary JSON tree.
"""
from stratbox.shared.errors import StratboxValueError
from collections.abc import Mapping
from dataclasses import fields, is_dataclass
from enum import Enum
from hashlib import sha256
import json


def exact_fingerprint(value, *, max_nodes=10000000, max_depth=128, _note_enum=None):
    from stratbox.shared.data.codecs.canonical import _node, _sort_token, canonical_tree
    from stratbox.shared.data.codecs.schema import VALUE_SCHEMA, semantic_type_id, semantic_schema
    if type(max_nodes) is not int or max_nodes < 1 or type(max_depth) is not int or max_depth < 1:
        raise StratboxValueError("identity.structure_limit")
    def canonical_node(value):
        if value is None or type(value) in {str, int, bool}:
            return value
        return canonical_tree(value, max_nodes=max_nodes, max_depth=max_depth)["value"]
    active = set()
    nodes = 0
    dumps = json.JSONEncoder(sort_keys=True, ensure_ascii=False, separators=(',', ':')).encode

    def sequence(values, depth):
        yield '['
        first = True
        for item in values:
            if not first:
                yield ','
            first = False
            yield from emit(item, depth + 1)
        yield ']'

    def emit(item, depth=0):
        nonlocal nodes
        nodes += 1
        if nodes > max_nodes or depth > max_depth:
            raise StratboxValueError('identity.structure_limit')
        if type(item) is str:
            yield json.encoder.encode_basestring(item)
            return
        if type(item) is int:
            yield str(item)
            return
        if item is None or type(item) is bool:
            yield 'null' if item is None else 'true' if item else 'false'
            return
        if isinstance(item, bytes):
            yield '{"bytes":"'
            for offset in range(0, len(item), 32768):
                yield item[offset:offset + 32768].hex()
            yield '"}'
            return
        key = id(item)
        if key in active:
            raise StratboxValueError('identity.cyclic_value')
        active.add(key)
        try:
            if isinstance(item, Mapping):
                # Keys are metadata, not a second retained copy of the values.
                keys = [(_sort_token(canonical_node(name)), name) for name in item]
                keys.sort(key=lambda pair: pair[0])
                yield '{"mapping":['
                for index, (_, name) in enumerate(keys):
                    if index:
                        yield ','
                    yield '['
                    yield from emit(name, depth + 1)
                    yield ','
                    yield from emit(item[name], depth + 1)
                    yield ']'
                yield ']}'
            elif isinstance(item, (tuple, list)):
                yield '{"tuple":'
                yield from sequence(item, depth)
                yield '}'
            elif isinstance(item, (set, frozenset)):
                ordered = sorted(item, key=lambda part: _sort_token(canonical_node(part)))
                yield '{"set":'
                yield from sequence(ordered, depth)
                yield '}'
            elif is_dataclass(item) and not isinstance(item, type):
                yield '{"fields":{'
                for index, field in enumerate(sorted(fields(item), key=lambda field: field.name)):
                    if index:
                        yield ','
                    yield dumps(field.name) + ':'
                    yield from emit(object.__getattribute__(item, field.name), depth + 1)
                yield '},"schema":' + dumps(semantic_schema(type(item))) + ',"type":' + dumps(semantic_type_id(type(item))) + '}'
            elif type(item).__module__.startswith('numpy') and type(item).__name__ == 'ndarray':
                if item.dtype.hasobject or item.dtype.kind not in 'biufcmM':
                    raise StratboxValueError('codec.ndarray_dtype_not_admitted')
                yield '{"ndarray":{"bytes":"'
                # nditer bounds materialization even for a strided array.
                import numpy as np
                for block in np.nditer(item, flags=['external_loop', 'buffered', 'zerosize_ok'],
                        order='C', buffersize=32768):
                    yield block.tobytes().hex()
                yield '","dtype":' + dumps(item.dtype.str) + ',"shape":' + dumps(tuple(item.shape)) + '}}'
            elif type(item).__module__.startswith('pandas') and hasattr(item, 'columns') and hasattr(item, 'itertuples'):
                from stratbox.shared.data.codecs.frames import _atom, _axis_value, _dtype_value, _frame_rows
                yield '{"dataframe":{"columns":' + dumps(_axis_value(item.columns))
                yield ',"dtypes":' + dumps([_dtype_value(dtype) for dtype in item.dtypes])
                yield ',"index":' + dumps(_axis_value(item.index)) + ',"rows":['
                rows = _frame_rows(item)
                for index, row in enumerate(rows):
                    if index:
                        yield ','
                    encoded = []
                    for cell in row:
                        try:
                            encoded.append(_atom(cell))
                        except TypeError:
                            # Runtime ownership admits nested object cells even
                            # where the portable scalar-frame codec is narrower.
                            encoded.append(['owned_value', exact_fingerprint(cell,
                                max_nodes=max_nodes - nodes, max_depth=max_depth - depth - 1,
                                _note_enum=_note_enum)])
                    yield dumps(encoded)
                yield ']}}'
            else:
                if _note_enum is not None and isinstance(item, Enum):
                    _note_enum()
                yield dumps(_node(item, canonical_node))
        finally:
            active.remove(key)

    digest, buffer, size = sha256(), [], 0
    def envelope():
        yield '{"schema":' + dumps(VALUE_SCHEMA) + ',"value":'
        yield from emit(value)
        yield '}'
    for piece in envelope():
        buffer.append(piece)
        size += len(piece)
        if size >= 65536:
            digest.update(''.join(buffer).encode())
            buffer, size = [], 0
    if buffer:
        digest.update(''.join(buffer).encode())
    return digest.hexdigest()


def fingerprint(value):
    """Return the SHA-256 digest under the explicit semantic value algorithm."""
    return exact_fingerprint(value)


def fingerprint_and_enum_presence(value):
    """Also record enum members whose runtime type the portable encoding erases."""
    contains_enum = False

    def note_enum():
        nonlocal contains_enum
        contains_enum = True

    return exact_fingerprint(value, _note_enum=note_enum), contains_enum
