"""Build a regional edition without acquisition, parsing originals or publishing files."""

from stratbox.actions.model import Call, GraphBody, InputRef, OutputRef, ScenarioDefinition
from stratbox.actions.operations.wiki.marts.regional import DEFINITION as PROJECT

DEFINITION = ScenarioDefinition('scenario.regional_mart.build',
    inputs=PROJECT.inputs, outputs=PROJECT.outputs,
    body=GraphBody((Call('project', PROJECT.id, {key: InputRef(key) for key in PROJECT.inputs}),),
                   {key: OutputRef('project', key) for key in PROJECT.outputs}),
    summary=PROJECT.summary)
