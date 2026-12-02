"""Owned construction reuse keeps exact values, grammar and registry boundaries."""
from copy import deepcopy
from dataclasses import dataclass
import json

import pytest

from stratbox.shared.data.codecs.canonical import canonical_tree
from stratbox.shared.data.codecs.portable import restore_tree
from stratbox.shared.data.codecs.schema import CodecError


@dataclass(frozen=True, slots=True)
class Leaf:
    __semantic_type_id__ = 'test.construction_leaf'
    value: object


@dataclass(frozen=True, slots=True)
class OtherLeaf:
    __semantic_type_id__ = 'test.construction_leaf'
    value: object


@dataclass(frozen=True, slots=True)
class Parent:
    __semantic_type_id__ = 'test.construction_parent'
    leaf: object


class OwnedConstruction:
    """Test context stores only its own successful constructions and copies."""
    def __init__(self):
        self.values = {}
        self.constructed = []

    def __call__(self, descriptor, node, build, *, registry_identity):
        key = (registry_identity, descriptor,
            json.dumps(node, sort_keys=True, ensure_ascii=False, separators=(',', ':')))
        if key not in self.values:
            value = build()
            self.values[key] = deepcopy(value)
            self.constructed.append(descriptor.cls)
        return deepcopy(self.values[key])


def restored(value, context, **options):
    return restore_tree(canonical_tree(value), admitted_types={Leaf.__semantic_type_id__: Leaf},
        dataclass_restorer=context, **options)


def test_owned_reuse_distinguishes_bool_and_int_and_raw_tree_mutation():
    context = OwnedConstruction()
    assert restored(Leaf(True), context) == Leaf(True)
    integer = restored(Leaf(1), context)
    assert type(integer.value) is int
    assert context.constructed == [Leaf, Leaf]
    tree = canonical_tree(Leaf(1))
    tree['value']['fields']['value'] = 2
    assert restore_tree(tree, admitted_types={Leaf.__semantic_type_id__: Leaf},
        dataclass_restorer=context) == Leaf(2)
    assert len(context.constructed) == 3


def test_repeated_values_use_owned_copies_and_default_path_is_unchanged():
    context = OwnedConstruction()
    first = restored(Leaf(7), context)
    object.__setattr__(first, 'value', 99)
    second = restored(Leaf(7), context)
    assert second == Leaf(7) and second is not first
    assert context.constructed == [Leaf]
    assert restore_tree(canonical_tree(Leaf(7)),
        admitted_types={Leaf.__semantic_type_id__: Leaf}) == second


@pytest.mark.parametrize('damage', ('field', 'type', 'schema', 'nested_schema'))
def test_full_grammar_rejects_damage_before_any_cached_construction(damage):
    context = OwnedConstruction()
    admitted = {Leaf.__semantic_type_id__: Leaf, Parent.__semantic_type_id__: Parent}
    tree = canonical_tree(Parent(Leaf(7)))
    restore_tree(tree, admitted_types=admitted, dataclass_restorer=context)
    calls = len(context.constructed)
    broken = deepcopy(tree)
    node = broken['value']
    if damage == 'field':
        node['fields']['extra'] = 1
    elif damage == 'type':
        node['type'] = 'test.unknown_construction'
    elif damage == 'schema':
        node['schema'] = True
    else:
        node['fields']['leaf']['schema'] = 999
    with pytest.raises(CodecError):
        restore_tree(broken, admitted_types=admitted, dataclass_restorer=context)
    assert len(context.constructed) == calls


@pytest.mark.parametrize('limits', ({'max_nodes': 1}, {'max_depth': 1}))
def test_cached_subtree_cannot_bypass_low_structure_limits(limits):
    context = OwnedConstruction()
    admitted = {Leaf.__semantic_type_id__: Leaf, Parent.__semantic_type_id__: Parent}
    tree = canonical_tree(Parent(Leaf(7)))
    restore_tree(tree, admitted_types=admitted, dataclass_restorer=context)
    calls = len(context.constructed)
    with pytest.raises(CodecError, match='codec.structure_limit'):
        restore_tree(tree, admitted_types=admitted, dataclass_restorer=context, **limits)
    assert len(context.constructed) == calls


def test_reuse_identity_includes_nested_registry_constructor_bindings():
    context = OwnedConstruction()
    tree = canonical_tree(Parent(Leaf(7)))
    first = restore_tree(tree, admitted_types={Leaf.__semantic_type_id__: Leaf,
        Parent.__semantic_type_id__: Parent}, dataclass_restorer=context)
    second = restore_tree(tree, admitted_types={OtherLeaf.__semantic_type_id__: OtherLeaf,
        Parent.__semantic_type_id__: Parent}, dataclass_restorer=context)
    assert type(first.leaf) is Leaf and type(second.leaf) is OtherLeaf
    assert context.constructed == [Leaf, Parent, OtherLeaf, Parent]


def test_trusted_restorer_must_return_the_exact_resolved_type():
    def wrong_type(descriptor, node, build, *, registry_identity):
        return OtherLeaf(7)
    with pytest.raises(CodecError, match='codec.type_mismatch'):
        restored(Leaf(7), wrong_type)


def test_constructor_failure_is_preserved_and_never_admitted_for_reuse():
    @dataclass(frozen=True, slots=True)
    class Checked:
        __semantic_type_id__ = 'test.construction_checked'
        value: int

        def __post_init__(self):
            if self.value < 0:
                raise CodecError('codec.fixture_rejected')

    tree = canonical_tree(Checked(1))
    tree['value']['fields']['value'] = -1
    context = OwnedConstruction()
    for restorer in (None, context, context):
        with pytest.raises(CodecError, match='codec.fixture_rejected'):
            restore_tree(tree, admitted_types={Checked.__semantic_type_id__: Checked},
                dataclass_restorer=restorer)
    assert not context.values and not context.constructed
