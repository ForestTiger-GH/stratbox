"""operation.calculate.ratio: authored operation contract."""
from stratbox.actions.model import SourceBindingPolicy
from stratbox.actions.model.parameter_profiles import parameter_contracts
from stratbox.actions.model import Call, InputRef, OutputRef
from stratbox.actions.commands._contracts import DATASET
from stratbox.actions.operations._builders import op
from stratbox.actions.commands.calculate.ratio import DEFINITION as COMMAND_CALCULATE_RATIO

DEFINITION = op(
    'operation.calculate.ratio',
    {'numerator': DATASET, 'denominator': DATASET},
    (
        Call(
            'calculate',
            'command.calculate.ratio',
            {'numerator': InputRef('numerator'), 'denominator': InputRef('denominator')},
        ),
    ),
    {'dataset': OutputRef('calculate', 'dataset')},
    contracts={'dataset': COMMAND_CALCULATE_RATIO.outputs['dataset']},
    summary='Apply the declared ratio calculation to compatible datasets.',
    description='Apply the declared ratio calculation to compatible datasets.',
    parameters=parameter_contracts(()),
    source_binding=SourceBindingPolicy(
        asserted_inputs=('material', 'physical', 'tables'),
        identified_inputs=('dataset', 'view'),
        specialization_inputs=('dataset', 'view'),
    ),
    direct_errors=(),
)
