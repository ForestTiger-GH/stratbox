"""Resolve an earlier canonical publication without starting a new transition."""
from stratbox.actions.commands._contracts import C, P, product_access
from stratbox.actions.commands.release._contracts import PUBLICATION_ERRORS
from stratbox.shared.data.product_lifecycle import ProductPublicationIntent, ProductPublicationReceipt

from stratbox.actions.model import SourceBindingPolicy

DEFINITION = C(
    'command.release.reconcile', {'intent': P('product_publication_intent', ProductPublicationIntent)},
    {'publication': P('product_publication_receipt', ProductPublicationReceipt, required=False),
     'receipt': P('effect_receipt', required=False), 'resolution': P('resolution', str)},
    resource='storage_read', effects=('product.publication',), providers=('products',),
    settlement_only=True, observes_mutable_state=True,
    access_requirements=product_access(('intent',), 'resolve_product_transition') + product_access((), 'storage_scope'),
    source_binding=SourceBindingPolicy(bind_target=False),
    handler='stratbox.core.commands.releases:release_reconcile',
    summary='Resolve only the exact prior publication intent from canonical evidence.',
    action_stage='release', direct_errors=PUBLICATION_ERRORS,
)
