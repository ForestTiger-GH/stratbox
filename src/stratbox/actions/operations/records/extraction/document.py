"""operation.series.extract_document: authored operation contract."""
from stratbox.actions.model import SourceBindingPolicy
from stratbox.actions.model.parameter_profiles import parameter_contracts
from stratbox.actions.model import MethodRef
from stratbox.actions.operations._builders import extraction
from stratbox.actions.commands.document.decode import DEFINITION as COMMAND_DOCUMENT_DECODE

DEFINITION = extraction(
    'operation.series.extract_document',
    COMMAND_DOCUMENT_DECODE,
    recipe=MethodRef('stratbox.actions.operations.records.extraction._extraction:document'),
    summary='Decode or convert a document and validate interpreted observations.',
    description='Decode or convert a document and validate interpreted observations.',
    parameters=parameter_contracts(('format', 'representation')),
    possible_calls=frozenset(
        (
            'command.document.convert',
            'command.document.decode',
            'command.observations.validate',
            'command.table.extract',
            'command.table.interpret',
        ),
    ),
    source_binding=SourceBindingPolicy(
        asserted_inputs=('material', 'physical', 'tables'),
        identified_inputs=('dataset', 'view'),
        specialization_inputs=('dataset', 'view'),
    ),
    recipe_bounds={'graph_nodes': 64},
    direct_errors=(),
)
