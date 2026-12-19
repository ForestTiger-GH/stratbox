"""operation.calculate.index: authored operation contract."""
from stratbox.actions.model import SourceBindingPolicy
from stratbox.actions.model.parameter_profiles import parameter_contracts
from stratbox.actions.model import Call, InputRef, OutputRef
from stratbox.actions.commands._contracts import DATASET
from stratbox.actions.operations._builders import op
from stratbox.actions.commands.calculate.index import DEFINITION as COMMAND_CALCULATE_INDEX

DEFINITION = op(
    'operation.calculate.index',
    {'observations': DATASET},
    (Call('calculate', 'command.calculate.index', {'observations': InputRef('observations')}),),
    {'dataset': OutputRef('calculate', 'dataset')},
    contracts={'dataset': COMMAND_CALCULATE_INDEX.outputs['dataset']},
    summary='Apply the declared index calculation to observations.',
    description='Apply the declared index calculation to observations.',
    parameters=parameter_contracts(()),
    source_binding=SourceBindingPolicy(
        asserted_inputs=('material', 'physical', 'tables'),
        identified_inputs=('dataset', 'view'),
        specialization_inputs=('dataset', 'view'),
    ),
    direct_errors=(),
)
