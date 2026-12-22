"""Make a processing decision against a supplied or explicitly read journal cut."""
from dataclasses import replace
from stratbox.actions.commands.processing.assess import DEFINITION as ASSESS
from stratbox.actions.commands.source.state.read import DEFINITION as READ
from stratbox.actions.model import Call, Function, GraphBody, InputRef, MethodRef, OutputRef
from stratbox.actions.operations._builders import op
from stratbox.actions.operations._ports import case


_JOURNAL = {key: port for key, port in READ.inputs.items() if key != 'max_bytes'}
_COMMON = {key: port for key, port in ASSESS.inputs.items() if key != 'state'}
_RESULT = {key: OutputRef('assess', key) for key in ASSESS.outputs}


def _steps(journal):
    state = OutputRef('read', 'state') if journal else InputRef('state')
    read = (Call('read', READ.id, {key: InputRef(key) for key in READ.inputs}),) if journal else ()
    return (*read, Call('assess', ASSESS.id, {**{k: InputRef(k) for k in _COMMON}, 'state': state}))


def prepare(definition, values, parameters, record, catalog=None):
    journal = 'state' not in values
    return replace(definition, body=GraphBody(_steps(journal), _RESULT, ('assess',)))


DEFINITION = op(
    'operation.processing.assess',
    {**_COMMON, **{k: replace(v, required=False) for k, v in
                   dict(_JOURNAL, state=ASSESS.inputs['state']).items()}},
    _steps(True), _RESULT, contracts=ASSESS.outputs, checks=('assess',),
    recipe=MethodRef('stratbox.actions.operations.external.processing:prepare'),
    recipe_bounds={'graph_nodes': 64}, possible_calls=frozenset((ASSESS.id, READ.id)),
    function=Function.VALIDATION, transitions=(
        case('state', ASSESS.inputs, ASSESS.outputs, calls=(ASSESS.id,),
             checks=(ASSESS.id,), together=ASSESS.outputs),
        case('journal', {**_COMMON, **_JOURNAL}, ASSESS.outputs, calls=(READ.id, ASSESS.id),
             checks=(ASSESS.id,), together=ASSESS.outputs)),
    summary=ASSESS.summary, description=ASSESS.description,
)
