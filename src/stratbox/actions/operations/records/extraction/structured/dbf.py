"""operation.series.extract_structured.dbf: authored operation contract."""
from stratbox.actions.model import SourceBindingPolicy
from stratbox.actions.model.parameter_profiles import parameter_contracts
from stratbox.actions.operations._builders import extraction
from stratbox.actions.commands.dbf.decode import DEFINITION as COMMAND_DBF_DECODE

DEFINITION = extraction(
    'operation.series.extract_structured.dbf',
    COMMAND_DBF_DECODE,
    summary='Interpret DBF records through the selected series.',
    description='Interpret DBF records through the selected series.',
    parameters=parameter_contracts(()),
    source_binding=SourceBindingPolicy(
        asserted_inputs=('material', 'physical', 'tables'),
        identified_inputs=('dataset', 'view'),
        specialization_inputs=('dataset', 'view'),
    ),
    direct_errors=(),
)
