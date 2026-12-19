"""operation.series.acquire: authored operation contract."""
from stratbox.shared.execution import DEFAULT_PARALLELISM
from stratbox.actions.model import SourceBindingPolicy
from stratbox.actions.model.parameter_profiles import parameter_contracts
from stratbox.shared.errors import ErrorRef
from stratbox.actions.model import MethodRef, OperationDefinition, PortContract, SemanticPredicate
from stratbox.actions.commands._contracts import P
from stratbox.actions.commands.issue.select import DEFINITION as COMMAND_ISSUE_SELECT

from stratbox.actions.operations._builders import operation

DEFINITION = operation(
    'operation.series.acquire',
    inputs={
        'selection': PortContract(
            'selection',
            COMMAND_ISSUE_SELECT.outputs['selection'].value_type,
            required=False,
            predicates=(
                SemanticPredicate('entries', 'nonempty', code='source.selection_empty'),
                SemanticPredicate('assessment.complete', 'equals', True, 'source.selection_incomplete'),
            ),
        ),
        'locator': P('locator', required=False),
        'query': P('query', required=False),
        'transfers': P('transfers', required=False),
    },
    outputs={'materials': P('materials', tuple), 'outcomes': P('unit_outcomes', tuple),
             'observations': P('observations', tuple, required=False)},
    recipe=MethodRef('stratbox.actions.operations.originals.series._acquisition:series'),
    summary='Acquire the complete selected set of series materials.',
    description='Acquire the complete selected set of series materials.',
    parameters=parameter_contracts(('window', 'max_items', 'completion', 'placement')),
    possible_calls=frozenset(('operation.material.acquire', 'command.artifact.commit',
        'command.material.receive', 'command.material.fetch', 'command.material.inspect',
        'command.material.identify', 'command.request.prepare')),
    source_binding=SourceBindingPolicy(
        asserted_inputs=('material', 'physical', 'tables'),
        identified_inputs=('dataset', 'view'),
        specialization_inputs=('dataset', 'view'),
    ),
    recipe_bounds={'graph_nodes': 64, 'map_items': 10000, 'map_window': DEFAULT_PARALLELISM},
    direct_errors=(
        ErrorRef('graph.duplicate_step'),
        ErrorRef('graph.invalid_collection_completion'),
        ErrorRef('graph.invalid_collection_minimum'),
        ErrorRef('graph.invalid_map'),
        ErrorRef('graph.invalid_optional_member'),
        ErrorRef('graph.unknown_obligation'),
        ErrorRef('metadata.mutable_dataclass'),
        ErrorRef('metadata.string_keys_required'),
    ),
)
