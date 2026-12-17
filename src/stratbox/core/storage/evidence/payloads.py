"""Bounded portable values, compressed chunks and direct external dependencies."""
from __future__ import annotations

from collections.abc import Mapping
from dataclasses import fields, is_dataclass
from hashlib import sha256
import json
import re
import zlib

from stratbox.shared.data.codecs.canonical import canonical_tree
from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.data.codecs.portable import restore_tree, validate_portable_tree
from stratbox.shared.data.codecs.registry import standard_type_registry
from stratbox.shared.data.codecs.schema import CodecError
from stratbox.shared.data.datasets.models import SnapshotRef
from stratbox.shared.data.materials.acquisition import FetchEvidence, ReadEvidence, RequestSpec
from stratbox.shared.data.materials.carriers import ImmutableMaterialRef
from stratbox.shared.data.state_evidence import ObjectRef
from stratbox.shared.errors import StratboxError, StratboxRuntimeError, StratboxValueError


_BLOCK = 65536
_ENVELOPE = 64
_DESCRIPTOR_LIMIT = 16384
_ENCODING = 'canonical-json+zlib/1'
_CODEC_ENCODING = 'catalog-codec+zlib/1'
_SHARED_ENCODING = 'disjoint-mapping/1'
_EXTERNAL = (ImmutableMaterialRef, SnapshotRef)
_FORBIDDEN = (RequestSpec, FetchEvidence, ReadEvidence)
_UNSUPPORTED = frozenset({
    'codec.session_local_value', 'codec.type_not_admitted', 'codec.invalid_admitted_type',
    'codec.mutable_type_not_admitted', 'codec.unsupported_type_schema',
    'codec.ndarray_dtype_not_admitted', 'codec.frame_cell_type_not_admitted',
    'identity.opaque_value', 'dataframe.scalar_unsupported', 'dataframe.dtype_unsupported',
    'dataframe.timezone_unsupported',
})


def _limit(value):
    if type(value) is not int or value < 1:
        raise StratboxValueError('evidence.query_invalid')
    return value


def _scan(value, maximum, *, portable_only=True):
    """Collect explicit dependencies; transport carriers remain session-local."""
    registry = standard_type_registry()
    dependencies, active, visited = {}, set(), set()
    nodes = 0

    def visit(item, depth, direct=True):
        nonlocal nodes
        nodes += 1
        if nodes > 10_000_000 or depth > 128:
            raise CodecError('codec.structure_limit')
        if item is None or type(item) in (str, int, bool, float, bytes):
            return True
        if isinstance(item, _FORBIDDEN):
            return False
        structured = isinstance(item, (Mapping, tuple, list, set, frozenset)) or (
            is_dataclass(item) and not isinstance(item, type))
        if not structured:
            return True
        marker = id(item)
        if marker in active:
            raise CodecError('codec.cyclic_value')
        if (marker, direct) in visited:
            return True
        if portable_only and is_dataclass(item) and type(item) not in registry.by_class:
            return False
        if isinstance(item, _EXTERNAL) and direct:
            dependencies.setdefault(fingerprint(item), item)
            if len(dependencies) > maximum:
                raise StratboxValueError('evidence.object_limit')
        child_direct = direct and not isinstance(item, _EXTERNAL)
        active.add(marker)
        try:
            if isinstance(item, Mapping):
                parts = (part for pair in item.items() for part in pair)
            elif isinstance(item, (tuple, list, set, frozenset)):
                parts = iter(item)
            else:
                parts = (getattr(item, field.name) for field in fields(item))
            if not all(visit(part, depth + 1, child_direct) for part in parts):
                return False
        finally:
            active.remove(marker)
        visited.add((marker, direct))
        return True

    return tuple(dependencies[key] for key in sorted(dependencies)) if visit(value, 0) else None


def _fragments(tree):
    encoder = json.JSONEncoder(sort_keys=True, separators=(',', ':'), ensure_ascii=True, allow_nan=False)
    # Combine the many punctuation and scalar tokens before compression.
    # ASCII characters occupy one byte each. Slice oversized tokens before
    # encoding to keep both the temporary buffer and each output bounded.
    buffer, size = [], 0
    for fragment in encoder.iterencode(tree):
        length = len(fragment)
        if size + length > _BLOCK:
            if buffer:
                yield ''.join(buffer).encode('ascii')
                buffer, size = [], 0
            if length > _BLOCK:
                for offset in range(0, length, _BLOCK):
                    yield fragment[offset:offset + _BLOCK].encode('ascii')
                continue
        buffer.append(fragment)
        size += length
    if buffer:
        yield ''.join(buffer).encode('ascii')


