"""Prepare independently requested members and publish a qualified edition."""
from dataclasses import replace
from stratbox.actions.model import CascadeDefinition, GraphBody, MethodRef
from stratbox.actions.commands._contracts import P
from stratbox.actions.commands.release.assemble import DEFINITION as ASSEMBLE
from stratbox.actions.operations.wiki.product.build import DEFINITION as BUILD
from stratbox.actions.scenarios.release.publish import DEFINITION as PUBLISH
from stratbox.actions.scenarios._manifest import DEFINITIONS as SCENARIOS
from stratbox.shared.errors import ErrorRef

DEFINITION = CascadeDefinition(
    'cascade.analysis.release',
    inputs={**ASSEMBLE.inputs,
        'members': replace(ASSEMBLE.inputs['members'], required=False),
        'member_requests': P('product_member_requests', tuple, required=False),
        **{name: port for name, port in PUBLISH.inputs.items() if name != 'edition'}},
    outputs={**BUILD.outputs, **PUBLISH.outputs,
             'results': P('result_collection', tuple), 'outcomes': P('unit_outcomes', tuple)},
    body=GraphBody(()),
    recipe=MethodRef('stratbox.actions.cascades.analysis._recipe:analysis_release'),
    possible_calls=frozenset(item.id for item in SCENARIOS),
    recipe_bounds={'graph_nodes': 10002, 'map_items': 1000, 'collect_items': 1000},
    summary='Build exact members from explicit branches and publish their independently qualified edition.',
    direct_errors=tuple(ErrorRef(code) for code in (
        'product.member_invalid', 'product.requirements_invalid', 'product.definition_mismatch',
        'product.capacity_exceeded', 'cascade.members_required', 'cascade.scenario_required',
        'recipe.member_limit',
    )),
)
