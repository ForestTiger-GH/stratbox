"""scenario.release.publish: authored scenario contract."""
from stratbox.actions.model import SourceBindingPolicy
from stratbox.actions.model.parameter_profiles import parameter_contracts
from stratbox.actions.model import Call, GraphBody, InputRef, OutputRef, ScenarioDefinition
from stratbox.actions.operations.release.publish import DEFINITION as OPERATION_RELEASE_PUBLISH

DEFINITION = ScenarioDefinition(
    'scenario.release.publish',
    inputs=OPERATION_RELEASE_PUBLISH.inputs,
    outputs=OPERATION_RELEASE_PUBLISH.outputs,
    body=GraphBody(
        (
            Call(
                'release',
                'operation.release.publish',
                {'members': InputRef('members'), 'expected_token': InputRef('expected_token')},
            ),
        ),
        {'manifest': OutputRef('release', 'manifest'), 'receipt': OutputRef('release', 'receipt')},
        required_completions=('release',),
    ),
    summary='Publish the complete accepted release as one scenario obligation.',
    description='Publish the complete accepted release as one scenario obligation.',
    parameters=parameter_contracts(()),
    source_binding=SourceBindingPolicy(
        asserted_inputs=('material', 'physical', 'tables'),
        identified_inputs=('dataset', 'view'),
        specialization_inputs=('dataset', 'view'),
    ),
    direct_errors=(),
)
