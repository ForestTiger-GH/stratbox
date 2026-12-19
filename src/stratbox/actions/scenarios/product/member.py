"""Require exact member formation as an independently diagnosable scenario."""
from stratbox.actions.model import Call, GraphBody, InputRef, OutputRef, ScenarioDefinition
from stratbox.actions.operations.wiki.product.member import DEFINITION as MEMBER

DEFINITION = ScenarioDefinition(
    'scenario.product.member', inputs=MEMBER.inputs, outputs=MEMBER.outputs,
    body=GraphBody((Call('member', MEMBER.id, {name: InputRef(name) for name in MEMBER.inputs}),),
        {name: OutputRef('member', name) for name in MEMBER.outputs}, required_completions=('member',)),
    summary='Require formation, immutable retention and exact binding of one requested product member.',
)
