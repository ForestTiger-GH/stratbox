"""Rich proofs share immutable storage while exact use bindings stay distinct."""
from dataclasses import replace

import pytest

from stratbox.core.storage.evidence.objects import ImmutableObjects, encode
from stratbox.core.storage.evidence.proofs import expand_record, plan_record
from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.data.source_context import SourceCoordinate, SourceUse
from stratbox.shared.data.state_evidence import AcceptedUseRef


def store():
    return ImmutableObjects(None, 'proof-test', max_object_bytes=256 * 1024)


def publish(objects, planned):
    for kind, value, expected in planned:
        assert objects.put(kind, value) == expected


def uses(count):
    return tuple(SourceUse(SourceCoordinate('source.' + str(index)), 'input', 'observed')
        for index in range(count))


def test_different_occurrences_share_identical_rich_vectors_without_planning_writes():
    objects, vector = store(), uses(4000)
    first = {'accepted_value_id':'first', 'value_identity':'payload', 'source_uses':vector}
    second = {**first, 'accepted_value_id':'second'}
    compact_a, planned_a = plan_record(first, objects)
    compact_b, planned_b = plan_record(second, objects)
    assert objects.bytes_used == 0 and not objects._sizes
    assert compact_a['accepted_value_id'] != compact_b['accepted_value_id']
    assert compact_a['proof_refs']['source_uses'] == compact_b['proof_refs']['source_uses']
    assert planned_a == planned_b
    assert len(encode(compact_a)) < 1024
    assert len(encode(compact_a)) < len(encode(first)) // 100
    publish(objects, planned_a)
    before = objects.bytes_used
    publish(objects, planned_b)
    assert objects.bytes_used == before
    assert expand_record(compact_a, objects, max_bytes=sum(ref.size for _, _, ref in planned_a)) == first
    assert expand_record(compact_b, objects, max_bytes=sum(ref.size for _, _, ref in planned_b)) == second


def test_equal_fields_and_growing_vector_prefixes_share_the_same_proof_objects():
    objects, vector = store(), uses(129)
    compact, planned = plan_record({'source_uses':vector, 'trusted_source_uses':vector}, objects)
    assert compact['proof_refs']['source_uses'] == compact['proof_refs']['trusted_source_uses']
    prefix, prefix_plan = plan_record({'source_uses':vector[:128]}, objects)
    prefix_ref = prefix['proof_refs']['source_uses']
    assert prefix_ref in {ref for _, _, ref in planned}
    assert len(prefix_plan) == 1
    publish(objects, planned)
    budget = 2 * sum(ref.size for _, _, ref in planned)
    expanded = expand_record(compact, objects, max_bytes=budget)
    assert expanded == {'source_uses':vector, 'trusted_source_uses':vector}


def test_large_proof_tree_has_bounded_root_and_branch_fanout():
    objects = store()
    original = {'certificate_ids':tuple('certificate.' + str(index) for index in range(20000))}
    compact, planned = plan_record(original, objects)
    root = next(value for kind, value, _ in planned if kind == 'proof.sequence')
    assert root['depth'] == 1 and len(root['chunks']) <= 128
    assert all(len(value) <= 128 for kind, value, _ in planned if kind == 'proof.branch')
    assert len(encode(compact)) < 1024
    publish(objects, planned)
    assert expand_record(compact, objects, max_bytes=sum(ref.size for _, _, ref in planned)) == original


def test_missing_child_and_aggregate_read_budget_fail_closed():
    objects = store()
    original = {'source_uses':uses(129), 'assessment':{'status':'observed', 'notes':('a', 'b')}}
    compact, planned = plan_record(original, objects)
    for kind, value, ref in planned[1:]:
        objects.put(kind, value)
    budget = sum(ref.size for _, _, ref in planned)
    with pytest.raises(ValueError, match='evidence.object_missing'):
        expand_record(compact, objects, max_bytes=budget)
    publish(objects, planned)
    with pytest.raises(ValueError, match='evidence.object_limit'):
        expand_record(compact, objects, max_bytes=max(ref.size for _, _, ref in planned))
    with pytest.raises(ValueError, match='evidence.object_limit'):
        expand_record(compact, objects, max_bytes=budget - 1)
    assert expand_record(compact, objects, max_bytes=budget) == original


def test_repeated_shared_chunks_cannot_expand_past_the_total_budget():
    objects = store()
    leaf = objects.put('proof.value', ('certificate',) * 128)
    root = objects.put('proof.sequence', {'count':256, 'depth':0, 'chunks':(leaf, leaf)})
    compact = {'proof_refs':{'certificate_ids':root}}
    with pytest.raises(ValueError, match='evidence.object_limit'):
        expand_record(compact, objects, max_bytes=root.size + leaf.size)
    assert len(expand_record(compact, objects, max_bytes=root.size + 2 * leaf.size)['certificate_ids']) == 256


def test_dependency_storage_preserves_only_the_supplied_direct_edges():
    objects = store()
    ancestor = AcceptedUseRef('stream', 'ancestor', 'ancestor-payload')
    parent = AcceptedUseRef('stream', 'parent', 'parent-payload')
    _, parent_plan = plan_record({'accepted_value_id':'parent', 'dependency_uses':(ancestor,)}, objects)
    publish(objects, parent_plan)
    child = {'accepted_value_id':'child', 'dependency_uses':(parent,),
        'input_bindings':({'input_name':'value', 'accepted_use_ref':parent, 'value_identity':parent.value_identity},)}
    compact, planned = plan_record(child, objects)
    publish(objects, planned)
    expanded = expand_record(compact, objects, max_bytes=sum(ref.size for _, _, ref in planned))
    assert expanded == child and expanded['dependency_uses'] == (parent,)
    assert ancestor not in expanded['dependency_uses']
    assert 'proof_refs' not in expanded


def test_planning_detaches_mutable_containers_before_the_owner_publishes():
    objects = store()
    binding = {'kind':'mapping', 'members':[('key', {'kind':'literal', 'value_identity':'original'})]}
    original = {'accepted_value_id':'one', 'structural_binding':binding}
    expected = fingerprint(original)
    compact, planned = plan_record(original, objects)
    binding['members'][0][1]['value_identity'] = 'changed'
    publish(objects, planned)
    assert fingerprint(expand_record(compact, objects, max_bytes=sum(ref.size for _, _, ref in planned))) == expected


@pytest.mark.parametrize('malformation', ('count', 'depth', 'kind', 'duplicate', 'unknown'))
def test_malformed_proof_bindings_are_rejected(malformation):
    objects = store()
    leaf = objects.put('proof.value', ('certificate',))
    root = objects.put('proof.sequence', {'count':2 if malformation == 'count' else 1,
        'depth':9 if malformation == 'depth' else 0, 'chunks':(leaf,)})
    compact = {'proof_refs':{'certificate_ids':root}}
    if malformation == 'kind':
        compact['proof_refs']['certificate_ids'] = replace(root, kind='unrelated.object')
    elif malformation == 'duplicate':
        compact['certificate_ids'] = ()
    elif malformation == 'unknown':
        compact['proof_refs']['unrecognized'] = compact['proof_refs'].pop('certificate_ids')
    with pytest.raises(ValueError, match='evidence.manifest_invalid'):
        expand_record(compact, objects, max_bytes=100000)
