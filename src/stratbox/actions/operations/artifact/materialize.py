"""Deliver an already retained artifact to one explicit destination."""

from dataclasses import replace

from stratbox.actions.commands.artifact.materialize import DEFINITION as MATERIALIZE
from stratbox.actions.model import Call, InputRef, OutputRef
from stratbox.actions.operations._builders import op

DEFINITION = op('operation.artifact.materialize', {
    'reference': replace(MATERIALIZE.inputs['retained_ancestor'], required=True),
    'destination': MATERIALIZE.inputs['destination'],
    'expected_destination': MATERIALIZE.inputs['expected_destination'],
}, (
    Call('materialize', MATERIALIZE.id, {
        'material': InputRef('reference'),
        'retained_ancestor': InputRef('reference'),
        'destination': InputRef('destination'),
        'expected_destination': InputRef('expected_destination'),
    }),
), {'receipt': OutputRef('materialize', 'receipt')},
    effects=('materialize',), contracts=MATERIALIZE.outputs,
    summary='Deliver exact retained bytes and return the destination receipt.')
