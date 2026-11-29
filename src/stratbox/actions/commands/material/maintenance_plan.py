"""command.material.maintenance_plan: authored command contract."""
from stratbox.actions.model import SourceBindingPolicy
from stratbox.actions.model.parameter_profiles import parameter_contracts
from stratbox.shared.errors import ErrorRef
from stratbox.actions.commands._contracts import C, P

DEFINITION = C(
    'command.material.maintenance_plan',
    {'inventory': P('inventory', tuple), 'prerequisites': P('retained_prerequisites', tuple, required=False)},
    {'plan': P('maintenance_plan')},
    handler='stratbox.core.commands.maintenance:material_maintenance_plan',
    summary='Plan bounded maintenance with explicit preservation prerequisites.',
    description='Plan bounded maintenance with explicit preservation prerequisites.',
    parameters=parameter_contracts(
        ('actions', 'format', 'issue_id', 'max_actions', 'prerequisites', 'scope', 'source_id'),
    ),
    source_binding=SourceBindingPolicy(specialization_inputs=('dataset', 'view')),
    data_stages={},
    action_stage='maintain',
    direct_errors=(
        ErrorRef('archive.unsafe_member'),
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
        ErrorRef('maintenance.action_id_required'),
        ErrorRef('maintenance.action_limit'),
        ErrorRef('maintenance.archive_prerequisite_invalid'),
        ErrorRef('maintenance.archive_prerequisite_limit'),
        ErrorRef('maintenance.conditional_policy_required'),
        ErrorRef('maintenance.dependency_order_invalid'),
        ErrorRef('maintenance.destination_outside_scope'),
        ErrorRef('maintenance.destination_revision_invalid'),
        ErrorRef('maintenance.duplicate_action_id'),
        ErrorRef('maintenance.expected_identity_required'),
        ErrorRef('maintenance.explicit_scope_required'),
        ErrorRef('maintenance.inventory_mismatch'),
        ErrorRef('maintenance.operation_invalid'),
        ErrorRef('maintenance.retained_ancestor_invalid'),
        ErrorRef('maintenance.retained_prerequisite_required'),
        ErrorRef('maintenance.same_directory_required'),
        ErrorRef('maintenance.scope_conflict'),
        ErrorRef('maintenance.source_destination_same'),
    ),
)
