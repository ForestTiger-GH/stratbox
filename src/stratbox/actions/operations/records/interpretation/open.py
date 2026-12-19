"""Read and qualify a complete record member for a specific use."""
from stratbox.actions.commands.records.open import DEFINITION as COMMAND
from stratbox.actions.model import Call, InputRef, OutputRef
from stratbox.actions.operations._builders import op


DEFINITION = op(
    'operation.records.open',
    COMMAND.inputs,
    (Call('apply', COMMAND.id, {key: InputRef(key) for key in COMMAND.inputs}),),
    {key: OutputRef('apply', key) for key in COMMAND.outputs},
    contracts=COMMAND.outputs,
    checks=('apply',),
    summary=COMMAND.summary,
    description=COMMAND.description,
)
