"""operation.series.extract_structured.csv: authored operation contract."""
from stratbox.actions.model import SourceBindingPolicy
from stratbox.actions.model.parameter_profiles import parameter_contracts
from stratbox.actions.operations._builders import extraction
from stratbox.actions.commands.csv.decode import DEFINITION as COMMAND_CSV_DECODE

DEFINITION = extraction(
    'operation.series.extract_structured.csv',
    COMMAND_CSV_DECODE,
    summary='Interpret delimited physical evidence through the selected series.',
    description='Interpret delimited physical evidence through the selected series.',
    parameters=parameter_contracts(()),
    source_binding=SourceBindingPolicy(
        asserted_inputs=('material', 'physical', 'tables'),
        identified_inputs=('dataset', 'view'),
        specialization_inputs=('dataset', 'view'),
    ),
    direct_errors=(),
)
