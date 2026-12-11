"""Record observed delivery members against their independent obligations."""
from stratbox.actions.commands._contracts import C, P, product_access, PortContract
from stratbox.actions.commands.delivery._contracts import DELIVERY_ERRORS
from stratbox.shared.data.product_lifecycle import DeliveryIntent, DeliveryMemberOutcome, ProductDeliveryReceipt

from stratbox.actions.model import EvidenceRequirement, AccessRequirement, SourceBindingPolicy

DEFINITION = C(
    'command.delivery.aggregate',
    {'intent': P('delivery_intent', DeliveryIntent),
     'outcomes': PortContract('delivery_member_outcomes', tuple, element_types=(DeliveryMemberOutcome,),
                             alternatives=frozenset({'result_collection'})),
     'execution_outcomes': P('unit_outcomes', tuple, required=False, role='diagnostic')},
    {'delivery': P('product_delivery_receipt', ProductDeliveryReceipt)},
    providers=('products', 'filestore'), resource='storage_write',
    evidence_requirements=(EvidenceRequirement('retention_read', ('intent',)),),
    access_requirements=product_access(('intent',), 'resolve_product_delivery', 'product_edition', 'product_token', 'product_history',
                'product_delivery', 'product_edition_record', 'accepted_record', 'value', 'value_size', 'qualifications', 'currentness', 'available') + product_access((), 'knowledge_cut', 'storage_scope') + (
        AccessRequirement('filestore', 'read', required=False),
        AccessRequirement('filestore', 'scope', required=False),
        AccessRequirement('filestore', 'validate_destination', required=False),
        AccessRequirement('filestore', 'validate_layout', required=False),
    ),
    effects=('product.delivery', 'storage.write'),
    source_binding=SourceBindingPolicy(bind_target=False),
    handler='stratbox.core.commands.delivery:delivery_aggregate',
    summary='Record the verified prefix and independently establish complete or partial delivery.',
    action_stage='deliver', data_stages={'delivery': 'delivery'}, direct_errors=DELIVERY_ERRORS,
)
