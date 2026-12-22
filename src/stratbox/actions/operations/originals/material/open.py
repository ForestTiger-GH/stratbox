"""Open one immutable occurrence under its provider scope and attribution."""
from stratbox.actions.commands._contracts import P
from stratbox.actions.commands.material.identify import DEFINITION as IDENTIFY
from stratbox.actions.commands.material.inspect import DEFINITION as INSPECT
from stratbox.actions.commands.material.read import DEFINITION as READ
from stratbox.actions.model import Call, Function, InputRef, OutputRef
from stratbox.actions.operations._builders import op
from stratbox.actions.operations._ports import case
from stratbox.shared.data.materials.carriers import ImmutableMaterialRef


_INPUTS = {'reference': P('artifact', ImmutableMaterialRef), 'claim': IDENTIFY.inputs['claim']}
_OUTPUTS = {**IDENTIFY.outputs, 'inspection': INSPECT.outputs['inspection'],
            'evidence': READ.outputs['evidence']}
_MATERIAL = OutputRef('read', 'material')
_EVIDENCE = OutputRef('read', 'evidence')
_INSPECTION = OutputRef('inspect', 'inspection')
_CALLS = (READ.id, INSPECT.id, IDENTIFY.id)
DEFINITION = op(
    'operation.originals.open', _INPUTS, (
        Call('read', READ.id, {'location': InputRef('reference')}),
        Call('inspect', INSPECT.id, {'material': _MATERIAL}),
        Call('identify', IDENTIFY.id, {'material': _MATERIAL, 'inspection': _INSPECTION,
                                      'evidence': _EVIDENCE, 'claim': InputRef('claim')},
             parameters={'claim_from_pin': True})),
    {'material': OutputRef('identify', 'material'), 'assessment': OutputRef('identify', 'assessment'),
     'inspection': _INSPECTION, 'evidence': _EVIDENCE}, contracts=_OUTPUTS, checks=('inspect', 'identify'),
    function=Function.ACQUISITION, transitions=(
        case('pinned', _INPUTS, _OUTPUTS, calls=_CALLS, checks=_CALLS[1:], source=True,
             positions={'reference': 'originals', 'material': 'originals'},
             together=('material', 'inspection', 'evidence'), evidence=('inspection', 'evidence')),),
    summary='Verify and identify an immutable original.',
    description='Read one exact receipt, check its bytes and source evidence and return a reusable carrier.',
)
