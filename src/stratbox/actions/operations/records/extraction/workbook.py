"""operation.series.extract_workbook: authored operation contract."""
from stratbox.actions.model import SourceBindingPolicy
from stratbox.actions.model.parameter_profiles import parameter_contracts
from stratbox.actions.operations._builders import extraction
from stratbox.actions.commands.workbook.decode import DEFINITION as COMMAND_WORKBOOK_DECODE

DEFINITION = extraction(
    'operation.series.extract_workbook',
    COMMAND_WORKBOOK_DECODE,
    summary='Decode, select, interpret and validate workbook observations.',
    description='Decode, select, interpret and validate workbook observations.',
    parameters=parameter_contracts(('fields', 'statistical_selection',)),
    source_binding=SourceBindingPolicy(
        asserted_inputs=('material', 'physical', 'tables'),
        identified_inputs=('dataset', 'view'),
        specialization_inputs=('dataset', 'view'),
    ),
    direct_errors=(),
)
