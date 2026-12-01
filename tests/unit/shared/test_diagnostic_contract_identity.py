"""Compact contract identities retain every declaration and safe ownership."""
from dataclasses import dataclass, field, replace
import json
import os
import subprocess
import sys

import pytest

from stratbox.actions.model.immutable import canonical, fingerprint, freeze
from stratbox.shared.data.codecs.canonical import canonical_tree
from stratbox.shared.data.codecs.identity import exact_fingerprint
from stratbox.shared.data.codecs.portable import restore_tree, validate_portable_tree
from stratbox.shared.errors import DiagnosticContract, ErrorRef


NAMES = ("direct_errors", "transitive_errors", "system_errors", "dynamic_actions")


def contract():
    return DiagnosticContract(
        direct_errors=(ErrorRef("fixture.direct_a"), ErrorRef("fixture.direct_b")),
        transitive_errors=(ErrorRef("fixture.child_a"), ErrorRef("fixture.child_b")),
        system_errors=(ErrorRef("fixture.system_a"), ErrorRef("fixture.system_b")),
        dynamic_actions=("command.fixture.a", "command.fixture.b"))


def test_authoring_order_normalizes_but_groups_and_members_stay_distinct():
    value = contract()
    reordered = DiagnosticContract(**{name: tuple(reversed(getattr(value, name))) * 2 for name in NAMES})
    assert reordered == value and reordered.fingerprint == value.fingerprint
    assert fingerprint(reordered) == fingerprint(value)
    first = ErrorRef("fixture.first")
    partitions = (DiagnosticContract(direct_errors=(first,)),
        DiagnosticContract(transitive_errors=(first,)), DiagnosticContract(system_errors=(first,)))
    assert len({item.allowed_codes for item in partitions}) == 1
    assert len({item.fingerprint for item in partitions}) == 3
    assert replace(value, dynamic_actions=("command.fixture.c",)).fingerprint != value.fingerprint


@pytest.mark.parametrize("name", NAMES)
def test_identity_reads_stored_order_each_time_without_a_cache(name):
    value = contract()
    original = value.fingerprint
    entries = getattr(value, name)
    object.__setattr__(value, name, tuple(reversed(entries)))
    assert value.fingerprint != original
    object.__setattr__(value, name, entries)
    assert value.fingerprint == original


def test_repeated_contracts_share_exact_refs_without_merging_partitions():
    contracts = tuple(DiagnosticContract(direct_errors=(ErrorRef('fixture.shared'),),
        system_errors=(ErrorRef('fixture.shared_system'),)) for _ in range(1000))
    first = contracts[0]
    assert all(value.direct_errors[0] is first.direct_errors[0] for value in contracts)
    assert all(value.system_errors[0] is first.system_errors[0] for value in contracts)
    assert len({value.fingerprint for value in contracts}) == 1
    transitive = DiagnosticContract(transitive_errors=('fixture.shared',),
        system_errors=('fixture.shared_system',))
    assert transitive.transitive_errors[0] is first.direct_errors[0]
    assert transitive.allowed_codes == first.allowed_codes
    assert transitive.fingerprint != first.fingerprint


def test_low_level_ref_mutation_does_not_poison_later_contracts():
    first = DiagnosticContract(direct_errors=('fixture.pool_mutation',))
    identity = first.fingerprint
    object.__setattr__(first.direct_errors[0], 'code', 'fixture.pool_changed')
    assert first.fingerprint != identity
    later = DiagnosticContract(direct_errors=('fixture.pool_mutation',))
    assert later.direct_errors[0].code == 'fixture.pool_mutation'
    assert later.direct_errors[0] is not first.direct_errors[0]


def test_held_reference_mutation_changes_identity_and_frame_boundaries_are_exact():
    value = contract()
    original = value.fingerprint
    object.__setattr__(value.direct_errors[0], "code", "fixture.changed")
    assert value.fingerprint != original
    assert DiagnosticContract(dynamic_actions=("ab", "c")).fingerprint != DiagnosticContract(
        dynamic_actions=("a", "bc")).fingerprint
    assert DiagnosticContract(dynamic_actions=("é",)).fingerprint != DiagnosticContract(
        dynamic_actions=("e\u0301",)).fingerprint


