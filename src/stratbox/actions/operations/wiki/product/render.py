"""Render and verify a transient product from records or an already prepared view."""
from dataclasses import replace

from stratbox.actions.commands.product.render import DEFINITION as RENDER
from stratbox.actions.commands.product.verify import DEFINITION as VERIFY
from stratbox.actions.model import (
    Call, Function, GraphBody, InputRef, MethodRef, OutputRef, TargetRelation, TargetSelector,
)
from stratbox.actions.operations._builders import op
from stratbox.actions.operations._ports import case
from stratbox.actions.operations.wiki.product.prepare import DEFINITION as PREPARE


def _steps(from_records):
    view = OutputRef('prepare', 'view') if from_records else InputRef('view')
    prefix = (Call('prepare', PREPARE.id, {'dataset': InputRef('dataset')}),) if from_records else ()
    return (*prefix, Call('render', RENDER.id, {'view': view}),
            Call('verify', VERIFY.id, {'view': view, 'product': OutputRef('render', 'product')}))


def prepare(definition, values, parameters, record, catalog=None):
    return replace(definition, body=GraphBody(_steps('dataset' in values), _OUTPUTS, ('verify',)))


def _case(key, port):
    result = case(key, {key: port}, VERIFY.outputs,
                  calls=tuple(step.action_id for step in _steps(key == 'dataset')),
                  checks=(VERIFY.id,), together=VERIFY.outputs, evidence=('assessment',),
                  positions={'dataset': 'records', 'view': 'wiki', 'representation': 'wiki'})
    need, = result.needs
    relation = TargetRelation.OPERAND if key == 'dataset' else TargetRelation.PRODUCT
    return replace(result, selector=TargetSelector(('product',)),
                   needs=(replace(need, target_relation=relation, use='projection'),))


_INPUTS = {**PREPARE.inputs, **RENDER.inputs}
_OUTPUTS = {name: OutputRef('verify', name) for name in VERIFY.outputs}
DEFINITION = op(
    'operation.product.render',
    {key: replace(port, required=False) for key, port in _INPUTS.items()},
    _steps(True), _OUTPUTS, checks=('verify',), contracts=VERIFY.outputs,
    recipe=MethodRef('stratbox.actions.operations.wiki.product.render:prepare'),
    recipe_bounds={'graph_nodes': 64},
    possible_calls=frozenset((PREPARE.id, RENDER.id, VERIFY.id)),
    function=Function.PROJECTION, transitions=tuple(_case(key, port) for key, port in _INPUTS.items()),
    summary='Return verified bytes and assessment without publication or retention.',
)
