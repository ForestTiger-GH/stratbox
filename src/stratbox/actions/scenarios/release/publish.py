"""Publish the exact qualified edition as one scenario obligation."""
from stratbox.actions.model import Call, GraphBody, InputRef, OutputRef, ScenarioDefinition
from stratbox.actions.operations.wiki.release.publish import DEFINITION as PUBLISH

DEFINITION = ScenarioDefinition(
    'scenario.release.publish', inputs=PUBLISH.inputs, outputs=PUBLISH.outputs,
    body=GraphBody((Call('release', PUBLISH.id, {name: InputRef(name) for name in PUBLISH.inputs}),),
        {name: OutputRef('release', name) for name in PUBLISH.outputs},
        required_completions=('release',)),
    summary='Require the committed publication of the explicitly selected product edition.',
)
