"""Resolved recipes preserve each concrete child's selected target parameters."""
from collections.abc import Mapping
from dataclasses import replace

import pytest

from stratbox.actions.catalog import ActionCatalog, DomainCatalog, catalog_snapshot
from stratbox.actions.model import (
    Call, CommandDefinition, DispatchCall, GraphBody, InputRef, MapCall,
    MethodRef, OperationDefinition, OutputRef, ParameterContract, PortContract,
)
from stratbox.actions.model.domains import CommandSpec, DomainSpec, ObservationSemantics, PublicationSpec, SeriesSpec
from stratbox.actions.preparation.verification import validate_catalog_binding
from stratbox.actions.preparation import prepare

NUMBER = PortContract('integer', int)
LEAF = 'command.fixture.target_parameter'
CHILD = 'operation.fixture.target_parameter'


def echo(inputs, settings, context):
    return {'value': inputs['value']}


def select_graph(definition, values, parameters, record, catalog):
    target, supplied = values['child_target'], values['child_parameters']
    if parameters['control'] == 'map':
        step = MapCall('child', CHILD, (1,), item_input='value', output_port='value',
            target=target, parameters=supplied, max_items=1, window=1)
        output = OutputRef('child', 'items')
    elif parameters['control'] == 'dispatch':
        step = DispatchCall('child', 'selected.csv', {'file': CHILD, 'http': CHILD},
            input_name='value', output_port='value', target=target, selector_kind='acquisition_kind',
            alternative_parameters={'file': supplied,
                                    'http': values.get('other_parameters', supplied)})
        output = OutputRef('child')
    else:
        step = Call('child', CHILD, {'value': 1}, supplied, target=target)
        output = OutputRef('child')
    return replace(definition, body=GraphBody((step,), {'result': output}))


def selected_snapshot(control):
    leaf = CommandDefinition(LEAF, inputs={'value': NUMBER}, outputs={'value': NUMBER},
        specification_required=True)
    child = OperationDefinition(CHILD, inputs={'value': NUMBER}, outputs={'value': NUMBER},
        body=GraphBody((Call('leaf', LEAF, {'value': InputRef('value')}),),
                      {'value': OutputRef('leaf')}))
    result = PortContract('result_collection', tuple) if control == 'map' else NUMBER
    owner = OperationDefinition('operation.fixture.selected_recipe',
        inputs={'child_target': PortContract('text', str), 'child_parameters': PortContract('mapping', Mapping),
                'other_parameters': PortContract('mapping', Mapping, required=False)},
        outputs={'result': result},
        body=GraphBody((), {'result': () if control == 'map' else 0}),
        recipe=MethodRef(__name__ + ':select_graph'), possible_calls=frozenset({CHILD}),
        parameters={'control': ParameterContract(str, default=control, choices=(control,))},
        recipe_bounds={'graph_nodes': 1, 'map_items': 1, 'map_window': 1, 'dispatch_alternatives': 2})
    records = {name: SeriesSpec(name, PublicationSpec(name), ObservationSemantics(),
        {LEAF: CommandSpec(MethodRef(__name__ + ':echo'), parameters={parameter: contract})})
        for name, parameter, contract in (
            ('alpha', 'alpha_only', ParameterContract(int)),
            ('beta', 'beta_only', ParameterContract(str)),
        )}
    snapshot = catalog_snapshot(ActionCatalog({item.id: item for item in (leaf, child, owner)}),
        DomainCatalog({'fixture': DomainSpec('fixture', {}, records)}))
    return snapshot, owner


def leaf_commands(plan):
    for task in plan.tasks:
        if hasattr(task, 'command'):
            yield task.command
        if hasattr(task, 'template'):
            yield from leaf_commands(task.template)
        if hasattr(task, 'alternatives'):
            for branch in task.alternatives.values():
                yield from leaf_commands(branch)


@pytest.mark.parametrize('control', ('call', 'map', 'dispatch'))
@pytest.mark.parametrize('parameters,error', (
    ({'alpha_only': 2}, None),
    ({'unregistered': 2}, 'parameter.unknown'),
    ({'beta_only': 'foreign'}, 'parameter.unknown'),
    ({'alpha_only': 'wrong type'}, 'parameter.type_mismatch'),
), ids=('selected', 'unknown', 'foreign-target', 'wrong-type'))
def test_resolved_recipe_checks_the_exact_selected_child_contract(control, parameters, error):
    snapshot, owner = selected_snapshot(control)
    supplied = {'child_target': 'alpha', 'child_parameters': parameters}
    if error is not None:
        with pytest.raises((TypeError, ValueError), match=error):
            prepare(owner.id, inputs=supplied, snapshot=snapshot, build_identity='fixture')
        return
    plan = prepare(owner.id, inputs=supplied, snapshot=snapshot, build_identity='fixture')
    validate_catalog_binding(plan, snapshot)
    commands = tuple(leaf_commands(plan))
    assert commands
    assert all(command.target == 'alpha' and command.parameters['alpha_only'] == 2 for command in commands)
    assert all('beta_only' not in command.parameter_contracts for command in commands)


def test_unselected_dispatch_branch_keeps_its_exact_target_parameter_check():
    snapshot, owner = selected_snapshot('dispatch')
    with pytest.raises(ValueError, match='parameter.unknown'):
        prepare(owner.id, inputs={'child_target': 'alpha', 'child_parameters': {'alpha_only': 2},
            'other_parameters': {'beta_only': 'foreign'}}, snapshot=snapshot, build_identity='fixture')
