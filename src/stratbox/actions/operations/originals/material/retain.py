"""Retention is a sibling consumer of the same accepted input as a decoder."""
from dataclasses import replace
from stratbox.actions.commands.artifact.commit import DEFINITION as COMMIT
from stratbox.actions.model import Call, Function, InputRef, OutputRef
from stratbox.actions.operations._builders import op
from stratbox.actions.operations._ports import case
from stratbox.shared.data.materials.attribution import IdentifiedMaterial


_INPUTS = {'material': replace(COMMIT.inputs['material'], value_type=IdentifiedMaterial),
           'destination': replace(COMMIT.inputs['destination'], required=True)}
DEFINITION = op(
    'operation.originals.retain', _INPUTS,
    (Call('save', COMMIT.id, {k: InputRef(k) for k in _INPUTS}),),
    {k: OutputRef('save', k) for k in COMMIT.outputs}, contracts=COMMIT.outputs, effects=('save',),
    function=Function.PERSISTENCE, transitions=(
        case('material', _INPUTS, COMMIT.outputs, calls=(COMMIT.id,), effects=('storage.write',),
             source=True, positions={'material': 'originals', 'reference': 'originals'},
             together=COMMIT.outputs, evidence=('receipt',)),),
    summary='Retain identified original bytes under an authorised destination.',
    description='Commit a supplied occurrence with its provenance without a second acquisition or parse.',
)
