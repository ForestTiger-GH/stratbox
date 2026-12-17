"""Portable payloads have independent logical and physical object limits."""
from dataclasses import dataclass
from datetime import datetime, timezone
from hashlib import sha256
import json
from random import Random
import zlib

import pytest

from stratbox.core.storage.evidence.objects import ImmutableObjects
from stratbox.core.storage.evidence.payloads import (
    prepare_payload, read_payload, payload_dependencies, decoded_size, validate_payload)
from stratbox.shared.data.codecs.canonical import canonical_tree
from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.data.datasets.models import SnapshotRef
from stratbox.shared.data.materials.acquisition import RequestSpec, FetchEvidence, ReadEvidence
from stratbox.shared.data.materials.carriers import ImmutableMaterialRef
from stratbox.shared.identity import ByteIdentity


def store(**options):
    return ImmutableObjects(None, 'payload-test', max_object_bytes=65536 + 64, **options)


def canonical(value):
    return json.dumps(canonical_tree(value), sort_keys=True, separators=(',', ':'), ensure_ascii=True).encode()


def test_payload_larger_than_object_capacity_is_streamed_compressed_and_shared():
    objects = store()
    value = {'data':Random(16).randbytes(250000), 'label':'exact result \u2603'}
    expected = canonical(value)
    ref = prepare_payload(value, objects, max_value_bytes=len(expected))
    assert ref.kind == 'value.manifest'
    descriptor = objects.get(ref)
    assert descriptor['encoding'] == 'canonical-json+zlib/1'
    assert descriptor['size'] == len(expected) > objects.max_object_bytes
    assert descriptor['digest'] == sha256(expected).hexdigest()
    chunks = tuple(objects.members(descriptor['chunks']))
    assert len(chunks) > 1
    assert all(chunk.kind == 'value.chunk' and len(objects.get(chunk)) <= 65536 for chunk in chunks)
    assert max(objects._sizes.values()) <= objects.max_object_bytes
    assert zlib.decompress(b''.join(objects.get(chunk) for chunk in chunks)) == expected
    assert read_payload(ref, objects, max_bytes=len(expected)) == value
    before = objects.bytes_used
    assert prepare_payload(value, objects, max_value_bytes=len(expected)) == ref
    assert objects.bytes_used == before


def test_small_values_use_raw_canonical_bytes_and_the_exact_logical_limit():
    objects, value = store(), ('small', 1, {'pi':3.14159})
    expected = canonical(value)
    ref = prepare_payload(value, objects, max_value_bytes=len(expected))
    assert ref.kind == 'value.canonical'
    assert objects.get(ref) == expected
    assert read_payload(ref, objects, max_bytes=len(expected)) == value
    with pytest.raises(ValueError, match='evidence.object_limit'):
        read_payload(ref, objects, max_bytes=len(expected) - 1)
    with pytest.raises(ValueError, match='evidence.object_limit'):
        prepare_payload(value, objects, max_value_bytes=len(expected) - 1)


def test_decoded_limit_is_checked_before_large_payload_chunks_are_read(monkeypatch):
    objects, value = store(), 'value' * 30000
    size = len(canonical(value))
    ref = prepare_payload(value, objects, max_value_bytes=size)
    observed, get = [], objects.get
    def tracked(candidate, **limits):
        observed.append(candidate.kind)
        return get(candidate, **limits)
    monkeypatch.setattr(objects, 'get', tracked)
    with pytest.raises(ValueError, match='evidence.object_limit'):
        read_payload(ref, objects, max_bytes=size - 1)
    assert observed == ['value.manifest']


@pytest.mark.parametrize('problem', ('truncated', 'trailing', 'concatenated', 'size', 'digest'))
def test_compressed_streams_require_exact_size_digest_and_terminal_boundary(problem):
    objects, value = store(), 'repeated body' * 10000
    size = len(canonical(value))
    ref = prepare_payload(value, objects, max_value_bytes=size)
    descriptor = dict(objects.get(ref))
    packed = b''.join(objects.get(chunk) for chunk in objects.members(descriptor['chunks']))
    if problem == 'truncated':
        packed = packed[:-1]
    elif problem == 'trailing':
        packed += b'after-stream'
    elif problem == 'concatenated':
        packed += zlib.compress(b'another stream')
    elif problem == 'size':
        descriptor['size'] -= 1
    else:
        descriptor['digest'] = '0' * 64
    changed = objects.put('value.chunk', packed)
    descriptor['chunks'] = objects.manifest('value.chunks', (changed,))
    changed = objects.put('value.manifest', descriptor)
    with pytest.raises(ValueError, match='evidence.object_corrupt'):
        read_payload(changed, objects, max_bytes=size)


