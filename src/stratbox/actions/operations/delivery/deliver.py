"""Deliver independently requested members through the ordinary bounded engine."""
from stratbox.shared.execution import DEFAULT_PARALLELISM
from stratbox.actions.model import Call, CollectCall, InputRef, MapCall, OutputRef
from stratbox.actions.operations._builders import op
from stratbox.actions.commands.delivery.prepare import DEFINITION as PREPARE
from stratbox.actions.commands.delivery.apply import DEFINITION as APPLY
from stratbox.actions.commands.delivery.aggregate import DEFINITION as AGGREGATE

DEFINITION = op(
    'operation.delivery.deliver', PREPARE.inputs,
    (Call('prepare', PREPARE.id, {'intent': InputRef('intent')}),
     MapCall('members', APPLY.id, OutputRef('prepare', 'members'), item_input='member',
        inputs={'intent': OutputRef('prepare', 'intent')}, output_port='outcome',
        completion='eligible_subset', max_items=10000, window=DEFAULT_PARALLELISM, required=False),
     CollectCall('settled', (OutputRef('members', 'outcomes'),),
        optional_items=frozenset({0}), completion='diagnostic'),
     Call('aggregate', AGGREGATE.id, {'intent': OutputRef('prepare', 'intent'),
        'outcomes': (), 'execution_outcomes': OutputRef('settled', 'outcomes')})),
    {'delivery': OutputRef('aggregate', 'delivery')},
    effects=('prepare', 'aggregate'), contracts=AGGREGATE.outputs,
    summary='Deliver the requested exact edition with bounded member effects and explicit partial outcomes.',
)
