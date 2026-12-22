"""Apply the requested property closure as a single qualified operation."""
from stratbox.actions.commands.observations.standardise import DEFINITION as COMMAND
from stratbox.actions.model import Call, InputRef, OutputRef
from stratbox.actions.operations._builders import op


DEFINITION = op(
    'operation.observations.standardise', COMMAND.inputs,
    (Call('apply', COMMAND.id, {'dataset': InputRef('dataset')}),),
    {key: OutputRef('apply', key) for key in COMMAND.outputs}, contracts=COMMAND.outputs,
    parameters=COMMAND.parameters, source_binding=COMMAND.source_binding,
    summary='Add and prove only the requested statistical properties and their dependencies.',
)
