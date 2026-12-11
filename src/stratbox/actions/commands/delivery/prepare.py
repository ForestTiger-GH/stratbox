"""Validate and durably register the independently requested delivery intent."""
from stratbox.actions.commands._contracts import C, P, product_access, PortContract
from stratbox.actions.commands.delivery._contracts import DELIVERY_ERRORS
from stratbox.shared.data.product_lifecycle import DeliveryIntent, DeliveryMember

from stratbox.actions.model import EvidenceRequirement, AccessRequirement, SourceBindingPolicy

DEFINITION = C(
    'command.delivery.prepare', {'intent': P('delivery_intent', DeliveryIntent)},
    {'intent': P('delivery_intent', DeliveryIntent),
     'members': PortContract('delivery_members', tuple, element_types=(DeliveryMember,))},
    providers=('products', 'filestore'), resource='storage_write', effects=('product.delivery',),
    evidence_requirements=(EvidenceRequirement('retention_read', ('intent',)),),
    access_requirements=product_access(('intent',), 'resolve_product_delivery', 'product_edition', 'product_token', 'product_history',
                'product_delivery', 'product_edition_record', 'accepted_record', 'value', 'value_size', 'qualifications', 'currentness', 'available') + product_access((), 'knowledge_cut', 'storage_scope') + (
        AccessRequirement('filestore', 'scope', required=False),
        AccessRequirement('filestore', 'validate_destination', required=False),
        AccessRequirement('filestore', 'validate_layout', required=False),
    ),
    source_binding=SourceBindingPolicy(bind_target=False),
    handler='stratbox.core.commands.delivery:delivery_prepare',
    summary='Check an exact delivery request and retain its pending canonical obligation.',
    action_stage='prepare', direct_errors=DELIVERY_ERRORS,
)
