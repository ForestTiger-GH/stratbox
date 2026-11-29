"""Pure recipes owned by the adjacent action family."""
from dataclasses import replace
from stratbox.actions.commands._contracts import P
from stratbox.actions.model import Call, GraphBody, InputRef, OutputRef


def _named(definition, values, *, reference):
    if 'named_destination' not in values:
        return definition
    step = Call('materialize', 'command.artifact.materialize', {'material': reference, 'destination': InputRef('named_destination'), 'expected_destination': InputRef('expected_destination'), 'retained_ancestor': reference})
    return replace(definition, inputs={**definition.inputs, 'named_destination': P('destination'), 'expected_destination': P('byte_identity', required=False)}, outputs={**definition.outputs, 'delivery_receipt': P('receipt')}, body=replace(definition.body, steps=(*definition.body.steps, step), outputs={**definition.body.outputs, 'delivery_receipt': OutputRef('materialize', 'receipt')}, required_effects=(*definition.body.required_effects, 'materialize')))
