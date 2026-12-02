"""Resolve one already requested delivery effect without an unsafe retry."""
from stratbox.actions.commands._contracts import C, P
from stratbox.actions.commands.delivery._contracts import DELIVERY_ERRORS
from stratbox.shared.data.product_lifecycle import DeliveryIntent, DeliveryMember, DeliveryMemberOutcome

from stratbox.actions.model import SourceBindingPolicy

DEFINITION = C(
    'command.delivery.reconcile',
    {'intent': P('delivery_intent', DeliveryIntent), 'member': P('delivery_member', DeliveryMember)},
    {'outcome': P('delivery_member_outcome', DeliveryMemberOutcome)},
    providers=('products', 'filestore'), resource='storage_read', effects=('storage.write',),
    settlement_only=True, observes_mutable_state=True,
    source_binding=SourceBindingPolicy(bind_target=False),
    handler='stratbox.core.commands.delivery:delivery_reconcile',
    summary='Reconcile the exact member effect while preserving any unknown result.',
    action_stage='deliver', direct_errors=DELIVERY_ERRORS,
)
