"""Prepare the monthly KEP2 view once and retain each requested representation."""

from dataclasses import replace
from types import MappingProxyType

from stratbox.actions.commands._contracts import P
from stratbox.actions.operations.wiki.product.coverage import DEFINITION as COVERAGE
from stratbox.actions.operations.wiki.product.prepare import DEFINITION as PREPARE
from stratbox.actions.model import FulfillmentRule, GraphBody, MethodRef, ScenarioDefinition
from stratbox.actions.operations.delivery.artifact.materialize import DEFINITION as DELIVER
from stratbox.actions.operations.wiki.product.retain import DEFINITION as RETAIN
from stratbox.shared.data.expectations import MemberKey
from stratbox.shared.errors import ErrorRef

PRODUCT = 'rosstat.kep2.monthly'
FORMATS = MappingProxyType({
    'xlsx': 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
    'csv': 'text/csv',
})


def representation_key(format):
    return MemberKey('product_representation', PRODUCT, (('media_type', FORMATS[format]),))


DEFINITION = ScenarioDefinition('scenario.kep2.render', inputs={
    'dataset': PREPARE.inputs['dataset'],
    'destination': P('destination'),
    'expectation': COVERAGE.inputs['expectation'],
    **{f'{name}_destination': P('destination', required=False) for name in FORMATS},
}, outputs={
    **{name: replace(RETAIN.outputs['reference'], required=False) for name in FORMATS},
    **{f'{name}_receipt': replace(DELIVER.outputs['receipt'], required=False) for name in FORMATS},
    'coverage': COVERAGE.outputs['coverage'],
}, body=GraphBody((), {}), recipe=MethodRef('stratbox.actions.scenarios.kep2.recipe:render'),
    fulfillment=(FulfillmentRule('representations', 'retained', 'expectation', 'coverage',
                                 policy='allow_known_partial', controlled_ports=('coverage',)),),
    possible_calls=frozenset({PREPARE.id, RETAIN.id, COVERAGE.id, DELIVER.id}),
    recipe_bounds={'graph_nodes': 7},
    direct_errors=(ErrorRef('product.requirements_invalid'),),
    summary='Retain the requested KEP2 representations from one qualified monthly view.')
