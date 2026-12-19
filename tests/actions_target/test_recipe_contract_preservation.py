"""Recipe shape changes retain the author's source and acceptance promises."""
from dataclasses import replace

import pytest

from stratbox.actions.catalog.assembly import catalog_snapshot
from stratbox.actions.catalog.definitions import ActionCatalog
from stratbox.actions.catalog.domains import DomainCatalog
from stratbox.actions.model import (
    AcceptanceContract, Call, CommandDefinition, GraphBody, InputRef, MethodRef,
    MapCall, OperationDefinition, OutputRef, PortContract, RepeatUntil, SemanticPredicate,
    SourceRequirement,
)
from stratbox.actions.model.binding import CarrierOutputPolicy, SourceBindingPolicy
from stratbox.actions.preparation.compilation import prepare
from stratbox.actions.preparation.recipes import resolve_recipe
from stratbox.shared.data.materials.carriers import ImmutableMaterialRef, Material
from stratbox.shared.errors import StratboxValueError


def definition(**changes):
    source = SourceRequirement(frozenset({"publisher.a"}))
    port = PortContract("material", (Material, ImmutableMaterialRef), source=source)
    value = OperationDefinition(
        "operation.test.recipe_contract",
        inputs={"value": port}, outputs={"value": port},
        body=GraphBody((), {"value": InputRef("value")}),
        recipe=MethodRef("stratbox.actions.operations.external.source._recipe:source"),
    )
    return replace(value, **changes)


def recipe(monkeypatch, declared, transform):
    original = MethodRef.resolve
    def resolve(reference):
        if reference == declared.recipe:
            return lambda current, *_: transform(current)
        return original(reference)
    monkeypatch.setattr(MethodRef, "resolve", resolve)
    return ActionCatalog({declared.id: declared})


def test_recipe_cannot_accept_a_foreign_source_by_erasing_input_and_output_contracts(monkeypatch):
    declared = definition()
    def weaken(current):
        return replace(current,
            inputs={"value": PortContract("material", object, required=False)},
            outputs={"value": PortContract("material", object)})
    catalog = recipe(monkeypatch, declared, weaken)
    snapshot = catalog_snapshot(actions=catalog, domains=DomainCatalog({}))
    with pytest.raises(ValueError, match="source|port"):
        prepare(declared.id, inputs={"value": Material(b"foreign", source_id="publisher.b")},
                snapshot=snapshot, build_identity="fixture-build")


def test_recipe_preserves_authored_requiredness_qualifications_and_predicates(monkeypatch):
    predicate = SemanticPredicate("data", "nonempty")
    declared = definition()
    protected = replace(declared.inputs["value"], role="evidence", predicates=(predicate,),
                        qualifications=frozenset({"reviewed"}), expected_coverage=frozenset({"coverage.complete"}))
    declared = replace(declared, inputs={"value": protected}, outputs={"value": protected})
    catalog = recipe(monkeypatch, declared, lambda current: replace(current,
        inputs={"value": PortContract("material", Material, required=False)},
        outputs={"value": PortContract("material", Material)}))
    resolved = resolve_recipe(declared, {}, {}, None, catalog)
    for port in (resolved.inputs["value"], resolved.outputs["value"]):
        assert port.required and port.role == "evidence"
        assert port.source == protected.source
        assert predicate in port.predicates
        assert port.qualifications >= protected.qualifications
        assert port.expected_coverage >= protected.expected_coverage


def test_recipe_can_narrow_representation_without_removing_source_restrictions(monkeypatch):
    declared = definition()
    catalog = recipe(monkeypatch, declared, lambda current: replace(current,
        inputs={"value": replace(current.inputs["value"], value_type=Material)},
        outputs={"value": replace(current.outputs["value"], value_type=Material)}))
    resolved = resolve_recipe(declared, {}, {}, None, catalog)
    assert resolved.inputs["value"].value_type is Material
    assert resolved.outputs["value"].value_type is Material
    assert resolved.inputs["value"].source == declared.inputs["value"].source
    assert resolved.outputs["value"].source == declared.outputs["value"].source


def test_recipe_cannot_replace_a_source_requirement_with_an_incompatible_source(monkeypatch):
    declared = definition()
    incompatible = SourceRequirement(frozenset({"publisher.b"}))
    catalog = recipe(monkeypatch, declared, lambda current: replace(current,
        outputs={"value": replace(current.outputs["value"], source=incompatible)}))
    with pytest.raises(ValueError, match="source|port"):
        resolve_recipe(declared, {}, {}, None, catalog)


