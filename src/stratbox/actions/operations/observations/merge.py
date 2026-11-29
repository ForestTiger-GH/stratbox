"""operation.observations.merge: authored operation contract."""
from stratbox.actions.model import SourceBindingPolicy
from stratbox.actions.model.parameter_profiles import parameter_contracts
from stratbox.actions.model import Call, InputRef, OutputRef
from stratbox.actions.operations._builders import op
from stratbox.actions.commands.observations.merge import DEFINITION as COMMAND_OBSERVATIONS_MERGE

DEFINITION = op(
    'operation.observations.merge',
    {'datasets': COMMAND_OBSERVATIONS_MERGE.inputs['datasets']},
    (Call('merge', 'command.observations.merge', {'datasets': InputRef('datasets')}),),
    {'dataset': OutputRef('merge', 'dataset')},
    contracts={'dataset': COMMAND_OBSERVATIONS_MERGE.outputs['dataset']},
    summary='Combine compatible source histories through the standard merge contract.',
    description='Combine compatible source histories through the standard merge contract.',
    parameters=parameter_contracts(()),
    source_binding=SourceBindingPolicy(
        asserted_inputs=('material', 'physical', 'tables'),
        identified_inputs=('dataset', 'view'),
        specialization_inputs=('dataset', 'view'),
    ),
    direct_errors=(),
)
