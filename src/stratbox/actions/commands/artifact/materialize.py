"""command.artifact.materialize: authored command contract."""
from stratbox.actions.model import SourceBindingPolicy
from stratbox.actions.model.parameter_profiles import parameter_contracts
from stratbox.shared.errors import ErrorRef
from stratbox.shared.data.materials.carriers import Material
from stratbox.shared.data.materials.carriers import ImmutableMaterialRef
from stratbox.shared.data.materials.attribution import IdentifiedMaterial
from stratbox.shared.data.products import EncodedProduct
from stratbox.actions.commands._contracts import C, P, PortContract, StagedMaterialRef

from stratbox.actions.model.binding import LogicalOutputPolicy

DEFINITION = C(
    'command.artifact.materialize',
    {
        'material': PortContract(
            'encoded_material',
            (EncodedProduct, Material, IdentifiedMaterial, StagedMaterialRef, ImmutableMaterialRef, bytes),
            alternatives=frozenset({'product', 'representation', 'material', 'artifact'}),
        ),
        'destination': P('destination'),
        'expected_destination': P('byte_identity', required=False),
        'retained_ancestor': P('artifact', ImmutableMaterialRef, required=False),
    },
    {'receipt': P('receipt')},
    resource='storage_write',
    effects=('storage.write',),
    providers=('filestore',),
    handler='stratbox.core.commands.artifacts:artifact_materialize',
    summary='Deliver retained content under explicit destination preconditions.',
    description='Deliver retained content under explicit destination preconditions.',
    parameters=parameter_contracts(
        (
            'delivery_id',
            'destination',
            'expected_destination',
            'format',
            'issue_id',
            'max_bytes',
            'policy',
            'source_id',
        ),
    ),
    source_binding=SourceBindingPolicy(specialization_inputs=('dataset', 'view')),
    qualification_producers=frozenset({'artifact_representation'}),
    data_stages={'receipt': 'delivery'},
    action_stage='release',
    logical_output=LogicalOutputPolicy(authority='retention'),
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
        ErrorRef('material.acquisition_evidence_required'),
        ErrorRef('material.byte_identity_required'),
        ErrorRef('material.bytes_required'),
        ErrorRef('material.decoded_identity_mismatch'),
        ErrorRef('material.readable_carrier_required'),
        ErrorRef('material.reader_context_required'),
        ErrorRef('material.wrapper_cycle'),
        ErrorRef('material.wrapper_depth_limit'),
        ErrorRef('material.wrapper_links_limit'),
        ErrorRef('material.wrapper_limit_invalid'),
        ErrorRef('source.claim_required'),
        ErrorRef('source.context_conflict'),
        ErrorRef('source.typed_uses_required'),
        ErrorRef('storage.commit_protocol_invalid'),
        ErrorRef('storage.conditional_policy_required'),
        ErrorRef('storage.conditional_provider_required'),
        ErrorRef('storage.conditional_staging_required'),
        ErrorRef('storage.create_only_precondition_conflict'),
        ErrorRef('storage.destination_required'),
        ErrorRef('storage.identity_mismatch'),
        ErrorRef('storage.invalid_named_intent'),
        ErrorRef('storage.named_intent_identity_required'),
        ErrorRef('storage.named_intent_scope_required'),
        ErrorRef('storage.named_intent_source_required'),
        ErrorRef('storage.named_postcondition_changed'),
        ErrorRef('storage.named_readback_mismatch'),
        ErrorRef('storage.outcome_unknown'),
        ErrorRef('storage.output_limit'),
        ErrorRef('storage.read_limit'),
        ErrorRef('storage.rejected'),
        ErrorRef('storage.retained_ancestor_identity_mismatch'),
        ErrorRef('storage.short_write'),
        ErrorRef('storage.streaming_read_required'),
    ),
)
