"""Private integrity reads preserve rows, budgets, ownership and tamper checks."""
from collections import Counter
import copy
from dataclasses import replace
from types import MappingProxyType
from types import SimpleNamespace

import numpy as np
import pytest

from stratbox.core.storage.evidence.store import StateEvidenceStore
from stratbox.core.storage.evidence import payloads
from stratbox.core.storage.evidence.objects import ImmutableObjects
from stratbox.core.storage.evidence.products import _ProductBudget
from stratbox.core.storage.evidence.proofs import _immutable_size
from stratbox.core.storage.evidence.validation_reads import ValidationReads, _private_frozen
from stratbox.core.storage.evidence import validation_reads
from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.data.codecs.canonical import canonical_tree
from stratbox.shared.data.codecs.portable import restore_tree


def reader(objects, **limits):
    return ValidationReads(objects, current_cut=lambda: ('fixed', 1), **limits)


def test_owned_freeze_does_not_trust_a_caller_readonly_proxy():
    backing = {'nested': {'amount': 7}}
    proxy = MappingProxyType(backing)
    assert _immutable_size(proxy, 100000) is None
    copied, _, _ = _private_frozen(proxy, 100000)
    backing['nested']['amount'] = 99
    assert copied['nested']['amount'] == 7
    with pytest.raises(TypeError):
        copied['nested']['amount'] = 5


def test_private_object_copy_cannot_be_changed_through_the_first_returned_value(monkeypatch):
    objects = ImmutableObjects(None, 'fixture')
    root = objects.put('proof.value', {'nested': {'amount': 7}})
    calls = []
    original = objects.get
    def counted(*args, **options):
        calls.append(args[0])
        return original(*args, **options)
    monkeypatch.setattr(objects, 'get', counted)
    cached = reader(objects)
    first = cached.get(root)
    first['nested']['amount'] = 99
    assert cached.get(root)['nested']['amount'] == 7
    assert calls == [root]
    with pytest.raises(ValueError, match='evidence.object_limit'):
        cached.get(root, max_bytes=root.size-1)


@pytest.mark.parametrize('damage', ('missing', 'changed'))
def test_typed_inline_memo_rechecks_all_nested_reference_closure_stamps(damage):
    objects = ImmutableObjects(None, 'fixture')
    leaf = objects.put('proof.value', ('exact',))
    branch = objects.put('proof.branch', (leaf,))
    value = (branch,)
    root = payloads.prepare_payload(value, objects, max_value_bytes=100000)
    cached = reader(objects)
    cached.get(root)
    cached.remember_product_value(root, fingerprint(value), value)
    assert cached.product_value(root, fingerprint(value)) == value
    if damage == 'missing':
        objects._memory.pop(leaf.digest)
    else:
        raw = objects._memory[leaf.digest]
        objects._memory[leaf.digest] = b'!' + raw[1:]
    with pytest.raises(ValueError, match='evidence.object_(missing|corrupt)'):
        cached.product_value(root, fingerprint(value))


def test_scientific_mutable_buffers_receive_no_owned_value_memo():
    objects = ImmutableObjects(None, 'fixture')
    value = np.arange(8)
    root = payloads.prepare_payload(value, objects, max_value_bytes=100000)
    cached = reader(objects)
    cached.get(root)
    cached.remember_product_value(root, fingerprint(value), value)
    assert cached.missing(cached.product_value(root, fingerprint(value)))


def test_unreadable_opaque_reference_only_disables_typed_memo(product_fixture):
    with StateEvidenceStore.memory() as journal:
        value = product_fixture.edition(journal, 'edition').value.manifest
        foreign = ImmutableObjects(None, 'foreign').put('proof.value', ('opaque',))
        use = replace(value.basis.uses[0], proof_ref=foreign)
        value = replace(value, basis=replace(value.basis, uses=(use,)))
        tree = canonical_tree(value)
        cached = reader(journal._backend.objects)
        assert restore_tree(tree, dataclass_restorer=cached.restore_dataclass) == value
        assert not any(key[0] == 'metadata' and key[2].cls is type(value) for key in cached.entries)
        root = payloads.prepare_payload((foreign,), journal._backend.objects, max_value_bytes=100000)
        cached.get(root)
        cached.remember_product_value(root, fingerprint((foreign,)), (foreign,))
        assert cached.missing(cached.product_value(root, fingerprint((foreign,))))


def test_validation_cache_is_bounded_and_cannot_cross_its_locked_cut():
    objects = ImmutableObjects(None, 'fixture')
    cut = [1]
    cached = ValidationReads(objects, current_cut=lambda: tuple(cut), max_entries=2, max_bytes=20000)
    roots = [objects.put('proof.value', {'ordinal': i}) for i in range(10)]
    for root in roots:
        cached.get(root)
        assert len(cached.entries) <= 2 and cached.bytes <= 20000
    cut[0] = 2
    with pytest.raises(ValueError, match='evidence.ledger_corrupt'):
        cached.get(roots[-1])


