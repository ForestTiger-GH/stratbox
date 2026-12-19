"""operation.processing.apply: one finite graph of explicitly bound decisions."""
from stratbox.actions.model import OperationDefinition, GraphBody, MethodRef
from stratbox.actions.commands._contracts import P
from stratbox.actions.commands._manifest import DEFINITIONS as COMMANDS
from stratbox.shared.errors import ErrorRef

from stratbox.actions.operations._builders import operation

DEFINITION = operation(
    'operation.processing.apply',
    inputs={'assessment': P('processing_assessment'), 'requests': P('processing_requests', tuple)},
    outputs={'results': P('processing_results', tuple), 'outcomes': P('unit_outcomes', tuple)},
    body=GraphBody(()),
    recipe=MethodRef('stratbox.actions.operations.processing.recipe:apply'),
    possible_calls=frozenset(item.id for item in COMMANDS),
    recipe_bounds={'graph_nodes': 1201, 'collect_items': 100},
    summary='Compile admitted selective decisions into one finite execution graph.',
    direct_errors=(ErrorRef('processing.requirement_invalid'), ErrorRef('processing.policy_conflict')),
)
