"""Public assessment and evidence for source-aware alignment."""
from dataclasses import replace

from stratbox.actions.commands.observations.align import DEFINITION as COMMAND
from stratbox.actions.model import Call, GraphBody, InputRef, MethodRef, OutputRef
from stratbox.actions.operations._builders import op


_STEP = Call('align', COMMAND.id, {'dataset': InputRef('dataset')})
_OUTPUTS = {key: OutputRef('align', key) for key in COMMAND.outputs}


def prepare(definition, values, parameters, record, catalog=None):
    if getattr(record, 'statistical_service', None) and 'command.observations.standardise' in record.commands:
        return definition
    outputs = {key: COMMAND.outputs[key] for key in ('dataset', 'assessment')}
    return replace(definition, outputs=outputs,
                   body=GraphBody((_STEP,), {key: _OUTPUTS[key] for key in outputs}))


DEFINITION = op(
    'operation.observations.align', COMMAND.inputs, (_STEP,), _OUTPUTS, contracts=COMMAND.outputs,
    recipe=MethodRef('stratbox.actions.operations.records.harmonisation.observations:prepare'),
    recipe_bounds={'graph_nodes': 64}, possible_calls=frozenset((COMMAND.id,)),
    parameters=COMMAND.parameters, source_binding=COMMAND.source_binding,
    summary='Assess correspondence and return qualified statistical observations.',
)
