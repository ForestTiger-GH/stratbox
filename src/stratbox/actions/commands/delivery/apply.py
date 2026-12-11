"""Deliver one exact member under admitted local destination preconditions."""
from stratbox.actions.commands._contracts import C, P, product_access
from stratbox.actions.commands.delivery._contracts import DELIVERY_ERRORS
from stratbox.shared.data.product_lifecycle import DeliveryIntent, DeliveryMember, DeliveryMemberOutcome

from stratbox.actions.model import EvidenceRequirement, AccessRequirement, SourceBindingPolicy

DEFINITION = C(
    'command.delivery.apply',
    {'intent': P('delivery_intent', DeliveryIntent), 'member': P('delivery_member', DeliveryMember)},
    {'outcome': P('delivery_member_outcome', DeliveryMemberOutcome)},
    providers=('products', 'filestore'), resource='storage_write', effects=('storage.write',),
    evidence_requirements=(EvidenceRequirement('retention_read', ('intent',)),),
    access_requirements=product_access(('intent',), 'resolve_product_delivery', 'product_edition', 'product_token', 'product_history',
                'product_delivery', 'product_edition_record', 'accepted_record', 'value', 'value_size', 'qualifications', 'currentness', 'available') + product_access((), 'knowledge_cut') + (
        AccessRequirement('filestore', 'read', required=False),
        AccessRequirement('filestore', 'scope', required=False),
        AccessRequirement('filestore', 'validate_destination', required=False),
        AccessRequirement('filestore', 'validate_layout', required=False),
        AccessRequirement('filestore', 'inspect', required=False),
        AccessRequirement('filestore', 'observe_transition', required=False),
    ),
    source_binding=SourceBindingPolicy(bind_target=False),
    handler='stratbox.core.commands.delivery:delivery_apply',
    summary='Materialize the exact retained member and verify its physical postcondition.',
    action_stage='deliver', data_stages={'outcome': 'materialization'}, direct_errors=DELIVERY_ERRORS,
)
