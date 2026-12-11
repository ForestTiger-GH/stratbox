"""command.artifact.commit: authored command contract."""
from stratbox.actions.model import EvidenceRequirement, AccessRequirement, SourceBindingPolicy
from stratbox.actions.model.parameter_profiles import parameter_contracts
from stratbox.shared.errors import ErrorRef
from stratbox.shared.data.materials.carriers import Material
from stratbox.shared.data.materials.carriers import ImmutableMaterialRef
from stratbox.shared.data.materials.attribution import IdentifiedMaterial
from stratbox.shared.data.products import EncodedProduct
from stratbox.actions.commands._contracts import C, P, PortContract, StagedMaterialRef

from stratbox.actions.model.binding import LogicalOutputPolicy

DEFINITION = C(
    'command.artifact.commit',
    {
        'material': PortContract(
            'encoded_material',
            (EncodedProduct, Material, IdentifiedMaterial, StagedMaterialRef, ImmutableMaterialRef, bytes),
            alternatives=frozenset({'product', 'representation', 'material', 'artifact'}),
        ),
        'destination': P('destination', required=False),
    },
    {'reference': P('artifact', ImmutableMaterialRef), 'receipt': P('receipt', required=False)},
    resource='storage_write',
    effects=('storage.write',),
    providers=('filestore',),
    evidence_requirements=(EvidenceRequirement('retention_read', ('material',)),
        EvidenceRequirement('retention_write', ('material',)),),
    access_requirements=(
        AccessRequirement('filestore', 'read'),
        AccessRequirement('filestore', 'scope'),
    ),
    handler='stratbox.core.commands.artifacts:artifact_commit',
    summary='Retain exact content under its immutable byte identity.',
    description='Retain exact content under its immutable byte identity.',
    parameters=parameter_contracts(('destination', 'format', 'issue_id', 'max_bytes', 'repair_id', 'source_id')),
    source_binding=SourceBindingPolicy(specialization_inputs=('dataset', 'view')),
    qualification_producers=frozenset({'artifact_representation'}),
    data_stages={'reference': 'retained'},
    action_stage='retain',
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
        ErrorRef('material.assessment_required'),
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
        ErrorRef('storage.confirmed_repair_basis_required'),
        ErrorRef('storage.destination_required'),
        ErrorRef('storage.identity_mismatch'),
        ErrorRef('storage.outcome_unknown'),
        ErrorRef('storage.output_limit'),
        ErrorRef('storage.read_limit'),
        ErrorRef('storage.rejected'),
        ErrorRef('storage.repair_identity_invalid'),
        ErrorRef('storage.retained_location_conflict'),
        ErrorRef('storage.retained_postcondition_changed'),
        ErrorRef('storage.retention_receipt_conflict'),
        ErrorRef('storage.short_write'),
        ErrorRef('storage.streaming_immutable_provider_required'),
        ErrorRef('storage.streaming_read_required'),
    ),
)
