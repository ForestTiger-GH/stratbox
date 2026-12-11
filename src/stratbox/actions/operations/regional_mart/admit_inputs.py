"""Expose the regional mart admit inputs stage as an operation."""

from stratbox.actions.commands.regional_mart.admit_inputs import DEFINITION as COMMAND
from stratbox.actions.model import Call, InputRef, OutputRef
from stratbox.actions.operations._builders import op


DEFINITION = op('operation.regional_mart.admit_inputs', COMMAND.inputs,
    (Call('execute', COMMAND.id, {name: InputRef(name) for name in COMMAND.inputs}),),
    {name: OutputRef('execute', name) for name in COMMAND.outputs},
    contracts=COMMAND.outputs, summary=COMMAND.summary)
