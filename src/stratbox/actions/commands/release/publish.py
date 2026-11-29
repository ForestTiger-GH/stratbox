"""command.release.publish: authored command contract."""
from stratbox.actions.model import SourceBindingPolicy
from stratbox.actions.model.parameter_profiles import parameter_contracts
from stratbox.shared.errors import ErrorRef
from stratbox.actions.commands._contracts import C, P

DEFINITION = C(
    'command.release.publish',
    {'manifest': P('release_manifest'), 'expected_token': P('state_token', required=False)},
    {'receipt': P('publication_receipt')},
    resource='storage_write',
    effects=('publication.write',),
    providers=('filestore',),
    handler='stratbox.core.commands.releases:release_publish',
    summary='Publish a release using the expected destination state.',
    description='Publish a release using the expected destination state.',
    parameters=parameter_contracts(('destination', 'format', 'issue_id', 'publication_id', 'source_id')),
    source_binding=SourceBindingPolicy(specialization_inputs=('dataset', 'view')),
    data_stages={},
    action_stage='release',
    direct_errors=(
        ErrorRef('codec.cyclic_value'),
        ErrorRef('codec.invalid_limits'),
        ErrorRef('codec.invalid_semantic_type'),
        ErrorRef('codec.invalid_type_schema'),
        ErrorRef('codec.ndarray_dtype_not_admitted'),
        ErrorRef('codec.structure_limit'),
        ErrorRef('dataframe.dtype_unsupported'),
        ErrorRef('dataframe.scalar_unsupported'),
        ErrorRef('dataframe.timezone_unsupported'),
        ErrorRef('identity.cyclic_value'),
        ErrorRef('identity.decimal_nan'),
        ErrorRef('identity.opaque_value'),
        ErrorRef('identity.structure_limit'),
        ErrorRef('publication.conditional_provider_required'),
        ErrorRef('publication.current_postcondition_changed'),
        ErrorRef('publication.destination_required'),
        ErrorRef('publication.occurrence_identity_invalid'),
        ErrorRef('publication.unknown'),
        ErrorRef('release.accepted_lineage_required'),
        ErrorRef('release.assessment_conflict'),
        ErrorRef('release.confirmed_retention_required'),
        ErrorRef('release.immutable_provider_required'),
        ErrorRef('release.logical_lineage_conflict'),
        ErrorRef('release.member_identity_mismatch'),
        ErrorRef('storage.read_limit'),
        ErrorRef('storage.streaming_read_required'),
    ),
)
