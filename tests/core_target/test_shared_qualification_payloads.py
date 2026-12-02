"""Large exact bases remain shared while logical claim proofs stay distinct."""
from collections import Counter

import pytest

from stratbox.core.storage.evidence import payloads
from stratbox.core.storage.evidence.objects import ImmutableObjects
from stratbox.shared.data.source_context import SourceCoordinate, SourceUse


def test_shared_basis_encodes_once_and_survives_cold_read_and_collection(tmp_path, monkeypatch):
    objects = ImmutableObjects(tmp_path, 'fixture')
    uses = tuple(SourceUse(SourceCoordinate('source.' + str(i))) for i in range(1000))
    shared = {'basis': uses, 'subject_identity': 'scientific-value', 'input_uses': ()}
    encodings = Counter()
    canonical = payloads.canonical_tree
    def counted(value):
        if isinstance(value, dict):
            encodings['basis' if 'basis' in value else 'specific'] += 1
        return canonical(value)
    monkeypatch.setattr(payloads, 'canonical_tree', counted)
    common = payloads.prepare_payload(shared, objects, max_value_bytes=8 * 1024**2)
    roots = tuple(payloads.prepare_payload({'rule': 'representation', 'scope': str(i)}, objects,
        shared_ref=common, max_value_bytes=8 * 1024**2) for i in range(50))
    assert len(set(roots)) == 50
    assert encodings['basis'] == 1
    protected = {ref.digest for ref in objects.closure(roots)}
    assert common.digest in protected
    objects.collect(protected, limit=10000)
    cold = ImmutableObjects(tmp_path, 'fixture')
    for i in (0, 49):
        assert payloads.read_payload(roots[i], cold, max_bytes=8 * 1024**2) == {
            **shared, 'rule': 'representation', 'scope': str(i)}
    assert set(payloads.payload_dependencies(roots[0], cold)) == set()


def test_shared_payload_collision_and_aggregate_quota_are_refused():
    objects = ImmutableObjects(None, 'fixture')
    common = payloads.prepare_payload({'basis': 'exact'}, objects, max_value_bytes=10000)
    collision = payloads.prepare_payload({'basis': 'another'}, objects,
        shared_ref=common, max_value_bytes=10000)
    with pytest.raises(ValueError, match='evidence.object_corrupt'):
        payloads.read_payload(collision, objects, max_bytes=10000)
    with pytest.raises(ValueError, match='evidence.object_limit'):
        payloads.prepare_payload({'scope': 'one'}, objects, shared_ref=common, max_value_bytes=50)


def test_lost_shared_basis_is_never_reconstructed_from_another_claim():
    objects = ImmutableObjects(None, 'fixture')
    common = payloads.prepare_payload({'basis': 'exact'}, objects, max_value_bytes=10000)
    root = payloads.prepare_payload({'scope': 'one'}, objects, shared_ref=common, max_value_bytes=10000)
    objects._memory.pop(common.digest)
    with pytest.raises(ValueError, match='evidence.object_missing'):
        payloads.read_payload(root, objects, max_bytes=10000)


def test_dependency_scan_bounds_shared_descriptor_dag_without_expanding_paths(monkeypatch):
    objects = ImmutableObjects(None, 'fixture')
    root = payloads.prepare_payload({'basis': 'exact'}, objects, max_value_bytes=10000)
    size = payloads.decoded_size(root, objects)
    # Each descriptor is small; its two branches point to the same previous
    # exact body. Expanding logical paths would require over 2**33 visits.
    for _ in range(33):
        size *= 2
        root = objects.put('value.manifest', {'encoding': 'disjoint-mapping/1',
            'size': size, 'common': root, 'specific': root})
    reads = []
    get = objects.get
    def counted(*args, **kwargs):
        reads.append(args[0])
        assert len(reads) <= 100
        return get(*args, **kwargs)
    monkeypatch.setattr(objects, 'get', counted)
    with pytest.raises(ValueError, match='evidence.object_limit'):
        tuple(payloads.payload_dependencies(root, objects))
    assert len(reads) <= 100


def test_dependency_scan_refuses_false_additive_size():
    objects = ImmutableObjects(None, 'fixture')
    common = payloads.prepare_payload({'basis': 'exact'}, objects, max_value_bytes=10000)
    specific = payloads.prepare_payload({'scope': 'one'}, objects, max_value_bytes=10000)
    root = objects.put('value.manifest', {'encoding': 'disjoint-mapping/1',
        'size': 1, 'common': common, 'specific': specific})
    with pytest.raises(ValueError, match='evidence.object_corrupt'):
        tuple(payloads.payload_dependencies(root, objects))