def prepare_payload(value, objects, *, max_value_bytes, shared_ref=None):
    """Store an admitted value within its decoded representation byte limit.

    Unsupported runtime values and nested transport carriers are session-only.
    Quota, integrity and structure failures propagate to the acceptance owner.
    The owner protects returned roots until its acceptance decision completes.
    """
    maximum = _limit(max_value_bytes)
    if shared_ref is not None:
        # A qualification keeps its distinct rule/scope/occurrence proof while
        # sharing the output's exact large basis. References are visible to
        # ordinary object closure, GC, recovery and canonical verification.
        if (not isinstance(value, Mapping) or not isinstance(shared_ref, ObjectRef)
                or shared_ref.kind not in {'value.canonical', 'value.manifest'}):
            raise StratboxValueError('evidence.manifest_invalid')
        common_size = decoded_size(shared_ref, objects)
        specific = prepare_payload(value, objects, max_value_bytes=maximum)
        if specific is None:
            return None
        size = common_size + decoded_size(specific, objects)
        if size > maximum:
            raise StratboxValueError('evidence.object_limit')
        return objects.put('value.manifest', {'encoding': _SHARED_ENCODING,
            'size': size, 'common': shared_ref, 'specific': specific})
    from stratbox.core.storage.evidence.value_codecs import EMPTY_PAYLOAD_CODECS
    codecs=getattr(objects,'payload_codecs',EMPTY_PAYLOAD_CODECS)
    codec=codecs.select(value)
    if codec is not None:
        dependencies=_scan(value,objects.max_objects,portable_only=False)
        if dependencies is None:
            return None
        encoded=codec.encoder(value,max_bytes=maximum)
        if type(encoded) is not bytes or not 1<=len(encoded)<=maximum:
            raise StratboxValueError('evidence.object_limit')
        require=getattr(objects,'require_payload_codec',None)
        if not callable(require):
            raise StratboxValueError('evidence.payload_codec_unavailable')
        require(codec.descriptor)
        fragments=(encoded[offset:offset+_BLOCK] for offset in range(0,len(encoded),_BLOCK))
    else:
        try:
            dependencies = _scan(value, objects.max_objects)
            if dependencies is None:
                return None
            tree = canonical_tree(value)
            validate_portable_tree(tree)
        except StratboxError as error:
            if error.code in _UNSUPPORTED:
                return None
            raise
        fragments=_fragments(tree)
    chunk_size = min(_BLOCK, objects.max_object_bytes - _ENVELOPE)
    if chunk_size < 1:
        raise StratboxValueError('evidence.object_limit')
    small, packed, chunks = (None if codec is not None else bytearray()), bytearray(), []
    compressor, digest, size = zlib.compressobj(level=1), sha256(), 0

    def put_chunk(data):
        if len(chunks) >= objects.max_objects:
            raise StratboxRuntimeError('evidence.capacity_exhausted')
        chunks.append(objects.put('value.chunk', data))

    def publish(data, *, final=False):
        packed.extend(data)
        while len(packed) >= chunk_size:
            put_chunk(bytes(packed[:chunk_size]))
            del packed[:chunk_size]
        if final and packed:
            put_chunk(bytes(packed))
            packed.clear()

    for block in fragments:
        size += len(block)
        if size > maximum:
            raise StratboxValueError('evidence.object_limit')
        digest.update(block)
        if small is not None:
            if size <= chunk_size:
                small.extend(block)
            else:
                small = None
        compressed = compressor.compress(block)
        if small is not None:
            packed.extend(compressed)
        else:
            publish(compressed)
    if small is not None:
        return objects.put('value.canonical', bytes(small))
    publish(compressor.flush(), final=True)
    fanout = max(2, min(128, (objects.max_object_bytes - 512) // 512))
    chunk_manifest = objects.manifest('value.chunks', chunks, chunk_size=fanout)
    dependency_manifest = objects.manifest('value.dependencies', dependencies, chunk_size=fanout)
    descriptor={'encoding':_ENCODING if codec is None else _CODEC_ENCODING,
        'size':size,'digest':digest.hexdigest(),'chunks':chunk_manifest,'dependencies':dependency_manifest}
    if codec is not None:
        descriptor['codec']=codec.descriptor
    return objects.put('value.manifest',descriptor)


def _descriptor(ref, objects):
    if not isinstance(ref, ObjectRef) or ref.kind != 'value.manifest':
        raise StratboxValueError('evidence.manifest_invalid')
    value = objects.get(ref, max_bytes=_DESCRIPTOR_LIMIT)
    if isinstance(value, Mapping) and value.get('encoding') == _SHARED_ENCODING:
        if (set(value) != {'encoding', 'size', 'common', 'specific'}
                or type(value['size']) is not int or value['size'] < 1
                or any(not isinstance(value[key], ObjectRef)
                    or value[key].kind not in {'value.canonical', 'value.manifest'}
                    for key in ('common', 'specific'))):
            raise StratboxValueError('evidence.manifest_invalid')
        return value
    if (not isinstance(value, Mapping)
            or set(value) not in ({'encoding','size','digest','chunks','dependencies'},
                {'encoding','size','digest','chunks','dependencies','codec'})
            or value['encoding'] != (_CODEC_ENCODING if 'codec' in value else _ENCODING)
            or type(value['size']) is not int or value['size'] < 1
            or not isinstance(value['digest'], str) or re.fullmatch('[a-f0-9]{64}', value['digest']) is None
            or not isinstance(value['chunks'], ObjectRef) or value['chunks'].kind != 'value.chunks'
            or not isinstance(value['dependencies'], ObjectRef) or value['dependencies'].kind != 'value.dependencies'):
        raise StratboxValueError('evidence.manifest_invalid')
    return value


def _restore(raw, objects, codec=None):
    try:
        if codec is None:
            from stratbox.core.storage.evidence.validation_reads import ValidationReads
            restorer=objects.restore_dataclass if isinstance(objects,ValidationReads) else None
            value=restore_tree(json.loads(raw),dataclass_restorer=restorer)
        else:
            from stratbox.core.storage.evidence.value_codecs import EMPTY_PAYLOAD_CODECS
            codecs=getattr(objects,'payload_codecs',EMPTY_PAYLOAD_CODECS)
            selected=codecs.resolve(codec)
            if codec not in getattr(objects,'payload_codec_requirements',()):
                raise StratboxValueError('evidence.payload_codec_conflict')
            value=selected.decoder(bytes(raw),max_bytes=len(raw))
            if codecs.select(value) is not selected:
                raise StratboxValueError('evidence.payload_codec_conflict')
        dependencies = _scan(value, objects.max_objects,portable_only=codec is None)
        if dependencies is None:
            raise StratboxValueError('evidence.object_corrupt')
        return value, dependencies
    except (ValueError, TypeError, KeyError, RecursionError) as error:
        raise StratboxValueError('evidence.object_corrupt') from error


def _canonical(ref, objects, maximum):
    if not isinstance(ref, ObjectRef) or ref.kind != 'value.canonical':
        raise StratboxValueError('evidence.manifest_invalid')
    raw = objects.get(ref, max_bytes=min(_BLOCK, maximum) + _ENVELOPE)
    if not isinstance(raw, bytes):
        raise StratboxValueError('evidence.object_corrupt')
    if len(raw) > min(_BLOCK, maximum):
        raise StratboxValueError('evidence.object_limit')
    return _restore(raw, objects)


def _dependencies(descriptor, objects, *, budget):
    previous = None
    for dependency in objects.members(descriptor['dependencies'], max_read_bytes=budget):
        if not isinstance(dependency, _EXTERNAL) or _scan(dependency, objects.max_objects) is None:
            raise StratboxValueError('evidence.manifest_invalid')
        identity = fingerprint(dependency)
        if previous is not None and identity <= previous:
            raise StratboxValueError('evidence.manifest_invalid')
        previous = identity
        yield dependency


def payload_dependencies(ref, objects):
    """Read direct external references without expanding a large value."""
    pending, visited, values = [(ref, 0)], set(), {}
    remaining = objects.max_bytes
    while pending:
        current, depth = pending.pop()
        if depth > 32:
            raise StratboxValueError('evidence.object_limit')
        if not isinstance(current, ObjectRef):
            raise StratboxValueError('evidence.manifest_invalid')
        if current in visited:
            continue
        if len(visited) >= objects.max_objects or current.size > remaining:
            raise StratboxValueError('evidence.object_limit')
        visited.add(current)
        remaining -= current.size
        if current.kind == 'value.canonical':
            dependencies = _canonical(current, objects, _BLOCK)[1]
        else:
            descriptor = _descriptor(current, objects)
            if descriptor['encoding'] == _SHARED_ENCODING:
                left, right = descriptor['common'], descriptor['specific']
                if decoded_size(left, objects) + decoded_size(right, objects) != descriptor['size']:
                    raise StratboxValueError('evidence.object_corrupt')
                pending.extend(((left, depth + 1), (right, depth + 1)))
                continue
            dependencies = _dependencies(descriptor, objects, budget=max(1, remaining))
        for item in dependencies:
            values[fingerprint(item)] = item
            if len(values) > objects.max_objects:
                raise StratboxValueError('evidence.object_limit')
    yield from (values[key] for key in sorted(values))


def _read_payload(ref, objects, *, max_bytes, _depth=0):
    if _depth > 32:
        raise StratboxValueError('evidence.object_limit')
    maximum = _limit(max_bytes)
    if isinstance(ref, ObjectRef) and ref.kind == 'value.canonical':
        return _canonical(ref, objects, maximum)
    descriptor = _descriptor(ref, objects)
    expected = descriptor['size']
    if expected > maximum:
        raise StratboxValueError('evidence.object_limit')
    if descriptor['encoding'] == _SHARED_ENCODING:
        common_size = decoded_size(descriptor['common'], objects)
        specific_size = decoded_size(descriptor['specific'], objects)
        if common_size + specific_size != expected:
            raise StratboxValueError('evidence.object_corrupt')
        common, left = _read_payload(descriptor['common'], objects,
            max_bytes=common_size, _depth=_depth + 1)
        specific, right = _read_payload(descriptor['specific'], objects,
            max_bytes=specific_size, _depth=_depth + 1)
        if not isinstance(common, Mapping) or not isinstance(specific, Mapping) or set(common) & set(specific):
            raise StratboxValueError('evidence.object_corrupt')
        dependencies = {fingerprint(item): item for item in (*left, *right)}
        return {**common, **specific}, tuple(dependencies[key] for key in sorted(dependencies))
    # Manifests and data chunks have separate finite allowances. Both charge
    # repeated references, so deduplication never defeats traversal bounds.
    manifest_budget = min(objects.max_bytes, 2 * expected + _BLOCK)
    packed_budget = min(objects.max_bytes, 4 * expected + _BLOCK)
    decompressor, digest, raw = zlib.decompressobj(), sha256(), bytearray()
    try:
        for chunk in objects.members(descriptor['chunks'], max_read_bytes=manifest_budget):
            if not isinstance(chunk, ObjectRef) or chunk.kind != 'value.chunk':
                raise StratboxValueError('evidence.manifest_invalid')
            if decompressor.eof:
                raise StratboxValueError('evidence.object_corrupt')
            if chunk.size > packed_budget:
                raise StratboxValueError('evidence.object_limit')
            packed_budget -= chunk.size
            pending = objects.get(chunk, max_bytes=_BLOCK + _ENVELOPE)
            if not isinstance(pending, bytes) or not 1 <= len(pending) <= _BLOCK:
                raise StratboxValueError('evidence.object_corrupt')
            while pending:
                previous = len(pending)
                remaining = expected - len(raw)
                # At the exact decoded boundary, a one-byte probe can consume
                # the zlib trailer. Any extra decoded byte is rejected before
                # it enters the retained buffer.
                block = decompressor.decompress(pending, max_length=min(_BLOCK, max(1, remaining)))
                pending = decompressor.unconsumed_tail
                if len(block) > remaining or decompressor.unused_data:
                    raise StratboxValueError('evidence.object_corrupt')
                raw.extend(block)
                digest.update(block)
                if pending and not block and len(pending) == previous:
                    raise StratboxValueError('evidence.object_corrupt')
        if (not decompressor.eof or decompressor.unused_data or decompressor.unconsumed_tail
                or len(raw) != expected or digest.hexdigest() != descriptor['digest']):
            raise StratboxValueError('evidence.object_corrupt')
    except zlib.error as error:
        raise StratboxValueError('evidence.object_corrupt') from error
    value, actual_dependencies = _restore(raw, objects,descriptor.get('codec'))
    declared = tuple(_dependencies(descriptor, objects, budget=manifest_budget))
    if tuple(map(fingerprint, actual_dependencies)) != tuple(map(fingerprint, declared)):
        raise StratboxValueError('evidence.object_corrupt')
    return value, actual_dependencies


def read_payload(ref, objects, *, max_bytes):
    """Restore one value while bounding decoded bytes and compressed traversal."""
    return _read_payload(ref, objects, max_bytes=max_bytes)[0]


def decoded_size(ref, objects):
    """Read the declared logical cost before admitting payload verification."""
    if isinstance(ref, ObjectRef) and ref.kind == 'value.canonical':
        raw = objects.get(ref, max_bytes=_BLOCK + _ENVELOPE)
        if not isinstance(raw, bytes) or not 1 <= len(raw) <= _BLOCK:
            raise StratboxValueError('evidence.object_corrupt')
        return len(raw)
    return _descriptor(ref, objects)['size']


def validate_payload(ref, objects, *, max_bytes, expected_identity=None):
    """Verify decoded content and dependencies and retain only a small summary.

    The ledger owner can charge ``decoded_size`` against its aggregate budget,
    then cache this result by the exact immutable payload reference. Each
    accepted occurrence still has to match the verified semantic identity.
    """
    maximum = _limit(max_bytes)
    size = decoded_size(ref, objects)
    if size > maximum:
        raise StratboxValueError('evidence.object_limit')
    value, dependencies = _read_payload(ref, objects, max_bytes=maximum)
    identity = fingerprint(value)
    if expected_identity is not None and identity != expected_identity:
        raise StratboxValueError('evidence.object_corrupt')
    return {'identity':identity, 'decoded_bytes':size, 'dependencies':dependencies}
