"""operation.material.receive: authored operation contract."""
from stratbox.actions.model import SourceBindingPolicy
from stratbox.actions.model.parameter_profiles import parameter_contracts
from stratbox.actions.model import Call, InputRef, MethodRef, OutputRef
from stratbox.actions.commands._contracts import P
from stratbox.actions.operations._builders import op
from stratbox.actions.commands.material.fetch import DEFINITION as COMMAND_MATERIAL_FETCH
from stratbox.actions.commands.material.identify import DEFINITION as COMMAND_MATERIAL_IDENTIFY
from stratbox.actions.commands.material.inspect import DEFINITION as COMMAND_MATERIAL_INSPECT
from stratbox.actions.commands.material.receive import DEFINITION as COMMAND_MATERIAL_RECEIVE

DEFINITION = op(
    'operation.material.receive',
    {
        **{
            'locator': P('locator', required=False),
            'query': P('query', required=False),
            'destination': P('destination'),
            'retained': COMMAND_MATERIAL_FETCH.inputs['retained'],
        },
        'claim': P('claim', required=False),
    },
    (
        Call(
            'request',
            'command.request.prepare',
            {'locator': InputRef('locator'), 'query': InputRef('query')},
            {'mode': 'asset'},
        ),
        Call(
            'receive',
            'command.material.receive',
            {
                'request': OutputRef('request', 'request'),
                'destination': InputRef('destination'),
                'retained': InputRef('retained'),
            },
        ),
        Call('inspect', 'command.material.inspect', {'material': OutputRef('receive', 'reference')}),
        Call(
            'identify',
            'command.material.identify',
            {
                'material': OutputRef('receive', 'reference'),
                'inspection': OutputRef('inspect', 'inspection'),
                'request': OutputRef('receive', 'request'),
                'evidence': OutputRef('receive', 'evidence'),
            },
        ),
    ),
    {
        'reference': OutputRef('receive', 'reference'),
        'material': OutputRef('identify', 'material'),
        'assessment': OutputRef('identify', 'assessment'),
        'inspection': OutputRef('inspect', 'inspection'),
        'evidence': OutputRef('receive', 'evidence'),
        'receipt': OutputRef('receive', 'receipt'),
    },
    effects=('receive',),
    checks=('identify',),
    recipe=MethodRef('stratbox.actions.operations.originals.material._recipes:receive'),
    contracts={
        'reference': COMMAND_MATERIAL_RECEIVE.outputs['reference'],
        'material': COMMAND_MATERIAL_IDENTIFY.outputs['material'],
        'assessment': COMMAND_MATERIAL_IDENTIFY.outputs['assessment'],
        'inspection': COMMAND_MATERIAL_INSPECT.outputs['inspection'],
        'evidence': COMMAND_MATERIAL_RECEIVE.outputs['evidence'],
        'receipt': COMMAND_MATERIAL_RECEIVE.outputs['receipt'],
    },
    summary='Retain a remote material and validate its acquisition and attribution evidence.',
    description='Retain a remote material and validate its acquisition and attribution evidence.',
    parameters=parameter_contracts(()),
    possible_calls=frozenset(
        (
            'command.material.identify',
            'command.material.inspect',
            'command.material.receive',
            'command.request.prepare',
        ),
    ),
    source_binding=SourceBindingPolicy(
        asserted_inputs=('material', 'physical', 'tables'),
        identified_inputs=('dataset', 'view'),
        specialization_inputs=('dataset', 'view'),
    ),
    recipe_bounds={'graph_nodes': 64},
    direct_errors=(),
)
