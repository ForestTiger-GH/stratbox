"""Commit a derived revision with exact parent evidence."""
from stratbox.actions.commands.universe.derive import DEFINITION as COMMAND
from stratbox.actions.model import Call, InputRef, OutputRef
from stratbox.actions.operations._builders import op


DEFINITION = op(
    'operation.universe.derive',
    COMMAND.inputs,
    (Call('apply', COMMAND.id, {key: InputRef(key) for key in COMMAND.inputs}),),
    {key: OutputRef('apply', key) for key in COMMAND.outputs},
    contracts=COMMAND.outputs,
    effects=('apply',),
    summary=COMMAND.summary,
    description=COMMAND.description,
)
