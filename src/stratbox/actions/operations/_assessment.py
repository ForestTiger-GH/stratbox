"""Shared state and journal entrances for processing and local inspection."""
from stratbox.actions.commands.processing.assess import DEFINITION as ASSESS
from stratbox.actions.commands.source.state.read import DEFINITION as READ
from stratbox.actions.model import Call, InputRef, OutputRef


JOURNAL = {key: port for key, port in READ.inputs.items() if key != 'max_bytes'}
JOURNAL['journal_max_bytes'] = READ.inputs['max_bytes']
COMMON = {key: port for key, port in ASSESS.inputs.items() if key != 'state'}
RESULT = {key: OutputRef('assess', key) for key in ASSESS.outputs}


def assessment_steps(journal):
    state = OutputRef('read', 'state') if journal else InputRef('state')
    read = (Call('read', READ.id, {
        key: InputRef('journal_max_bytes' if key == 'max_bytes' else key) for key in READ.inputs}),) if journal else ()
    return (*read, Call('assess', ASSESS.id, {**{k: InputRef(k) for k in COMMON}, 'state': state}))
