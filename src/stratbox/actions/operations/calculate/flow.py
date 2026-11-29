"""operation.calculate.flow: authored operation contract."""
from stratbox.actions.model import SourceBindingPolicy
from stratbox.actions.model.parameter_profiles import parameter_contracts
from stratbox.actions.model import Call, InputRef, OutputRef
from stratbox.actions.commands._contracts import DATASET
from stratbox.actions.operations._builders import op
from stratbox.actions.commands.calculate.flow import DEFINITION as COMMAND_CALCULATE_FLOW

DEFINITION = op(
    'operation.calculate.flow',
    {'observations': DATASET},
    (Call('calculate', 'command.calculate.flow', {'observations': InputRef('observations')}),),
    {'dataset': OutputRef('calculate', 'dataset')},
    contracts={'dataset': COMMAND_CALCULATE_FLOW.outputs['dataset']},
    summary='Derive periodic flows through the declared calculation.',
    description='Derive periodic flows through the declared calculation.',
    parameters=parameter_contracts(()),
    source_binding=SourceBindingPolicy(
        asserted_inputs=('material', 'physical', 'tables'),
        identified_inputs=('dataset', 'view'),
        specialization_inputs=('dataset', 'view'),
    ),
    direct_errors=(),
)
