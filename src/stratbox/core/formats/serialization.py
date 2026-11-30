"""Bounded portable encoding and restoration of admitted scientific values."""
from __future__ import annotations
import json
from stratbox.shared.errors.failures import ExecutionFailure
from stratbox.shared.data.products import EncodedProduct
from stratbox.shared.data.codecs.canonical import canonical_tree
from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.data.codecs.portable import restore_tree, validate_portable_tree
from stratbox.shared.errors import StratboxValueError
from stratbox.shared.data.configuration import parameter


def value_encode(inputs, settings, parameters, context):
    return {"representation": encode_value(inputs["value"],context=context,
        max_bytes=parameter(parameters, settings,"max_bytes",256*1024*1024))}


def encode_value(value, *, context, admitted_types=None, max_bytes=256 * 1024 * 1024):
    """Bounded shared serializer with an explicit trusted scientific vocabulary."""
    limit = max_bytes
    budget = getattr(context, "budget", None)
    if budget and budget.remaining("output_bytes") is not None: limit = min(limit, budget.remaining("output_bytes"))
    data = bytearray()
    for chunk in json.JSONEncoder(ensure_ascii=False, sort_keys=True, separators=(",", ":")).iterencode(validate_portable_tree(canonical_tree(value),admitted_types=admitted_types)):
        context.checkpoint()
        raw = chunk.encode()
        if len(data) + len(raw) > limit:
            if budget and budget.remaining("output_bytes") is not None: budget.check("output_bytes", len(data) + len(raw))
            raise ExecutionFailure("codec.output_limit")
        data.extend(raw)
    data = bytes(data)
    identity = fingerprint(value)
    return EncodedProduct(data, "application/json", (identity,),
        descriptor={"encoding": "canonical_tree", "value_identity": identity},
        source_uses=getattr(value, "source_uses", ()), assessment=getattr(value, "assessment", None))


def value_decode(inputs, settings, parameters, context):
    return {'value':decode_value(inputs['representation'],context=context,
        max_materialized_bytes=parameter(parameters, settings,'max_materialized_bytes',32*1024*1024))}


def decode_value(encoded, *, context, admitted_types=None, max_materialized_bytes=32*1024*1024):
    """Restore explicitly admitted types through a bounded readable entrance."""
    from stratbox.core.materials.access import bounded_material_bytes
    data = bounded_material_bytes(encoded,context,max_bytes=max_materialized_bytes)
    try:
        tree = json.loads(data)
    except json.JSONDecodeError as error:
        raise StratboxValueError('codec.encoded_value_invalid', context={
            'failure_kind': 'json_syntax', 'position': error.pos,
            'line': error.lineno, 'column': error.colno}) from error
    except UnicodeDecodeError as error:
        raise StratboxValueError('codec.encoded_value_invalid', context={
            'failure_kind': 'text_encoding', 'position': error.start}) from error
    except RecursionError as error:
        raise StratboxValueError('codec.encoded_value_invalid', context={
            'failure_kind': 'json_nesting'}) from error
    value = restore_tree(tree,admitted_types=admitted_types)
    expected = getattr(encoded, "descriptor", {}).get("value_identity")
    if expected is not None and fingerprint(value) != expected: raise ExecutionFailure("codec.value_identity_mismatch")
    return value