def test_direct_external_dependencies_roundtrip_without_loading_large_payload(monkeypatch):
    objects = store()
    ancestor = ImmutableMaterialRef('older', ByteIdentity.of(b'old'), provider_scope='files')
    material = ImmutableMaterialRef('material', ByteIdentity.of(b'body'),
        provider_scope='files', lineage=(ancestor,))
    snapshot = SnapshotRef('snapshot', 'datasets', 'value-identity', 'dataset-scope')
    value = {'data':b'x' * 100000, 'refs':(material, snapshot, material)}
    size = len(canonical(value))
    ref = prepare_payload(value, objects, max_value_bytes=size)
    expected = tuple(sorted((material, snapshot), key=fingerprint))
    get = objects.get
    def without_payload(candidate, **limits):
        assert candidate.kind != 'value.chunk'
        return get(candidate, **limits)
    with monkeypatch.context() as change:
        change.setattr(objects, 'get', without_payload)
        assert tuple(payload_dependencies(ref, objects)) == expected
    assert read_payload(ref, objects, max_bytes=size) == value
    assert ancestor not in tuple(payload_dependencies(ref, objects))
    small = prepare_payload(snapshot, objects, max_value_bytes=65536)
    assert small.kind == 'value.canonical'
    assert tuple(payload_dependencies(small, objects)) == (snapshot,)
    descriptor = dict(objects.get(ref))
    descriptor['dependencies'] = objects.manifest('value.dependencies', ())
    changed = objects.put('value.manifest', descriptor)
    with pytest.raises(ValueError, match='evidence.object_corrupt'):
        read_payload(changed, objects, max_bytes=size)
    with pytest.raises(ValueError, match='evidence.object_corrupt'):
        validate_payload(changed, objects, max_bytes=size)


@pytest.mark.parametrize('large', (False, True))
def test_validation_summary_proves_payload_identity_and_exact_logical_cost(large):
    objects = store()
    material = ImmutableMaterialRef('material', ByteIdentity.of(b'body'), provider_scope='files')
    value = {'reference':material, 'data':b'x' * (100000 if large else 10)}
    size = len(canonical(value))
    ref = prepare_payload(value, objects, max_value_bytes=size)
    assert decoded_size(ref, objects) == size
    assert validate_payload(ref, objects, max_bytes=size, expected_identity=fingerprint(value)) == {
        'identity':fingerprint(value), 'decoded_bytes':size, 'dependencies':(material,)}
    with pytest.raises(ValueError, match='evidence.object_corrupt'):
        validate_payload(ref, objects, max_bytes=size, expected_identity='different-value')
    with pytest.raises(ValueError, match='evidence.object_limit'):
        validate_payload(ref, objects, max_bytes=size - 1)


@pytest.mark.parametrize('carrier', (
    RequestSpec('https://fixture.invalid/private', headers={'Authorization':'private'}),
    FetchEvidence('request', datetime(2026, 1, 1, tzinfo=timezone.utc), 200, ByteIdentity.of(b'body')),
    ReadEvidence('file', ByteIdentity.of(b'body'), datetime(2026, 1, 1, tzinfo=timezone.utc), 'files'),
))
def test_transport_carriers_nested_anywhere_remain_session_only(carrier):
    objects = store()
    assert prepare_payload({'nested':({'value':carrier},)}, objects, max_value_bytes=1000000) is None
    assert not objects._sizes
    forged = objects.put('value.canonical', canonical(carrier))
    with pytest.raises(ValueError, match='evidence.object_corrupt'):
        read_payload(forged, objects, max_bytes=65536)


def test_unsupported_dataframe_cells_and_unregistered_runtime_types_are_session_only():
    import pandas as pd
    objects = store()
    frame = pd.DataFrame({'cell':[[1, 2], {'nested':'value'}]})
    assert prepare_payload(frame, objects, max_value_bytes=1000000) is None
    @dataclass(frozen=True)
    class RuntimeValue:
        value: int
    assert prepare_payload({'nested':RuntimeValue(1)}, objects, max_value_bytes=1000000) is None
    assert not objects._sizes


def test_structural_and_storage_failures_are_not_silently_session_only():
    objects = store()
    cycle = []
    cycle.append(cycle)
    with pytest.raises(ValueError, match='codec.cyclic_value'):
        prepare_payload(cycle, objects, max_value_bytes=1000000)
    with pytest.raises(ValueError, match='evidence.object_limit'):
        prepare_payload('logical bytes', objects, max_value_bytes=1)


def test_empty_deflate_blocks_are_charged_even_when_they_produce_no_decoded_bytes():
    objects = store()
    compressor = zlib.compressobj(level=1)
    header = compressor.compress(b'') + compressor.flush(zlib.Z_SYNC_FLUSH)
    empty_block = b'\x00\x00\x00\xff\xff'
    first = objects.put('value.chunk', header)
    repeated = objects.put('value.chunk', empty_block * 1000)
    chunks = objects.manifest('value.chunks', (first, *((repeated,) * 40)))
    descriptor = objects.put('value.manifest', {'encoding':'canonical-json+zlib/1',
        'size':1, 'digest':sha256(b'0').hexdigest(), 'chunks':chunks,
        'dependencies':objects.manifest('value.dependencies', ())})
    with pytest.raises(ValueError, match='evidence.object_limit'):
        read_payload(descriptor, objects, max_bytes=1)


def test_fragment_batches_bound_long_strings_and_preserve_every_canonical_byte():
    from stratbox.core.storage.evidence.payloads import _BLOCK, _fragments
    value = (tuple(("№", i, False, None) for i in range(5000)), "я" * _BLOCK)
    expected = canonical(value)
    blocks = tuple(_fragments(canonical_tree(value)))
    assert b"".join(blocks) == expected
    assert all(0 < len(block) <= _BLOCK for block in blocks)
    assert len(blocks) <= len(expected) // _BLOCK + 4
