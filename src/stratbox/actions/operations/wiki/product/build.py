"""Build a qualified immutable product edition without publishing its slot."""
from stratbox.actions.model import Call, InputRef, OutputRef
from stratbox.actions.operations._builders import op
from stratbox.actions.commands.release.assemble import DEFINITION as ASSEMBLE
from stratbox.actions.commands.product.qualify import DEFINITION as QUALIFY
from stratbox.actions.commands.product.seal import DEFINITION as SEAL

DEFINITION = op(
    'operation.product.build', ASSEMBLE.inputs,
    (Call('assemble', ASSEMBLE.id, {name: InputRef(name) for name in ASSEMBLE.inputs}),
     Call('qualify', QUALIFY.id, {'candidate': OutputRef('assemble', 'candidate')}),
     Call('seal', SEAL.id, {'candidate': OutputRef('assemble', 'candidate'),
                          'assessment': OutputRef('qualify', 'assessment')})),
    {'edition': OutputRef('seal', 'edition'), 'candidate': OutputRef('assemble', 'candidate'),
     'assessment': OutputRef('qualify', 'assessment'), 'manifest': OutputRef('assemble', 'manifest')},
    checks=('qualify',),
    contracts={**ASSEMBLE.outputs, **QUALIFY.outputs, **SEAL.outputs},
    summary='Assemble, qualify and seal the independently specified product edition.',
)
