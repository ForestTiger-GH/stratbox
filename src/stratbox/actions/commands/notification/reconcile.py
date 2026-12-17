"""command.notification.reconcile: authored command contract."""
from stratbox.actions.model import SourceBindingPolicy
from stratbox.actions.model.parameter_profiles import parameter_contracts
from stratbox.shared.errors import ErrorRef
from stratbox.actions.commands._contracts import C, P

DEFINITION = C(
    'command.notification.reconcile',
    {'receipt': P('delivery_receipt')},
    {'assessment': P('delivery_assessment')},
    effects=('notification.deliver',),
    settlement_only=True,
    providers=('notification',),
    observes_mutable_state=True,
    handler='stratbox.core.commands.notifications:notification_reconcile',
    summary='Reconcile an uncertain notification without resending blindly.',
    description='Reconcile an uncertain notification without resending blindly.',
    parameters=parameter_contracts(('format', 'issue_id', 'source_id')),
    source_binding=SourceBindingPolicy(specialization_inputs=('dataset', 'view')),
    data_stages={},
    action_stage='notify',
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
        ErrorRef('notification.channel_scope_conflict'),
        ErrorRef('notification.channel_scope_required'),
        ErrorRef('notification.delivery_evidence_conflict'),
        ErrorRef('notification.delivery_evidence_required'),
        ErrorRef('notification.effect_identity_required'),
        ErrorRef('notification.intent_content_conflict'),
    ),
)
