"""publication.transcribe — explicit transcription evidence."""
from stratbox.actions.commands.publication.transcribe import DEFINITION as COMMAND
from stratbox.actions.model import Call, Function, InputRef, OutputRef
from stratbox.actions.operations._builders import op
from stratbox.actions.operations._ports import case

DEFINITION = op(
    'operation.publication.transcribe', COMMAND.inputs,
    (Call('apply', COMMAND.id, {key: InputRef(key) for key in COMMAND.inputs}),),
    {key: OutputRef('apply', key) for key in COMMAND.outputs}, contracts=COMMAND.outputs,
    function=Function.CONVERSION, transitions=(
        case('default', COMMAND.inputs, COMMAND.outputs, calls=(COMMAND.id,), source=True,
             positions={'material': 'originals', 'publication': 'readables'},
             together=COMMAND.outputs, evidence=('evidence',)),),
    summary=COMMAND.summary, description=COMMAND.description,
)
