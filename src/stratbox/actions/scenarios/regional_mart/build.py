"""Build a qualified edition from a pinned, independently declared source scope."""

from stratbox.actions.model import GraphBody, MethodRef, ScenarioDefinition
from stratbox.actions.model.fulfillment import FulfillmentRule
from stratbox.actions.operations.product.build import DEFINITION as BUILD_EDITION
from stratbox.actions.operations.regional_mart.build import ADMIT_INPUTS, ASSEMBLE_MATRIX, RETAIN_BUNDLE
from stratbox.actions.products.regional_mart.profile import ROLES

_body = GraphBody((), {})

DEFINITION = ScenarioDefinition('scenario.regional_mart.build', inputs={
    **ADMIT_INPUTS.inputs,
    **{name: port for name, port in ASSEMBLE_MATRIX.inputs.items() if name != 'snapshot'},
    'allow_partial': RETAIN_BUNDLE.inputs['allow_partial'], 'requirements': BUILD_EDITION.inputs['requirements'],
}, outputs={
    'assessment': ASSEMBLE_MATRIX.outputs['assessment'], 'dataset': ASSEMBLE_MATRIX.outputs['dataset'],
    'observed_coordinates': ASSEMBLE_MATRIX.outputs['observed_coordinates'],
    'edition': BUILD_EDITION.outputs['edition'],
    **{name: RETAIN_BUNDLE.outputs[name] for name in (*ROLES, 'index')},
}, body=_body, recipe=MethodRef('stratbox.actions.scenarios.regional_mart.recipe:build'),
    fulfillment=(FulfillmentRule('regional-observations', 'accepted', 'expectation', 'observed_coordinates'),),
    possible_calls=frozenset({ADMIT_INPUTS.id, ASSEMBLE_MATRIX.id, RETAIN_BUNDLE.id, BUILD_EDITION.id}),
    recipe_bounds={'graph_nodes': 5}, summary='Build a qualified regional edition with three exact XLSX projections.')
