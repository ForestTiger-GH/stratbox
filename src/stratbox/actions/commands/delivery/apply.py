"""Deliver one exact member under admitted local destination preconditions."""
from stratbox.actions.commands._contracts import C, P
from stratbox.actions.commands.delivery._contracts import DELIVERY_ERRORS
from stratbox.shared.data.product_lifecycle import DeliveryIntent, DeliveryMember, DeliveryMemberOutcome

from stratbox.actions.model import SourceBindingPolicy

DEFINITION = C(
    'command.delivery.apply',
    {'intent': P('delivery_intent', DeliveryIntent), 'member': P('delivery_member', DeliveryMember)},
    {'outcome': P('delivery_member_outcome', DeliveryMemberOutcome)},
    providers=('products', 'filestore'), resource='storage_write', effects=('storage.write',),
    source_binding=SourceBindingPolicy(bind_target=False),
    handler='stratbox.core.commands.delivery:delivery_apply',
    summary='Materialize the exact retained member and verify its physical postcondition.',
    action_stage='deliver', data_stages={'outcome': 'materialization'}, direct_errors=DELIVERY_ERRORS,
)
