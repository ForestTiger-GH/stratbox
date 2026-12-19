"""Bind an accepted edition and commit its explicitly requested publication."""
from stratbox.actions.model import Call, InputRef, OutputRef
from stratbox.actions.operations._builders import op
from stratbox.actions.commands.release.prepare import DEFINITION as PREPARE
from stratbox.actions.commands.release.publish import DEFINITION as PUBLISH

DEFINITION = op(
    'operation.release.publish', {name: value for name, value in PREPARE.inputs.items() if name != 'operation'},
    (Call('prepare', PREPARE.id, {name: InputRef(name) for name in PREPARE.inputs if name != 'operation'}),
     Call('publish', PUBLISH.id, {'intent': OutputRef('prepare', 'intent')})),
    {'intent': OutputRef('prepare', 'intent'), 'publication': OutputRef('publish', 'publication'),
     'receipt': OutputRef('publish', 'receipt')}, effects=('publish',),
    contracts={**PREPARE.outputs, **PUBLISH.outputs},
    summary='Prepare and commit publication of an exact accepted edition with explicit preconditions.',
)
