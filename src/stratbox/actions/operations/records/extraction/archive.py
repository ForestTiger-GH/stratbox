"""operation.series.extract_archive: authored operation contract."""
from stratbox.shared.execution import DEFAULT_PARALLELISM
from stratbox.actions.model import SourceBindingPolicy
from stratbox.actions.model.parameter_profiles import parameter_contracts
from stratbox.shared.errors import ErrorRef
from dataclasses import replace
from stratbox.actions.model import MethodRef, OperationDefinition, PortContract
from stratbox.actions.commands._contracts import P, ASSESSMENT, DATASET, READABLE, PHYSICAL

from stratbox.actions.operations._builders import operation

DEFINITION = operation(
    'operation.series.extract_archive',
    inputs={
        'material': replace(READABLE, required=False),
        'physical': PortContract('physical', PHYSICAL.value_type, required=False),
        'tables': P('tables', required=False),
        'issue': P('issue', required=False),
    },
    outputs={'dataset': DATASET, 'assessment': ASSESSMENT},
    recipe=MethodRef('stratbox.actions.operations.records.extraction._extraction:archive'),
    summary='Extract admitted archive members and combine their observation evidence.',
    description='Extract admitted archive members and combine their observation evidence.',
    parameters=parameter_contracts(
        ('fields', 'statistical_selection', 'format', 'representation', 'archive_depth', 'max_archive_depth', 'window', 'max_items', 'completion'),
    ),
    possible_calls=frozenset(
        (
            'command.archive.inspect',
            'command.archive.select',
            'command.archive.unpack',
            'command.dbf.decode',
            'command.material.select',
            'command.observations.merge',
            'command.observations.validate',
            'command.table.extract',
            'command.table.interpret',
            'command.workbook.decode',
            'operation.series.extract_any',
        ),
    ),
    source_binding=SourceBindingPolicy(
        asserted_inputs=('material', 'physical', 'tables'),
        identified_inputs=('dataset', 'view'),
        specialization_inputs=('dataset', 'view'),
    ),
    recipe_bounds={'graph_nodes': 64, 'map_items': 10000, 'map_window': DEFAULT_PARALLELISM, 'archive_depth': 8, 'recursion_depth': 8},
    direct_errors=(
        ErrorRef('graph.duplicate_step'),
        ErrorRef('graph.invalid_map'),
        ErrorRef('graph.unknown_obligation'),
        ErrorRef('metadata.mutable_dataclass'),
        ErrorRef('metadata.string_keys_required'),
        ErrorRef('recipe.archive_depth_limit'),
    ),
)