def test_recipe_retains_action_acceptance_and_owned_binding_stage_policies(monkeypatch):
    acceptance = AcceptanceContract(coherent_outputs=("value",),
        predicates=(SemanticPredicate("value.data", "nonempty"),), partial_allowed=False)
    declared = definition(acceptance=acceptance,
        source_binding=SourceBindingPolicy(identified_inputs=("value",), identified_outputs=("value",)),
        carrier_output=CarrierOutputPolicy("value", buffered_value_types=(Material,)),
        action_stage="decode", data_stages={"value": "physical"})
    catalog = recipe(monkeypatch, declared, lambda current: replace(current,
        acceptance=AcceptanceContract(partial_allowed=True), source_binding=SourceBindingPolicy(),
        carrier_output=None, action_stage=None, data_stages={}))
    resolved = resolve_recipe(declared, {}, {}, None, catalog)
    assert resolved.acceptance == declared.acceptance
    assert resolved.source_binding == declared.source_binding
    assert resolved.carrier_output == declared.carrier_output
    assert resolved.action_stage == declared.action_stage
    assert resolved.data_stages == declared.data_stages
    with pytest.raises(ValueError, match="acceptance.predicate"):
        resolved.acceptance.validate({"value": Material(b"")})


def test_recipe_cannot_add_an_entrance_that_cuts_a_required_check(monkeypatch):
    port = PortContract("integer", int)
    check = CommandDefinition("command.test.recipe_check", inputs={"value": port}, outputs={"value": port},
        method=MethodRef("stratbox.core.commands.serialization:value_encode"))
    declared = definition(inputs={"value": port}, outputs={"value": port},
        body=GraphBody((Call("check", check.id, {"value": InputRef("value")}),),
            {"value": OutputRef("check", "value")}, required_checks=("check",)))
    catalog = recipe(monkeypatch, declared, lambda current: replace(current,
        entrances={"bypass": OutputRef("check", "value")})).with_definitions(check)
    snapshot = catalog_snapshot(actions=catalog, domains=DomainCatalog({}))
    with pytest.raises(ValueError, match="recipe|entrance|input"):
        prepare(declared.id, inputs={"bypass": 17}, snapshot=snapshot, build_identity="fixture-build")


def test_recipe_graph_node_bound_includes_nested_repeat_bodies(monkeypatch):
    port = PortContract("integer", int)
    command = CommandDefinition("command.test.recipe_nested", inputs={"state": port}, outputs={"state": port},
        method=MethodRef("stratbox.core.commands.serialization:value_encode"))
    declared = definition(inputs={"state": port}, outputs={"state": port},
        body=GraphBody((), {"state": InputRef("state")}), possible_calls=frozenset({command.id}),
        recipe_bounds={"graph_nodes": 1, "repeat_passes": 2})
    nested = GraphBody(tuple(Call("item" + str(index), command.id, {"state": InputRef("state")})
                             for index in range(20)), {"state": OutputRef("item19", "state")})
    expanded = GraphBody((RepeatUntil("loop", nested, InputRef("state"), max_passes=2),),
                         {"state": OutputRef("loop", "state")})
    catalog = recipe(monkeypatch, declared, lambda current: replace(current, body=expanded)).with_definitions(command)
    with pytest.raises(ValueError, match="bound"):
        resolve_recipe(declared, {}, {}, None, catalog)


def test_recipe_recursion_bound_survives_nested_map_compilers(monkeypatch):
    declared = definition(inputs={"value": PortContract("integer", int)},
        outputs={"items": PortContract("collection", tuple)}, body=GraphBody((), {"items": ()}),
        possible_calls=frozenset({"operation.test.recipe_contract"}),
        recipe_bounds={"graph_nodes": 1, "map_items": 1, "map_window": 1, "recursion_depth": 1})
    body = GraphBody((MapCall("again", declared.id, (1,), item_input="value",
        output_port="items", max_items=1, window=1),), {"items": OutputRef("again", "items")})
    expansions = []
    def expand(current):
        expansions.append(current.id)
        if len(expansions) > 4:
            raise AssertionError("The declared recipe recursion bound was ignored")
        return replace(current, body=body)
    catalog = recipe(monkeypatch, declared, expand)
    snapshot = catalog_snapshot(actions=catalog, domains=DomainCatalog({}))
    with pytest.raises(StratboxValueError, match="recipe.bound_exceeded"):
        prepare(declared.id, inputs={"value": 1}, snapshot=snapshot, build_identity="fixture-build")
    assert len(expansions) <= 2  # One root and the single declared re-entry.
