"""Indexed proof traversal charges logical positions and keeps bounded state."""
from collections import Counter

import pytest

from stratbox.core.storage.evidence.objects import ImmutableObjects
from stratbox.core.storage.evidence.proofs import IndexedProofReader


def manifest(objects, count, chunks, depth=0):
    return objects.put('proof.sequence', {'count': count, 'depth': depth, 'chunks': tuple(chunks)})


def counted(objects, monkeypatch):
    calls = Counter()
    get = objects.get
    def wrapped(ref, **options):
        calls[ref] += 1
        return get(ref, **options)
    monkeypatch.setattr(objects, 'get', wrapped)
    return calls


def test_sequential_items_read_a_leaf_once_but_repeated_leaf_positions_still_charge(monkeypatch):
    objects = ImmutableObjects(None, 'fixture')
    leaf = objects.put('proof.value', tuple(range(128)))
    root = manifest(objects, 256, (leaf, leaf))
    calls = counted(objects, monkeypatch)
    maximum = root.size + 2 * leaf.size
    reader = IndexedProofReader(root, objects, max_bytes=maximum)
    assert tuple(reader.item(i) for i in range(256)) == tuple(range(128)) * 2
    assert calls[root] == 1 and calls[leaf] == 2
    assert reader.remaining == 0
    assert len(reader.prefixes) == 1 and reader.leaf[0] == (1,)


def test_repeated_shared_leaves_cannot_amplify_the_logical_byte_allowance():
    objects = ImmutableObjects(None, 'fixture')
    leaf = objects.put('proof.value', tuple(range(128)))
    root = manifest(objects, 384, (leaf, leaf, leaf))
    reader = IndexedProofReader(root, objects, max_bytes=root.size + 2 * leaf.size)
    assert reader.item(0) == reader.item(128) == 0
    with pytest.raises(ValueError, match='evidence.object_limit'):
        reader.item(256)


@pytest.mark.parametrize('bad_tail', (False, True))
def test_last_partial_leaf_requires_its_exact_declared_length(bad_tail):
    objects = ImmutableObjects(None, 'fixture')
    full = objects.put('proof.value', tuple(range(128)))
    tail = full if bad_tail else objects.put('proof.value', (999,))
    root = manifest(objects, 129, (full, tail))
    reader = IndexedProofReader(root, objects, max_bytes=1024**2)
    assert reader.item(127) == 127
    if bad_tail:
        with pytest.raises(ValueError, match='evidence.manifest_invalid'):
            reader.item(128)
    else:
        assert reader.item(128) == 999
        with pytest.raises(ValueError, match='evidence.manifest_invalid'):
            reader.item(129)


@pytest.mark.parametrize('malformed', (False, True))
def test_prefix_state_is_bounded_and_branch_arity_is_verified(monkeypatch, malformed):
    objects = ImmutableObjects(None, 'fixture')
    full = objects.put('proof.value', tuple(range(128)))
    branch = objects.put('proof.branch', (full,) * (127 if malformed else 128))
    root = manifest(objects, 32768, (branch, branch), depth=1)
    calls = counted(objects, monkeypatch)
    reader = IndexedProofReader(root, objects, max_bytes=1024**2)
    if malformed:
        with pytest.raises(ValueError, match='evidence.manifest_invalid'):
            reader.item(0)
    else:
        assert reader.item(0) == reader.item(16384) == 0
        assert calls[root] == 1 and calls[branch] == calls[full] == 2
        assert len(reader.prefixes) == 2
        assert reader.prefixes[-1][0] == (1,)


def test_reusing_one_leaf_does_not_remove_the_independent_output_count_bound():
    objects = ImmutableObjects(None, 'fixture')
    leaf = objects.put('proof.value', (7,))
    reader = IndexedProofReader(leaf, objects, max_bytes=leaf.size, max_items=3)
    assert [reader.item(0) for _ in range(3)] == [7, 7, 7]
    with pytest.raises(ValueError, match='evidence.scan_limit'):
        reader.item(0)


@pytest.mark.parametrize('target', ('leaf', 'prefix'))
def test_active_values_recheck_owner_stamps_before_reuse(target):
    objects = ImmutableObjects(None, 'fixture')
    leaf = objects.put('proof.value', tuple(range(128)))
    root = manifest(objects, 256, (leaf, leaf))
    reader = IndexedProofReader(root, objects, max_bytes=1024**2)
    assert reader.item(0) == 0
    damaged = leaf if target == 'leaf' else root
    raw = objects._memory[damaged.digest]
    objects._memory[damaged.digest] = b'!' + raw[1:]
    with pytest.raises(ValueError, match='evidence.object_corrupt'):
        reader.item(1)


def test_a_low_budget_refuses_before_reading_any_unadmitted_leaf(monkeypatch):
    objects = ImmutableObjects(None, 'fixture')
    leaf = objects.put('proof.value', tuple(range(128)))
    root = manifest(objects, 256, (leaf, leaf))
    calls = counted(objects, monkeypatch)
    reader = IndexedProofReader(root, objects, max_bytes=root.size + leaf.size - 1)
    with pytest.raises(ValueError, match='evidence.object_limit'):
        reader.item(0)
    assert calls[root] == 1 and not calls[leaf]


def test_mutable_leaf_contents_cannot_be_retained_as_a_reusable_metadata_leaf():
    objects = ImmutableObjects(None, 'fixture')
    leaf = objects.put('proof.value', ({'mutable': 'value'},))
    reader = IndexedProofReader(leaf, objects, max_bytes=1024**2)
    with pytest.raises(ValueError, match='evidence.manifest_invalid'):
        reader.item(0)
    assert reader.leaf is None
