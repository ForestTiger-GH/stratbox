"""Render, retain and exactly bind one independently declared product member."""
from stratbox.actions.commands._contracts import DATASET, P
from stratbox.actions.model import Call, InputRef, MethodRef, OutputRef
from stratbox.actions.operations._builders import op
from stratbox.actions.operations.wiki.product.retain import DEFINITION as RETAIN
from stratbox.actions.commands.product.bind import DEFINITION as BIND
from stratbox.shared.errors import ErrorRef

DEFINITION = op(
    'operation.product.member',
    {'dataset': DATASET, 'key': BIND.inputs['key'], 'profile': BIND.inputs['profile'],
     'destination': P('destination', str)},
    (Call('retain', RETAIN.id, {'dataset': InputRef('dataset'), 'destination': InputRef('destination')}),
     Call('bind', BIND.id, {'content': InputRef('dataset'),
        'representation': OutputRef('retain', 'product'), 'reference': OutputRef('retain', 'reference'),
        'key': InputRef('key'), 'profile': InputRef('profile')})),
    {'member': OutputRef('bind', 'member'), 'reference': OutputRef('retain', 'reference')},
    effects=('retain',), contracts={'member': BIND.outputs['member'], 'reference': RETAIN.outputs['reference']},
    recipe=MethodRef('stratbox.actions.operations.wiki.product._recipe:member'),
    recipe_bounds={'graph_nodes': 2},
    direct_errors=(ErrorRef('product.member_invalid'),),
    summary='Retain a requested representation and bind its exact logical product member.',
)
