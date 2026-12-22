"""operation.observations.validate: authored operation contract."""
from stratbox.actions.model import SourceBindingPolicy
from stratbox.actions.model.parameter_profiles import parameter_contracts
from stratbox.actions.model import Call, InputRef, OutputRef
from stratbox.actions.commands._contracts import DATASET
from stratbox.actions.operations._builders import op
from stratbox.actions.commands.observations.validate import DEFINITION as COMMAND_OBSERVATIONS_VALIDATE

DEFINITION = op(
    'operation.observations.validate',
    {'dataset': DATASET},
    (Call('validate', 'command.observations.validate', {'dataset': InputRef('dataset')}),),
    {'dataset': OutputRef('validate', 'dataset'), 'assessment': OutputRef('validate', 'assessment')},
    checks=('validate',),
    contracts=COMMAND_OBSERVATIONS_VALIDATE.outputs,
    summary='Qualify a dataset through its selected scientific validation.',
    description='Qualify a dataset through its selected scientific validation.',
    parameters=parameter_contracts(()),
    source_binding=SourceBindingPolicy(
        asserted_inputs=('material', 'physical', 'tables'),
        identified_inputs=('dataset', 'view'),
        specialization_inputs=('dataset', 'view'),
    ),
    direct_errors=(),
)
