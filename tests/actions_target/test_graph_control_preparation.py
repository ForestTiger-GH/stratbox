"""Closed control declarations retain their source, bounds and catalog authority."""
from dataclasses import replace

import pytest

from stratbox.actions.catalog import ActionCatalog, DomainCatalog
from stratbox.actions.catalog.assembly import catalog_snapshot
from stratbox.actions.model import (
    Call, CommandDefinition, Condition, ControlInput, GraphBody, InputRef,
    MapCall, MethodRef, OperationDefinition, OutputRef, PortContract,
    RepeatUntil, SemanticPredicate,
)
from stratbox.actions.plan import ValueRef, seal_plan, verify_plan
from stratbox.actions.preparation.verification import validate_catalog_binding
from stratbox.actions.plan.models import OutputGuard, PLAN_SCHEMA_EPOCH
from stratbox.actions.preparation import prepare
from stratbox.shared.data.qualifications import QualificationRequirement, ScopeRef


VALUE = PortContract('value')
ITEMS = PortContract('result_collection', tuple)
REQUIREMENT = QualificationRequirement('coverage_evaluated', ScopeRef('series', 'fixture'))


def echo(inputs, settings, context):
    return inputs


def snapshot(*definitions):
    return catalog_snapshot(actions=ActionCatalog({definition.id: definition for definition in definitions}),
                            domains=DomainCatalog({}))


def command():
    return CommandDefinition('command.fixture.gc_control', inputs={'value': VALUE},
        outputs={'value': VALUE}, method=MethodRef(__name__ + ':echo'))


def conditioned_route():
    leaf = command()
    producer = OperationDefinition('operation.fixture.gc_producer', inputs=leaf.inputs, outputs=leaf.outputs,
        body=GraphBody((Call('emit', leaf.id, {'value': InputRef('value')}),), {'value': OutputRef('emit')}))
    forwarding = OperationDefinition('operation.fixture.gc_forwarding', inputs=leaf.inputs, outputs=leaf.outputs,
        body=GraphBody((Call('inner', producer.id, {'value': InputRef('value')}),), {'value': OutputRef('inner')}))
    consumer = OperationDefinition('operation.fixture.gc_consumer', outputs=leaf.outputs,
        body=GraphBody((Call('work', leaf.id, {'value': 1}),), {'value': OutputRef('work')}))
    root = OperationDefinition('operation.fixture.gc_route', outputs=leaf.outputs, body=GraphBody((
        Call('source', forwarding.id, {'value': {'scopes': ({'eligible': True},)}}),
        Call('choose', consumer.id, condition=Condition(ControlInput(
            OutputRef('source', path='scopes.0'), path='eligible', qualifications=(REQUIREMENT,)))),
    ), {'value': OutputRef('choose')}))
    return root, snapshot(leaf, producer, forwarding, consumer, root)


def test_scope_and_tasks_share_one_closed_operand_for_qualified_component():
    root, selected = conditioned_route()
    plan = prepare(root.id, snapshot=selected, build_identity='fixture')
    validate_catalog_binding(plan, selected)
    task = next(item for item in plan.tasks if item.task_id == 'root/choose/work')
    scope = next(item for item in plan.scopes if item.scope_id == 'root/choose')
    condition, = task.condition
    assert scope.condition == (condition,)
    assert condition.site_id == 'root/choose'
    assert condition.source.reference == ValueRef('root/source/inner/emit', 'value', 'scopes.0')
    assert condition.source.projection == 'eligible'
    assert condition.source.qualifications == (REQUIREMENT,)
    assert condition.source.scope_use == OutputGuard('root/source', 'value')
    assert condition.source.guards == (condition.source.scope_use, OutputGuard('root/source/inner', 'value'))
    assert task.deps == ('root/source/inner/emit',)
    assert plan.schema_epoch == PLAN_SCHEMA_EPOCH == 5


@pytest.mark.parametrize('change', [
    {'qualifications': ()}, {'projection': 'different'}, {'guards': (), 'scope_use': None},
    {'guards': (OutputGuard('root/source', 'value'),)},
])
def test_resealing_cannot_change_a_static_shared_condition(change):
    root, selected = conditioned_route()
    plan = prepare(root.id, snapshot=selected, build_identity='fixture')

    def alter(member):
        if not member.condition:
            return member
        condition, = member.condition
        return replace(member, condition=(replace(condition, source=replace(condition.source, **change)),))

    modified = replace(plan, tasks=tuple(map(alter, plan.tasks)), scopes=tuple(map(alter, plan.scopes)))
    with pytest.raises(ValueError, match='plan.identity_mismatch'):
        verify_plan(modified)
    resealed = seal_plan(modified)
    assert resealed.fingerprint != plan.fingerprint
    with pytest.raises(ValueError, match='plan.catalog_mismatch'):
        validate_catalog_binding(resealed, selected)


def select_graph(definition, values, *_):
    qualifications = (REQUIREMENT,) if values['asserted'] else ()
    body = GraphBody((MapCall('members', command().id,
        ControlInput(InputRef('selection'), 'entries', qualifications),
        item_input='value', output_port='value', max_items=8, window=2),), {'items': OutputRef('members', 'items')})
    return replace(definition, body=body)


def test_recipe_graph_and_resealed_plan_both_enforce_active_qualification_minimum():
    leaf = command()
    root = OperationDefinition('operation.fixture.gc_recipe',
        inputs={'selection': VALUE, 'asserted': PortContract('boolean', bool)}, outputs={'items': ITEMS},
        recipe=MethodRef(__name__ + ':select_graph'), possible_calls=frozenset({leaf.id}),
        recipe_bounds={'map_items': 8, 'map_window': 2},
        recipe_control_requirements={'members:items': (REQUIREMENT,)})
    selected = snapshot(leaf, root)
    inputs = {'selection': {'entries': (1, 2)}, 'asserted': True}
    plan = prepare(root.id, inputs=inputs, snapshot=selected, build_identity='fixture')
    validate_catalog_binding(plan, selected)
    assert plan.tasks[0].items.reference['entries'] == (1, 2)
    assert plan.tasks[0].items.projection == 'entries'
    without = replace(plan.tasks[0], items=replace(plan.tasks[0].items, qualifications=()))
    with pytest.raises(ValueError, match='plan.catalog_mismatch'):
        validate_catalog_binding(seal_plan(replace(plan, tasks=(without,))), selected)
    with pytest.raises(ValueError, match='recipe.contract_conflict'):
        prepare(root.id, inputs={**inputs, 'asserted': False}, snapshot=selected, build_identity='fixture')


def test_map_literal_and_repeat_predicate_are_validated_without_resolving_providers():
    with pytest.raises(ValueError, match='predicate.invalid_path'):
        ControlInput(InputRef('value'), path='rows.01')
    with pytest.raises(ValueError, match='predicate.invalid_operator'):
        RepeatUntil('loop', GraphBody(()), 0, stop=echo)
    assert SemanticPredicate('state.0.converged', 'equals', True).accepts(
        {'state': ({'converged': True},)})
    leaf = command()
    root = OperationDefinition('operation.fixture.gc_invalid_map', outputs={'items': ITEMS},
        body=GraphBody((MapCall('members', leaf.id, 'finite-but-not-a-collection', item_input='value',
            output_port='value'),), {'items': OutputRef('members', 'items')}))
    with pytest.raises(ValueError, match='graph.invalid_map'):
        snapshot(leaf, root)
