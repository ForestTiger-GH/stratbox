"""operation.observations.align: authored operation contract."""
from stratbox.actions.model import SourceBindingPolicy
from stratbox.actions.model.parameter_profiles import parameter_contracts
from stratbox.actions.model import Call, InputRef, OutputRef
from stratbox.actions.commands._contracts import DATASET
from stratbox.actions.operations._builders import op
from stratbox.actions.commands.observations.align import DEFINITION as COMMAND_OBSERVATIONS_ALIGN

DEFINITION = op(
    'operation.observations.align',
    {'dataset': DATASET},
    (Call('align', 'command.observations.align', {'dataset': InputRef('dataset')}),),
    {'dataset': OutputRef('align', 'dataset')},
    contracts={'dataset': COMMAND_OBSERVATIONS_ALIGN.outputs['dataset']},
    summary='Apply source correspondence rules to a qualified dataset.',
    description='Apply source correspondence rules to a qualified dataset.',
    parameters=parameter_contracts(()),
    source_binding=SourceBindingPolicy(
        asserted_inputs=('material', 'physical', 'tables'),
        identified_inputs=('dataset', 'view'),
        specialization_inputs=('dataset', 'view'),
    ),
    direct_errors=(),
)
