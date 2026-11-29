"""command.notification.deliver: authored command contract."""
from stratbox.actions.model import SourceBindingPolicy
from stratbox.actions.model.parameter_profiles import parameter_contracts
from stratbox.shared.errors import ErrorRef
from stratbox.actions.commands._contracts import C, P

DEFINITION = C(
    'command.notification.deliver',
    {'intent': P('notification_intent')},
    {'receipt': P('delivery_receipt')},
    resource='network',
    effects=('notification.deliver', 'notification.state'),
    providers=('notification',),
    optional_providers=('notification_state',),
    handler='stratbox.core.commands.notifications:notification_deliver',
    summary='Deliver one admitted notification with persistent effect evidence.',
    description='Deliver one admitted notification with persistent effect evidence.',
    parameters=parameter_contracts(('format', 'issue_id', 'source_id')),
    source_binding=SourceBindingPolicy(specialization_inputs=('dataset', 'view')),
    data_stages={},
    action_stage='notification',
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
        ErrorRef('notification.acknowledgement_state_required'),
        ErrorRef('notification.channel_scope_conflict'),
        ErrorRef('notification.channel_scope_required'),
        ErrorRef('notification.delivery_rejected'),
        ErrorRef('notification.delivery_unknown'),
        ErrorRef('notification.intent_content_conflict'),
        ErrorRef('notification.intent_identity_required'),
        ErrorRef('notification.pending_intent_missing'),
        ErrorRef('notification.state_unknown'),
    ),
)
