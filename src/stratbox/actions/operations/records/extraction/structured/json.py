"""operation.series.extract_structured.json: authored operation contract."""
from stratbox.actions.model import SourceBindingPolicy
from stratbox.actions.model.parameter_profiles import parameter_contracts
from stratbox.actions.operations._builders import extraction
from stratbox.actions.commands.json.decode import DEFINITION as COMMAND_JSON_DECODE

DEFINITION = extraction(
    'operation.series.extract_structured.json',
    COMMAND_JSON_DECODE,
    summary='Interpret JSON physical evidence through the selected series.',
    description='Interpret JSON physical evidence through the selected series.',
    parameters=parameter_contracts(('fields', 'statistical_selection',)),
    source_binding=SourceBindingPolicy(
        asserted_inputs=('material', 'physical', 'tables'),
        identified_inputs=('dataset', 'view'),
        specialization_inputs=('dataset', 'view'),
    ),
    direct_errors=(),
)
