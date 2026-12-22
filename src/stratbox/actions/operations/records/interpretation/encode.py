"""Validate and encode one table with no managed write."""
from stratbox.actions.commands.records.validate import DEFINITION as VALIDATE
from stratbox.actions.commands.records.encode import DEFINITION as ENCODE
from stratbox.actions.model import Call, Function, InputRef, OutputRef
from stratbox.actions.operations._builders import op
from stratbox.actions.operations._ports import case


_INPUTS = {**ENCODE.inputs, 'dataset': VALIDATE.inputs['dataset']}


DEFINITION = op(
    'operation.records.encode', _INPUTS, (
        Call('validate', VALIDATE.id, {'dataset': InputRef('dataset'), 'profile': InputRef('profile')}),
        Call('encode', ENCODE.id, {'dataset': OutputRef('validate', 'dataset'),
             **{k: InputRef(k) for k in ENCODE.inputs if k != 'dataset'}})),
    {k: OutputRef('encode', k) for k in ENCODE.outputs}, checks=('validate',), contracts=ENCODE.outputs,
    function=Function.PROJECTION, transitions=(
        case('dataset', _INPUTS, ENCODE.outputs, calls=(VALIDATE.id, ENCODE.id),
             checks=(VALIDATE.id,), together=ENCODE.outputs, evidence=('descriptor',),
             source=True, positions={'dataset': 'records', 'group': 'records'}),),
    summary=ENCODE.summary, description=ENCODE.description,
)
