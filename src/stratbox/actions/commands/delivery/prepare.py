"""Validate and durably register the independently requested delivery intent."""
from stratbox.actions.commands._contracts import C, P, PortContract
from stratbox.actions.commands.delivery._contracts import DELIVERY_ERRORS
from stratbox.shared.data.product_lifecycle import DeliveryIntent, DeliveryMember

from stratbox.actions.model import AccessRequirement, SourceBindingPolicy

DEFINITION = C(
    'command.delivery.prepare', {'intent': P('delivery_intent', DeliveryIntent)},
    {'intent': P('delivery_intent', DeliveryIntent),
     'members': PortContract('delivery_members', tuple, element_types=(DeliveryMember,))},
    providers=('products', 'filestore'), resource='storage_write', effects=('product.delivery',),
    access_requirements=(
        AccessRequirement('filestore', 'scope', required=False),
        AccessRequirement('filestore', 'validate_destination', required=False),
        AccessRequirement('filestore', 'validate_layout', required=False),
    ),
    source_binding=SourceBindingPolicy(bind_target=False),
    handler='stratbox.core.commands.delivery:delivery_prepare',
    summary='Check an exact delivery request and retain its pending canonical obligation.',
    action_stage='prepare', direct_errors=DELIVERY_ERRORS,
)
