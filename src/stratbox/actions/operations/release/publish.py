"""operation.release.publish: authored operation contract."""
from stratbox.actions.model import SourceBindingPolicy
from stratbox.actions.model.parameter_profiles import parameter_contracts
from stratbox.actions.model import Call, InputRef, OutputRef
from stratbox.actions.commands._contracts import P
from stratbox.actions.operations._builders import op
from stratbox.actions.commands.release.assemble import DEFINITION as COMMAND_RELEASE_ASSEMBLE
from stratbox.actions.commands.release.publish import DEFINITION as COMMAND_RELEASE_PUBLISH

DEFINITION = op(
    'operation.release.publish',
    {'members': COMMAND_RELEASE_ASSEMBLE.inputs['members'], 'expected_token': P('state_token', required=False)},
    (
        Call('assemble', 'command.release.assemble', {'members': InputRef('members')}),
        Call(
            'publish',
            'command.release.publish',
            {'manifest': OutputRef('assemble', 'manifest'), 'expected_token': InputRef('expected_token')},
        ),
    ),
    {'manifest': OutputRef('assemble', 'manifest'), 'receipt': OutputRef('publish', 'receipt')},
    effects=('publish',),
    contracts={
        'manifest': COMMAND_RELEASE_ASSEMBLE.outputs['manifest'],
        'receipt': COMMAND_RELEASE_PUBLISH.outputs['receipt'],
    },
    summary='Assemble and publish an accepted release under its destination precondition.',
    description='Assemble and publish an accepted release under its destination precondition.',
    parameters=parameter_contracts(()),
    source_binding=SourceBindingPolicy(
        asserted_inputs=('material', 'physical', 'tables'),
        identified_inputs=('dataset', 'view'),
        specialization_inputs=('dataset', 'view'),
    ),
    direct_errors=(),
)
