"""operation.calculate.formula: authored operation contract."""
from stratbox.actions.model import SourceBindingPolicy
from stratbox.actions.model.parameter_profiles import parameter_contracts
from stratbox.actions.model import Call, InputRef, OutputRef
from stratbox.actions.commands._contracts import DATASET
from stratbox.actions.operations._builders import op
from stratbox.actions.commands.calculate.formula import DEFINITION as COMMAND_CALCULATE_FORMULA

DEFINITION = op(
    'operation.calculate.formula',
    COMMAND_CALCULATE_FORMULA.inputs,
    (Call('calculate', 'command.calculate.formula', {'dataset': InputRef('dataset')}),),
    {'dataset': OutputRef('calculate', 'dataset')},
    contracts={'dataset': COMMAND_CALCULATE_FORMULA.outputs['dataset']},
    summary='Apply the declared scientific formula to a dataset.',
    description='Apply the declared scientific formula to a dataset.',
    parameters=parameter_contracts(('member', 'use')),
    source_binding=SourceBindingPolicy(
        asserted_inputs=('material', 'physical', 'tables'),
        identified_inputs=(),
        specialization_inputs=('dataset', 'view'),
    ),
    direct_errors=(),
)
