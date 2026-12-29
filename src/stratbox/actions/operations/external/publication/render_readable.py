"""Only an admitted ID can start the document request."""
from stratbox.actions.commands.publication.render_readable import DEFINITION as RENDER
from stratbox.actions.commands.publication.state.read import DEFINITION as STATE
from stratbox.actions.commands._contracts import P
from stratbox.actions.model import Call, Function, InputRef, OutputRef
from stratbox.actions.operations._builders import op
from stratbox.actions.operations._ports import case

_INPUTS = {'issue': P('issue', str)}
_SELECTED = OutputRef('state', 'selection')
DEFINITION = op('operation.publication.render_readable', _INPUTS, (
    Call('state', STATE.id, {'issue': InputRef('issue')}),
    Call('request', 'command.request.prepare', {'selection': _SELECTED}, {'role': 'asset'}),
    Call('fetch', 'command.material.fetch', {'request': OutputRef('request', 'request')},
         {'placement': 'buffered'}),
    Call('render', RENDER.id, {'selection': _SELECTED, 'material': OutputRef('fetch', 'material')})),
    {'document': OutputRef('render', 'document')}, contracts=RENDER.outputs,
    function=Function.CONVERSION, transitions=(
        case('default', _INPUTS, RENDER.outputs, source=True, calls=(STATE.id, RENDER.id),
             effects=('network.read',)),),
    summary='Fetch one admitted release and verify the fidelity of its Markdown.',
    description='Fetch one admitted release and verify the fidelity of its Markdown.',
)
