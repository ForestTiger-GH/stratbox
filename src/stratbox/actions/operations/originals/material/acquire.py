"""operation.material.acquire: authored operation contract."""
from stratbox.actions.model import SourceBindingPolicy
from stratbox.actions.model.parameter_profiles import parameter_contracts
from stratbox.actions.model import Call, InputRef, MethodRef, OutputRef
from stratbox.actions.commands._contracts import P
from stratbox.actions.operations._builders import op
from stratbox.actions.commands.material.fetch import DEFINITION as COMMAND_MATERIAL_FETCH
from stratbox.actions.commands.material.identify import DEFINITION as COMMAND_MATERIAL_IDENTIFY

DEFINITION = op(
    'operation.material.acquire',
    {
        **{
            'locator': P('locator', required=False),
            'query': P('query', required=False),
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
        Call('fetch', 'command.material.fetch', {'request': OutputRef('request', 'request')}),
        Call('identify', 'command.material.identify', {'material': OutputRef('fetch', 'material')}),
    ),
    {'material': OutputRef('identify', 'material')},
    recipe=MethodRef('stratbox.actions.operations.originals.material._recipes:material'),
    contracts={'material': COMMAND_MATERIAL_IDENTIFY.outputs['material']},
    summary='Select the declared acquisition route and identify its readable result.',
    description='Select the declared acquisition route and identify its readable result.',
    parameters=parameter_contracts(()),
    possible_calls=frozenset(('operation.material.acquire_file', 'operation.material.acquire_http')),
    source_binding=SourceBindingPolicy(
        asserted_inputs=('material', 'physical', 'tables'),
        identified_inputs=('dataset', 'view'),
        specialization_inputs=('dataset', 'view'),
    ),
    recipe_bounds={'graph_nodes': 64, 'dispatch_alternatives': 2},
    direct_errors=(),
)
