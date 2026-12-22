"""Read all physical rows, or restore and validate a typed statistical dataset."""
from dataclasses import replace

from stratbox.actions.commands.observations.validate import DEFINITION as VALIDATE
from stratbox.actions.commands.records.open import DEFINITION as READ
from stratbox.actions.commands.records.reconstruct import DEFINITION as RESTORE
from stratbox.actions.model import Call, Function, GraphBody, InputRef, MethodRef, OutputRef
from stratbox.actions.operations._builders import op
from stratbox.actions.operations._ports import case


_EXTRA = {key: RESTORE.inputs[key] for key in ('profile', 'selection', 'purpose')}
_INPUTS = {**READ.inputs, **{k: replace(v, required=False) for k, v in _EXTRA.items()}}
_OUTPUTS = {k: replace(v, required=False) for k, v in {**READ.outputs, **RESTORE.outputs}.items()}
_READ = Call('read', READ.id, {key: InputRef(key) for key in READ.inputs})
_ROWS = {key: OutputRef('read', key) for key in READ.outputs}
_STEPS = (_READ,
          Call('restore', RESTORE.id, {**_ROWS, **{k: InputRef(k) for k in _EXTRA}}),
          Call('validate', VALIDATE.id, {'dataset': OutputRef('restore', 'dataset')}))
_RESULT = {'dataset': OutputRef('validate', 'dataset'), 'assessment': OutputRef('validate', 'assessment'),
           'losses': OutputRef('restore', 'losses')}


def prepare(definition, values, parameters, record, catalog=None):
    if 'profile' in values:
        return replace(definition, outputs=RESTORE.outputs,
                       body=GraphBody(_STEPS, _RESULT, ('read', 'validate')))
    return replace(definition, outputs=READ.outputs, body=GraphBody((_READ,), _ROWS, ('read',)))


DEFINITION = op(
    'operation.records.open', _INPUTS, (_READ,), _ROWS, contracts=_OUTPUTS, checks=('read',),
    recipe=MethodRef('stratbox.actions.operations.records.interpretation.open:prepare'),
    recipe_bounds={'graph_nodes': 64}, possible_calls=frozenset((READ.id, RESTORE.id, VALIDATE.id)),
    function=Function.EXTRACTION, transitions=(
        case('rows', READ.inputs, READ.outputs, calls=(READ.id,), checks=(READ.id,),
             positions={'material': 'records', 'rows': 'records'}, together=READ.outputs,
             source=True, evidence=('evidence',)),
        case('dataset', {**READ.inputs, **_EXTRA}, RESTORE.outputs,
             calls=(READ.id, RESTORE.id, VALIDATE.id), checks=(READ.id, VALIDATE.id),
             positions={'material': 'records', 'dataset': 'records'}, together=RESTORE.outputs,
             source=True, evidence=('assessment', 'losses'))),
    summary='Open a physical row page or a qualified dataset.',
    description='Select the dataset entrance with an explicit record profile and selection.',
)
