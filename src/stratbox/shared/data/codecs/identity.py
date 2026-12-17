"""Bounded streaming of the canonical typed identity representation.

The byte stream matches the canonical JSON representation for admitted values.
No caller-provided digest substitutes for content, and large byte bodies never
become a full hexadecimal string or a complete temporary JSON tree.
"""
from stratbox.shared.errors import StratboxValueError
from collections.abc import Mapping
from dataclasses import fields, is_dataclass
from decimal import Decimal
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

    # All fragments share one bounded sink. Forwarding each token through
    # every enclosing generator costs O(depth) work per byte fragment.
    digest, buffer, size = sha256(), [], 0

    def write(piece):
        nonlocal size
        buffer.append(piece)
        size += len(piece)
        if size >= 65536:
            digest.update(''.join(buffer).encode())
            buffer.clear()
            size = 0

    # Consecutive tabular rows often have identical keys. Only pre-encode
    # small, exact text keys, and keep the cache local to this traversal.
    # No value, fingerprint, or type supplied by a caller can be reused.
    layouts = {}

    def text_layout(names):
        if len(names) > 128 or not all(type(name) is str and len(name) <= 128 for name in names):
            return None
        layout = layouts.get(names)
        if layout is None:
            layout = tuple((index, ('[' if pos == 0 else ',[')
                            + json.encoder.encode_basestring(names[index]) + ',')
                           for pos, index in enumerate(sorted(range(len(names)), key=lambda i: _sort_token(names[i]))))
            if len(layouts) < 8:
                layouts[names] = layout
        return layout

    def sequence(values, depth):
        write('[')
        first = True
        for item in values:
            if not first:
                write(',')
            first = False
            emit(item, depth + 1)
        write(']')

    def emit(item, depth=0):
        nonlocal nodes
        nodes += 1
        if nodes > max_nodes or depth > max_depth:
            raise StratboxValueError('identity.structure_limit')
        if type(item) is str:
            write(json.encoder.encode_basestring(item))
            return
        if type(item) is int:
            write(str(item))
            return
        if item is None or type(item) is bool:
            write('null' if item is None else 'true' if item else 'false')
            return
        if type(item) is Decimal and item.is_finite():
            write('{"decimal":"' + str(item) + '"}')
            return
        # Observation grains, dimensions and certificate witnesses are
        # short text pairs. Keep tuple framing and both child charges exact.
        if (type(item) is tuple and len(item) == 2 and type(item[0]) is str
                and (type(item[1]) is str or item[1] is None)):
            nodes += 2
            if nodes > max_nodes or depth + 1 > max_depth:
                raise StratboxValueError('identity.structure_limit')
            right = 'null' if item[1] is None else json.encoder.encode_basestring(item[1])
            write('{"tuple":[' + json.encoder.encode_basestring(item[0]) + ',' + right + ']}')
            return
        if isinstance(item, bytes):
            write('{"bytes":"')
            for offset in range(0, len(item), 32768):
                write(item[offset:offset + 32768].hex())
            write('"}')
            return
        key = id(item)
        if key in active:
            raise StratboxValueError('identity.cyclic_value')
        active.add(key)
        try:
            if isinstance(item, Mapping):
                names = tuple(item)
                layout = text_layout(names)
                write('{"mapping":[')
                if layout is None:
                    keys = sorted(names, key=lambda name: _sort_token(canonical_node(name)))
                    for index, name in enumerate(keys):
                        write(',[' if index else '[')
                        emit(name, depth + 1)
                        write(',')
                        emit(item[name], depth + 1)
                        write(']')
                else:
                    for index, prefix in layout:
                        # Account for every key, including repeated columns.
                        nodes += 1
                        if nodes > max_nodes or depth + 1 > max_depth:
                            raise StratboxValueError('identity.structure_limit')
                        write(prefix)
                        emit(item[names[index]], depth + 1)
                        write(']')
                write(']}')
            elif isinstance(item, (tuple, list)):
                write('{"tuple":')
                sequence(item, depth)
                write('}')
            elif isinstance(item, (set, frozenset)):
                ordered = sorted(item, key=lambda part: _sort_token(canonical_node(part)))
                write('{"set":')
                sequence(ordered, depth)
                write('}')
            elif is_dataclass(item) and not isinstance(item, type):
                write('{"fields":{')
                for index, field in enumerate(sorted(fields(item), key=lambda field: field.name)):
                    if index:
                        write(',')
                    write(dumps(field.name) + ':')
                    emit(object.__getattribute__(item, field.name), depth + 1)
                write('},"schema":' + dumps(semantic_schema(type(item))) + ',"type":' + dumps(semantic_type_id(type(item))) + '}')
            elif type(item).__module__.startswith('numpy') and type(item).__name__ == 'ndarray':
                if item.dtype.hasobject or item.dtype.kind not in 'biufcmM':
                    raise StratboxValueError('codec.ndarray_dtype_not_admitted')
                write('{"ndarray":{"bytes":"')
                # nditer bounds materialization even for a strided array.
                import numpy as np
                for block in np.nditer(item, flags=['external_loop', 'buffered', 'zerosize_ok'],
                        order='C', buffersize=32768):
                    write(block.tobytes().hex())
                write('","dtype":' + dumps(item.dtype.str) + ',"shape":' + dumps(tuple(item.shape)) + '}}')
            elif type(item).__module__.startswith('pandas') and hasattr(item, 'columns') and hasattr(item, 'itertuples'):
                from stratbox.shared.data.codecs.frames import _atom, _axis_value, _dtype_value, _frame_rows
                write('{"dataframe":{"columns":' + dumps(_axis_value(item.columns)))
                write(',"dtypes":' + dumps([_dtype_value(dtype) for dtype in item.dtypes]))
                write(',"index":' + dumps(_axis_value(item.index)) + ',"rows":[')
                rows = _frame_rows(item)
                for index, row in enumerate(rows):
                    if index:
                        write(',')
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
                    write(dumps(encoded))
                write(']}}')
            else:
                if _note_enum is not None and isinstance(item, Enum):
                    _note_enum()
                write(dumps(_node(item, canonical_node)))
        finally:
            active.remove(key)

    write('{"schema":' + dumps(VALUE_SCHEMA) + ',"value":')
    emit(value)
    write('}')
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
