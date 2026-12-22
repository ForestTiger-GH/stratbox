"""Make a processing decision against a supplied or explicitly read journal cut."""
from dataclasses import replace
from stratbox.actions.commands.processing.assess import DEFINITION as ASSESS
from stratbox.actions.commands.source.state.read import DEFINITION as READ
from stratbox.actions.model import Function, GraphBody, MethodRef
from stratbox.actions.operations._assessment import COMMON, JOURNAL, RESULT, assessment_steps
from stratbox.actions.operations._builders import op
from stratbox.actions.operations._ports import case


def prepare(definition, values, parameters, record, catalog=None):
    journal = 'state' not in values
    return replace(definition, body=GraphBody(assessment_steps(journal), RESULT, ('assess',)))


DEFINITION = op(
    'operation.processing.assess',
    {**COMMON, **{k: replace(v, required=False) for k, v in
                   dict(JOURNAL, state=ASSESS.inputs['state']).items()}},
    assessment_steps(True), RESULT, contracts=ASSESS.outputs, checks=('assess',),
    recipe=MethodRef('stratbox.actions.operations.external.processing:prepare'),
    recipe_bounds={'graph_nodes': 64}, possible_calls=frozenset((ASSESS.id, READ.id)),
    function=Function.VALIDATION, transitions=(
        case('state', ASSESS.inputs, ASSESS.outputs, calls=(ASSESS.id,),
             checks=(ASSESS.id,), together=ASSESS.outputs),
        case('journal', {**COMMON, **JOURNAL}, ASSESS.outputs, calls=(READ.id, ASSESS.id),
             checks=(ASSESS.id,), together=ASSESS.outputs)),
    summary=ASSESS.summary, description=ASSESS.description,
)
