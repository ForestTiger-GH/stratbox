"""Expose the regional workbook stage as an operation."""

from stratbox.actions.commands.marts.regional import DEFINITION as COMMAND
from stratbox.actions.model import Call, InputRef, OutputRef
from stratbox.actions.operations._builders import op


DEFINITION = op('operation.marts.regional', COMMAND.inputs,
    (Call('execute', COMMAND.id, {name: InputRef(name) for name in COMMAND.inputs}),),
    {name: OutputRef('execute', name) for name in COMMAND.outputs},
    contracts=COMMAND.outputs, summary=COMMAND.summary)
