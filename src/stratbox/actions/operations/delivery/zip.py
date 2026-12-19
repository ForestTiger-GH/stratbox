"""Prepare a temporary ZIP for a host-owned transfer lease."""
from stratbox.actions.commands.delivery.zip import DEFINITION as COMMAND
from stratbox.actions.model import Call, InputRef, OutputRef
from stratbox.actions.operations._builders import op


DEFINITION = op(
    'operation.delivery.zip',
    COMMAND.inputs,
    (Call('apply', COMMAND.id, {key: InputRef(key) for key in COMMAND.inputs}),),
    {key: OutputRef('apply', key) for key in COMMAND.outputs},
    contracts=COMMAND.outputs,
    checks=('apply',),
    summary=COMMAND.summary,
    description=COMMAND.description,
)
