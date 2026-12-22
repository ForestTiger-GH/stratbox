"""Submit a sealed group directly or encode a validated table exactly once."""
from dataclasses import replace

from stratbox.actions.commands.records.commit import DEFINITION as COMMIT
from stratbox.actions.operations.records.interpretation.encode import DEFINITION as ENCODE
from stratbox.actions.model import Call, Function, GraphBody, InputRef, MethodRef, OutputRef
from stratbox.actions.operations._builders import op
from stratbox.actions.operations._ports import case


_COMMON = {key: port for key, port in COMMIT.inputs.items() if key != 'group'}
_DATASET = {**_COMMON, 'dataset': ENCODE.inputs['dataset']}
_OUTPUTS = {key: OutputRef('commit', key) for key in COMMIT.outputs}


def _steps(dataset):
    group = OutputRef('encode', 'group') if dataset else InputRef('group')
    encode = (Call('encode', ENCODE.id, {k: InputRef(k) for k in ENCODE.inputs}),) if dataset else ()
    return (*encode, Call('commit', COMMIT.id, {'group': group, **{k: InputRef(k) for k in _COMMON}}))


def prepare(definition, values, parameters, record, catalog=None):
    return replace(definition, body=GraphBody(_steps('dataset' in values), _OUTPUTS, required_effects=('commit',)))


def _case(name, inputs, calls):
    return case(name, inputs, COMMIT.outputs, calls=calls, effects=('records.commit',), source=True,
                together=COMMIT.outputs, evidence=('receipt',),
                positions={'dataset': 'records', 'group': 'records', 'references': 'records'})


DEFINITION = op(
    'operation.records.retain',
    {**_COMMON, 'dataset': replace(_DATASET['dataset'], required=False),
     'group': replace(COMMIT.inputs['group'], required=False)},
    _steps(True), _OUTPUTS, contracts=COMMIT.outputs, effects=('commit',),
    recipe=MethodRef('stratbox.actions.operations.records.interpretation.retain:prepare'),
    recipe_bounds={'graph_nodes': 64}, possible_calls=frozenset((ENCODE.id, COMMIT.id)),
    function=Function.PERSISTENCE, transitions=(
        _case('dataset', _DATASET, (ENCODE.id, COMMIT.id)),
        _case('group', COMMIT.inputs, (COMMIT.id,))),
    summary=COMMIT.summary, description=COMMIT.description,
)
