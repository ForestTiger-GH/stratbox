"""Recover the physical DBF table from its verified technical pair."""
from stratbox.actions.commands.readables.restore_dbf import DEFINITION as COMMAND
from stratbox.actions.model import Call, InputRef, OutputRef
from stratbox.actions.operations._builders import op


DEFINITION = op(
    'operation.readables.restore_dbf',
    COMMAND.inputs,
    (Call('apply', COMMAND.id, {key: InputRef(key) for key in COMMAND.inputs}),),
    {key: OutputRef('apply', key) for key in COMMAND.outputs},
    contracts=COMMAND.outputs,
    checks=('apply',),
    summary=COMMAND.summary,
    description=COMMAND.description,
)
