"""command.material.read: authored command contract."""
from stratbox.actions.model import AccessRequirement, SourceBindingPolicy, CarrierOutputPolicy
from stratbox.actions.model.parameter_profiles import parameter_contracts
from stratbox.shared.errors import ErrorRef
from stratbox.shared.data.materials.carriers import Material
from stratbox.shared.data.materials.attribution import IdentifiedMaterial
from stratbox.shared.data.materials.acquisition import ReadEvidence
from stratbox.actions.commands._contracts import C, P, PortContract, READABLE

from stratbox.actions.model.binding import LogicalOutputPolicy

DEFINITION = C(
    'command.material.read',
    {'location': PortContract('location', alternatives=frozenset({'artifact'}))},
    {'material': READABLE, 'evidence': P('read_evidence', ReadEvidence, required=False)},
    resource='storage_read',
    providers=('filestore',),
    access_requirements=(
        AccessRequirement('filestore', 'read', input_name='location'),
        AccessRequirement('filestore', 'scope', input_name='location'),
        AccessRequirement('filestore', 'inspect', required=False, input_name='location'),
    ),
    observes_mutable_state=True,
    handler='stratbox.core.commands.materials:material_read',
    summary='Read a verified representation from caller-selected storage.',
    description='Read a verified representation from caller-selected storage.',
    parameters=parameter_contracts(('expected_identity', 'format', 'issue_id', 'max_bytes', 'placement', 'source_id')),
    source_binding=SourceBindingPolicy(specialization_inputs=('dataset', 'view')),
    carrier_output=CarrierOutputPolicy(buffered_value_types=(Material, IdentifiedMaterial)),
    data_stages={'material': 'raw'},
    action_stage='acquire',
    logical_output=LogicalOutputPolicy(authority='delivered_acquisition'),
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
        ErrorRef('material.bytes_required'),
        ErrorRef('material.placement_invalid'),
        ErrorRef('storage.confirmed_retention_required'),
        ErrorRef('storage.identity_mismatch'),
        ErrorRef('storage.immutable_provider_required'),
        ErrorRef('storage.provider_scope_conflict'),
        ErrorRef('storage.read_limit'),
        ErrorRef('storage.read_limit_invalid'),
        ErrorRef('storage.short_write'),
        ErrorRef('storage.streaming_read_required'),
    ),
)
