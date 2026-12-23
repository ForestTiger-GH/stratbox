"""Build a qualified edition from a pinned, independently declared source scope."""

from stratbox.actions.model import GraphBody, MethodRef, ScenarioDefinition
from stratbox.actions.model.fulfillment import FulfillmentRule
from stratbox.actions.operations.wiki.product.build import DEFINITION as BUILD_EDITION
from stratbox.actions.operations.wiki.regional_mart.admit_inputs import DEFINITION as ADMIT_INPUTS
from stratbox.actions.operations.wiki.regional_mart.assemble import DEFINITION as ASSEMBLE_MATRIX
from stratbox.actions.operations.wiki.regional_mart.retain_bundle import DEFINITION as RETAIN_BUNDLE
from stratbox.actions.products.regional_mart.contracts import ROLES

_body = GraphBody((), {})

DEFINITION = ScenarioDefinition('scenario.regional_mart.pilot', inputs={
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
