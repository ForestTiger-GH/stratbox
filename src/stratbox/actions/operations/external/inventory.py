"""Inspect local presence, optionally adding a separately qualified processing decision."""
from dataclasses import replace

from stratbox.actions.commands.inventory.inspect import DEFINITION as INSPECT
from stratbox.actions.commands.processing.assess import DEFINITION as ASSESS
from stratbox.actions.commands.source.state.read import DEFINITION as READ
from stratbox.actions.model import Call, Function, GraphBody, InputRef, MethodRef, OutputRef
from stratbox.actions.operations._assessment import COMMON, JOURNAL, RESULT, assessment_steps
from stratbox.actions.operations._builders import op
from stratbox.actions.operations._ports import case
from stratbox.shared.data.processing import ProcessingGoal
from stratbox.shared.errors import StratboxValueError


_INSPECT = Call('inspect', INSPECT.id, {key: InputRef(key) for key in INSPECT.inputs})
_LOCAL = {key: OutputRef('inspect', key) for key in INSPECT.outputs}
_OUTPUTS = {**INSPECT.outputs, **ASSESS.outputs}
_INPUTS = {**ASSESS.inputs, **JOURNAL}
_EVIDENCE = ('coverage', 'verification_needed')


def prepare(definition, values, parameters, record, catalog=None):
    if 'goal' not in values:
        return replace(definition, outputs=INSPECT.outputs, body=GraphBody((_INSPECT,), _LOCAL, ('inspect',)))
    # An index entry is not a publisher observation. Both cuts must cover the same goal.
    goal, query = values['goal'], values['query']
    journal = 'state' not in values
    keys = values['keys'] if journal else values['state'].keys
    if (not isinstance(goal, ProcessingGoal) or goal.key.source_id != query.get('target')
            or goal.key.asset_id != query.get('asset')
            or tuple(query.get('issues', ())) != ((goal.key.issue_id,) if goal.key.issue_id else ())
            or tuple(keys) != (goal.key,)):
        raise StratboxValueError('processing.observation_scope_conflict')
    body = GraphBody((_INSPECT, *assessment_steps(journal)), {**_LOCAL, **RESULT}, ('inspect', 'assess'))
    return replace(definition, outputs=_OUTPUTS, body=body)


DEFINITION = op(
    'operation.inventory.inspect',
    {**INSPECT.inputs, **{key: replace(port, required=False) for key, port in _INPUTS.items()}},
    (_INSPECT,), _LOCAL, checks=('inspect',),
    contracts={**INSPECT.outputs, **{key: replace(port, required=False) for key, port in ASSESS.outputs.items()}},
    recipe=MethodRef('stratbox.actions.operations.external.inventory:prepare'),
    recipe_bounds={'graph_nodes': 64}, possible_calls=frozenset((INSPECT.id, READ.id, ASSESS.id)),
    function=Function.DISCOVERY, transitions=(
        case('local', INSPECT.inputs, INSPECT.outputs, calls=(INSPECT.id,), checks=(INSPECT.id,),
             source=True, together=INSPECT.outputs, evidence=_EVIDENCE),
        case('state', {**INSPECT.inputs, **ASSESS.inputs}, _OUTPUTS, calls=(INSPECT.id, ASSESS.id),
             checks=(INSPECT.id, ASSESS.id), source=True, together=_OUTPUTS, evidence=_EVIDENCE),
        case('journal', {**INSPECT.inputs, **COMMON, **JOURNAL}, _OUTPUTS,
             calls=(INSPECT.id, READ.id, ASSESS.id), checks=(INSPECT.id, ASSESS.id),
             source=True, together=_OUTPUTS, evidence=_EVIDENCE)),
    summary=INSPECT.summary, description=INSPECT.description,
)
