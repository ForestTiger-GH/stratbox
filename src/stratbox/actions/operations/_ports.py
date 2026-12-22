"""Declare the ports and proof of one executable graph alternative."""
from stratbox.actions.model import (
    Bounds, Disposition, Need, Obligation, Produces, TargetSelector, Transition, Trigger,
)


def case(name, inputs, outputs, *, calls, checks=(), effects=(), positions=None, source=False,
         together=(), mandatory=(), evidence=()):
    positions = positions or {}
    needs = []
    for key, port in inputs.items():
        required = port.required or key in mandatory
        needs.append(Need(key, port.type_id, positions.get(key), required=required,
                          cardinality=Bounds(int(required), 1_000_000 if port.collection else 1)))
    produces = tuple(Produces(key, port.type_id, positions.get(key), key if positions.get(key) else None,
                              ('evidence',) if key in evidence else ('return', 'input'),
                              required=port.required or key in together)
                     for key, port in outputs.items())
    return Transition(name, tuple(needs), produces, body_case=name,
                      together=(tuple(together),) if together else (),
                      obligations=tuple(Obligation(key, Trigger.ALWAYS, Disposition.RETURN, 'acceptance')
                                        for key in evidence if outputs[key].required or key in together),
                      required_calls=tuple(calls), required_checks=tuple(checks),
                      allowed_effects=tuple(effects),
                      selector=TargetSelector(('source', 'feed')) if source else None)
