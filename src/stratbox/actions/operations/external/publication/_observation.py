"""The observation graph never exposes an overridable material or baseline."""
from stratbox.actions.commands.publication.record import DEFINITION as RECORD
from stratbox.actions.commands.publication.state.read import DEFINITION as STATE
from stratbox.actions.model import Call, Function, InputRef, OutputRef
from stratbox.actions.operations._builders import op
from stratbox.actions.operations._ports import case


def observation(name, *, pages, summary):
    inputs = {'options': STATE.inputs['options']} if pages else {}
    state = Call('state', STATE.id, {key: InputRef(key) for key in inputs})
    check_inputs = {'baseline': OutputRef('state', 'baseline')}
    if pages:
        check_inputs['query'] = OutputRef('state', 'query')
    check = Call('check', 'operation.source.check', check_inputs)
    record = Call('record', RECORD.id, {
        'state': OutputRef('state', 'state'), 'listing': OutputRef('check', 'listing'),
        'selection': OutputRef('check', 'selection'), 'assessment': OutputRef('check', 'assessment')})
    return op(name, inputs, (state, check, record), {'decision': OutputRef('record', 'decision')},
        effects=('record',), contracts=RECORD.outputs, function=Function.DISCOVERY,
        transitions=(case('default', inputs, RECORD.outputs, source=True, calls=(STATE.id, RECORD.id),
                          effects=('network.read', 'publication.record')),), summary=summary, description=summary)
