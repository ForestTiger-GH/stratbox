"""Inspect a bounded local inventory with no publisher access."""
from stratbox.actions.commands.inventory.inspect import DEFINITION as INSPECT
from stratbox.actions.model import Call, Function, InputRef, OutputRef
from stratbox.actions.operations._builders import op
from stratbox.actions.operations._ports import case


DEFINITION = op(
    'operation.inventory.inspect', INSPECT.inputs,
    (Call('inspect', INSPECT.id, {key: InputRef(key) for key in INSPECT.inputs}),),
    {key: OutputRef('inspect', key) for key in INSPECT.outputs}, contracts=INSPECT.outputs,
    function=Function.DISCOVERY, checks=('inspect',),
    transitions=(case('local', INSPECT.inputs, INSPECT.outputs, calls=(INSPECT.id,), checks=(INSPECT.id,),
                      source=True, together=INSPECT.outputs, evidence=('coverage', 'verification_needed')),),
    summary=INSPECT.summary, description=INSPECT.description,
)
