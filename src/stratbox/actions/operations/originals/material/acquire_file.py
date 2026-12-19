"""operation.material.acquire_file: authored operation contract."""
from stratbox.actions.model import SourceBindingPolicy
from stratbox.actions.model.parameter_profiles import parameter_contracts
from stratbox.actions.model import Call, InputRef, MethodRef, OutputRef
from stratbox.actions.commands._contracts import P
from stratbox.actions.operations._builders import op
from stratbox.actions.commands.material.identify import DEFINITION as COMMAND_MATERIAL_IDENTIFY

DEFINITION = op(
    'operation.material.acquire_file',
    {'locator': P('locator'), 'claim': P('claim', required=False)},
    (
        Call('read', 'command.material.read', {'location': InputRef('locator')}),
        Call(
            'identify',
            'command.material.identify',
            {'material': OutputRef('read', 'material'), 'claim': InputRef('claim')},
        ),
    ),
    {'material': OutputRef('identify', 'material')},
    recipe=MethodRef('stratbox.actions.operations.originals.material._recipes:file'),
    contracts={'material': COMMAND_MATERIAL_IDENTIFY.outputs['material']},
    summary='Read and identify a delivered file with physical inspection evidence.',
    description='Read and identify a delivered file with physical inspection evidence.',
    parameters=parameter_contracts(()),
    possible_calls=frozenset(('command.material.identify', 'command.material.inspect', 'command.material.read')),
    source_binding=SourceBindingPolicy(
        asserted_inputs=('material', 'physical', 'tables'),
        identified_inputs=('dataset', 'view'),
        specialization_inputs=('dataset', 'view'),
    ),
    recipe_bounds={'graph_nodes': 64},
    direct_errors=(),
)
