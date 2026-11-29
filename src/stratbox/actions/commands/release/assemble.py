"""command.release.assemble: authored command contract."""
from stratbox.actions.model import SourceBindingPolicy
from stratbox.actions.model.parameter_profiles import parameter_contracts
from stratbox.shared.errors import ErrorRef
from stratbox.actions.commands._contracts import C, P, PortContract

DEFINITION = C(
    'command.release.assemble',
    {'members': PortContract('accepted_members', tuple, alternatives=frozenset({'result_collection'}))},
    {'manifest': P('release_manifest')},
    providers=('filestore',),
    observes_mutable_state=True,
    handler='stratbox.core.commands.releases:release_assemble',
    summary='Assemble accepted retained members into a release manifest.',
    description='Assemble accepted retained members into a release manifest.',
    parameters=parameter_contracts(('basis', 'format', 'issue_id', 'source_id')),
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
        ErrorRef('release.accepted_lineage_required'),
        ErrorRef('release.assessment_conflict'),
        ErrorRef('release.caller_derivation_conflict'),
        ErrorRef('release.confirmed_retention_required'),
        ErrorRef('release.empty_members'),
        ErrorRef('release.immutable_provider_required'),
        ErrorRef('release.logical_lineage_conflict'),
        ErrorRef('release.member_basis_mismatch'),
        ErrorRef('release.member_identity_mismatch'),
        ErrorRef('storage.read_limit'),
        ErrorRef('storage.streaming_read_required'),
    ),
)
