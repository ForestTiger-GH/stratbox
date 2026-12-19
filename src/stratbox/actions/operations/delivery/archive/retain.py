"""operation.archive.retain: authored operation contract."""
from stratbox.actions.model import SourceBindingPolicy
from stratbox.actions.model.parameter_profiles import parameter_contracts
from stratbox.actions.model import Call, InputRef, MethodRef, OutputRef
from stratbox.actions.commands._contracts import P
from stratbox.actions.operations._builders import op
from stratbox.actions.commands.archive.pack import DEFINITION as COMMAND_ARCHIVE_PACK
from stratbox.actions.commands.artifact.commit import DEFINITION as COMMAND_ARTIFACT_COMMIT

DEFINITION = op(
    'operation.archive.retain',
    {
        **{'members': COMMAND_ARCHIVE_PACK.inputs['members'], 'destination': P('destination')},
        'named_destination': P('destination', required=False),
        'expected_destination': P('byte_identity', required=False),
        'expected': COMMAND_ARCHIVE_PACK.inputs['expected'],
    },
    (
        Call('pack', 'command.archive.pack', {'members': InputRef('members'), 'expected': InputRef('expected')}),
        Call(
            'save',
            'command.artifact.commit',
            {'material': OutputRef('pack', 'material'), 'destination': InputRef('destination')},
        ),
    ),
    {
        'reference': OutputRef('save', 'reference'),
        'manifest': OutputRef('pack', 'manifest'),
        'assessment': OutputRef('pack', 'assessment'),
        'receipt': OutputRef('save', 'receipt'),
        'coverage': OutputRef('pack', 'coverage'),
    },
    effects=('save',),
    recipe=MethodRef('stratbox.actions.operations.delivery.archive._recipe:archive'),
    contracts={
        **{
            'reference': COMMAND_ARTIFACT_COMMIT.outputs['reference'],
            'manifest': COMMAND_ARCHIVE_PACK.outputs['manifest'],
            'assessment': COMMAND_ARCHIVE_PACK.outputs['assessment'],
            'receipt': COMMAND_ARTIFACT_COMMIT.outputs['receipt'],
            'coverage': COMMAND_ARCHIVE_PACK.outputs['coverage'],
        },
        'delivery_receipt': P('receipt', required=False),
    },
    summary='Pack and retain an archive, with optional requested delivery.',
    description='Pack and retain an archive, with optional requested delivery.',
    parameters=parameter_contracts((
        'compression', 'max_bytes', 'max_member_bytes', 'max_members',
        'max_metadata_bytes', 'max_packed_bytes', 'max_unpacked_bytes', 'placement',
    )),
    possible_calls=frozenset(('command.archive.pack', 'command.artifact.commit', 'command.artifact.materialize')),
    source_binding=SourceBindingPolicy(
        asserted_inputs=('material', 'physical', 'tables'),
        identified_inputs=('dataset', 'view'),
        specialization_inputs=('dataset', 'view'),
    ),
    recipe_bounds={'graph_nodes': 64},
    direct_errors=(),
)