def test_identity_is_stable_across_process_hash_seeds():
    code = """from stratbox.shared.errors import DiagnosticContract
print(DiagnosticContract(direct_errors={'fixture.b','fixture.a'},
    dynamic_actions={'command.fixture.b','command.fixture.a'}).fingerprint)"""
    identities = [subprocess.run([sys.executable, "-c", code], check=True, capture_output=True,
        text=True, env={**os.environ, "PYTHONHASHSEED": seed}).stdout.strip() for seed in ("1", "2")]
    assert len(identities[0]) == 64 and identities[0] == identities[1]


@pytest.mark.parametrize("name", NAMES)
def test_mutable_containers_fall_back_and_receive_private_frozen_ownership(name):
    value = contract()
    original = value.fingerprint
    mutable = list(getattr(value, name))
    object.__setattr__(value, name, mutable)
    assert value.fingerprint is None
    assert "fields" in canonical(value)
    owned = freeze(value)
    assert owned is not value and owned.fingerprint == original
    mutable.clear()
    assert getattr(owned, name) and owned.fingerprint == original


def test_subclass_fields_do_not_disappear_behind_the_base_identity():
    @dataclass(frozen=True)
    class ExtendedContract(DiagnosticContract):
        metadata: dict = field(default_factory=dict)

    value = ExtendedContract(direct_errors=(ErrorRef("fixture.failure"),), metadata={"values": [1]})
    assert value.fingerprint is None
    identity = fingerprint(value)
    owned = freeze(value)
    assert owned is not value
    value.metadata["values"].append(2)
    assert fingerprint(value) != identity
    assert owned.metadata["values"] == (1,)

    @dataclass(frozen=True, slots=True)
    class ExtendedRef(ErrorRef):
        qualification: str = "first"

    reference = ExtendedRef("fixture.failure")
    value = DiagnosticContract(direct_errors=(reference,))
    assert value.fingerprint is None
    identity = fingerprint(value)
    object.__setattr__(reference, "qualification", "changed")
    assert fingerprint(value) != identity


def test_tuple_and_string_subclasses_cannot_claim_the_compact_identity():
    class ForeignTuple(tuple):
        pass

    class ForeignString(str):
        pass

    value = contract()
    object.__setattr__(value, "direct_errors", ForeignTuple(value.direct_errors))
    assert value.fingerprint is None
    value = contract()
    object.__setattr__(value.direct_errors[0], "code", ForeignString("fixture.direct_a"))
    assert value.fingerprint is None
    value = contract()
    object.__setattr__(value, "dynamic_actions", (ForeignString("command.fixture.a"),))
    assert value.fingerprint is None


def test_unknown_record_fields_disable_the_identity_shortcut(monkeypatch):
    value = contract()
    for cls in (DiagnosticContract, ErrorRef):
        with monkeypatch.context() as patch:
            patch.setattr(cls, "__dataclass_fields__", {**cls.__dataclass_fields__, "future": object()})
            assert value.fingerprint is None


def test_compact_action_identity_keeps_every_field_in_portable_values():
    value = contract()
    projected = canonical(value)
    assert projected == {"runtime_type": "stratbox.shared.errors.contracts:DiagnosticContract",
        "fingerprint": value.fingerprint}
    assert freeze(value) is value
    tree = canonical_tree(value)
    assert tree["value"]["type"] == "error.contract"
    assert set(tree["value"]["fields"]) == set(NAMES)
    assert tree["value"]["fields"]["direct_errors"]["tuple"][0]["fields"]["code"] == "fixture.direct_a"
    restored = restore_tree(validate_portable_tree(json.loads(json.dumps(tree))))
    assert type(restored) is DiagnosticContract and restored == value
    assert restored.fingerprint == value.fingerprint
    assert canonical_tree(restored) == tree
    assert exact_fingerprint(restored) == exact_fingerprint(value)
