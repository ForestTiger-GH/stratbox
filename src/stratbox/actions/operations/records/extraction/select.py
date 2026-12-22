"""operation.series.extract_any: authored operation contract."""
from stratbox.actions.model import SourceBindingPolicy
from stratbox.actions.model.parameter_profiles import parameter_contracts
from stratbox.shared.errors import ErrorRef
from dataclasses import replace
from stratbox.actions.model import MethodRef, OperationDefinition, PortContract
from stratbox.actions.commands._contracts import P, ASSESSMENT, DATASET, READABLE, PHYSICAL

from stratbox.actions.operations._builders import operation

DEFINITION = operation(
    'operation.series.extract_any',
    inputs={
        'material': replace(READABLE, required=False),
        'physical': PortContract('physical', PHYSICAL.value_type, required=False),
        'tables': P('tables', required=False),
        'issue': P('issue', required=False),
    },
    outputs={'dataset': DATASET, 'assessment': ASSESSMENT},
    recipe=MethodRef('stratbox.actions.operations.records.extraction._extraction:any_representation'),
    summary='Select a supported physical route and produce qualified observations.',
    description='Select a supported physical route and produce qualified observations.',
    parameters=parameter_contracts(('fields', 'statistical_selection', 'format', 'representation', 'archive_depth', 'max_archive_depth')),
    possible_calls=frozenset(
        (
            'command.material.inspect',
            'command.observations.validate',
            'command.table.interpret',
            'operation.series.extract_archive',
            'operation.series.extract_document',
            'operation.series.extract_structured.csv',
            'operation.series.extract_structured.dbf',
            'operation.series.extract_structured.json',
            'operation.series.extract_workbook',
        ),
    ),
    source_binding=SourceBindingPolicy(
        asserted_inputs=('material', 'physical', 'tables'),
        identified_inputs=('dataset', 'view'),
        specialization_inputs=('dataset', 'view'),
    ),
    recipe_bounds={'graph_nodes': 64, 'dispatch_alternatives': 16, 'archive_depth': 8, 'recursion_depth': 8},
    direct_errors=(
        ErrorRef('graph.duplicate_step'),
        ErrorRef('graph.unknown_dispatch_alternative'),
        ErrorRef('graph.unknown_obligation'),
        ErrorRef('metadata.mutable_dataclass'),
        ErrorRef('metadata.string_keys_required'),
        ErrorRef('recipe.archive_depth_limit'),
    ),
)