def test_value_memo_retains_every_logical_budget_and_active_accepted_row(product_fixture, monkeypatch):
    with StateEvidenceStore.memory() as journal:
        edition = product_fixture.edition(journal, 'edition')
        reference = edition.value.candidate
        objects = journal._backend.objects
        cached = ValidationReads(objects, current_cut=lambda: journal.evidence.knowledge_cut())
        reads = Counter()
        original = payloads.read_payload
        def counted(ref, *args, **options):
            reads[ref] += 1
            return original(ref, *args, **options)
        monkeypatch.setattr(payloads, 'read_payload', counted)
        with journal._backend._lock:
            journal._backend.objects = cached
            try:
                first, second = _ProductBudget(1024**2), _ProductBudget(1024**2)
                a, _ = journal._backend._product_value(reference, first)
                b, _ = journal._backend._product_value(reference, second)
                assert a == b and first.used == second.used and first.scanned == second.scanned == 1
                assert sum(reads.values()) == 1
                journal._backend._db.execute('UPDATE accepted_uses SET retired=1 WHERE accepted_id=?',
                    (reference.accepted_value_id,))
                with pytest.raises(ValueError, match='evidence.accepted_use_missing'):
                    journal._backend._product_value(reference, _ProductBudget(1024**2))
            finally:
                journal._backend.objects = objects


def test_integrity_uses_one_horizon_check_per_slot_instead_of_one_per_reference(product_fixture, monkeypatch):
    with StateEvidenceStore.memory() as journal:
        for i in range(3):
            edition = product_fixture.edition(journal, 'edition.'+str(i))
            journal.products.commit_product_transition(product_fixture.transition(journal, edition, 'publish.'+str(i),
                operation='publish' if i == 0 else 'replace'))
        count = []
        original = journal._backend._product_horizon
        def counted():
            count.append(1)
            return original()
        monkeypatch.setattr(journal._backend, '_product_horizon', counted)
        original_objects = journal._backend.objects
        journal.validate_integrity()
        assert journal._backend.objects is original_objects
        assert len(count) <= 2


def test_exact_manifest_subtree_reuse_keeps_constructor_and_grammar_boundaries(product_fixture):
    with StateEvidenceStore.memory() as journal:
        value = product_fixture.edition(journal, 'edition').value.manifest
        tree = canonical_tree(value)
        cached = reader(journal._backend.objects)
        first = restore_tree(tree, dataclass_restorer=cached.restore_dataclass)
        keys = [key for key in cached.entries if key[0] == 'metadata']
        assert keys
        second = restore_tree(tree, dataclass_restorer=cached.restore_dataclass)
        assert first == second and fingerprint(first) == fingerprint(second)
        assert first is not second
        third = restore_tree(tree, dataclass_restorer=cached.restore_dataclass)
        assert third is second
        changed = copy.deepcopy(tree)
        changed['value']['fields']['requirements']['fields']['policy']['fields']['allow_empty'] = 1
        with pytest.raises(ValueError, match='product.contract_invalid'):
            restore_tree(changed, dataclass_restorer=cached.restore_dataclass)
        with pytest.raises(ValueError, match='codec.structure_limit'):
            restore_tree(tree, max_nodes=2, dataclass_restorer=cached.restore_dataclass)


def test_manifest_memo_cannot_cross_its_validation_cut(product_fixture):
    with StateEvidenceStore.memory() as journal:
        value = product_fixture.edition(journal, 'edition').value.manifest
        tree = canonical_tree(value)
        cut = [1]
        cached = ValidationReads(journal._backend.objects, current_cut=lambda: tuple(cut))
        restore_tree(tree, dataclass_restorer=cached.restore_dataclass)
        cut[0] = 2
        with pytest.raises(ValueError, match='evidence.ledger_corrupt'):
            restore_tree(tree, dataclass_restorer=cached.restore_dataclass)


def test_private_copy_refuses_oversized_containers_before_touching_children():
    class Bomb:
        def __sizeof__(self):
            raise AssertionError('An unadmitted child was inspected.')
    assert _private_frozen((Bomb(),)*128, 128) is None
    assert _private_frozen((Bomb(),)*100001, 4*1024**2) is None


@pytest.mark.parametrize('node', ({'text': '\U0001f600'*1000}, {'integer': 1 << 100000}))
def test_metadata_key_admission_bounds_unicode_and_large_int_before_serialization(product_fixture, monkeypatch, node):
    with StateEvidenceStore.memory() as journal:
        value = product_fixture.edition(journal, 'edition').value.manifest
        def forbidden(*args, **options):
            raise AssertionError('An oversized memo key was serialized.')
        monkeypatch.setattr(validation_reads, 'json', SimpleNamespace(dumps=forbidden))
        from stratbox.shared.data.codecs.registry import standard_type_registry
        descriptor = standard_type_registry().by_class[type(value)]
        cached = reader(journal._backend.objects, max_bytes=8000)
        assert cached.restore_dataclass(descriptor, node, lambda: value, registry_identity=(descriptor,)) is value


def test_integrity_asserts_cut_after_the_last_read_and_restores_the_original_owner(monkeypatch):
    with StateEvidenceStore.memory() as journal:
        original = journal._backend.objects
        def late_change():
            journal._backend._generation += 1
            return {'would_have_passed': True}
        monkeypatch.setattr(journal._backend, '_validate_integrity', late_change)
        with pytest.raises(ValueError, match='evidence.ledger_corrupt'):
            journal.validate_integrity()
        assert journal._backend.objects is original
