"""Check a rendition before committing it to an explicit artifact destination."""
from dataclasses import replace
from stratbox.actions.commands.artifact.commit import DEFINITION as SAVE
from stratbox.actions.commands.readables.open import DEFINITION as VERIFY
from stratbox.actions.model import Call, Function, InputRef, OutputRef
from stratbox.actions.operations._builders import op
from stratbox.actions.operations._ports import case

_INPUTS = {**VERIFY.inputs, 'review': replace(VERIFY.inputs['review'], required=True),
           'destination': replace(SAVE.inputs['destination'], required=True)}
_OUTPUTS = {**SAVE.outputs, 'evidence': VERIFY.outputs['evidence']}
DEFINITION = op(
    'operation.readables.retain', _INPUTS,
    (Call('verify', VERIFY.id, {key: InputRef(key) for key in VERIFY.inputs}, {'use': 'retention'}),
     Call('save', SAVE.id, {'material': OutputRef('verify', 'publication'),
                            'destination': InputRef('destination')})),
    {**{k: OutputRef('save', k) for k in SAVE.outputs}, 'evidence': OutputRef('verify', 'evidence')},
    contracts=_OUTPUTS, effects=('save',), checks=('verify',),
    function=Function.PERSISTENCE, transitions=(
        case('default', _INPUTS, _OUTPUTS, calls=(VERIFY.id, SAVE.id), checks=(VERIFY.id,),
             effects=('storage.write',), source=True,
             positions={'publication': 'readables', 'reference': 'readables'},
             together=_OUTPUTS, evidence=('evidence', 'receipt')),),
    summary='Retain one verified rendition.',
    description='Bind the retained bytes to a source, model and review result.',
)
