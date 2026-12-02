"""Resolve an earlier canonical publication without starting a new transition."""
from stratbox.actions.commands._contracts import C, P
from stratbox.actions.commands.release._contracts import PUBLICATION_ERRORS
from stratbox.shared.data.product_lifecycle import ProductPublicationIntent, ProductPublicationReceipt

from stratbox.actions.model import SourceBindingPolicy

DEFINITION = C(
    'command.release.reconcile', {'intent': P('product_publication_intent', ProductPublicationIntent)},
    {'publication': P('product_publication_receipt', ProductPublicationReceipt, required=False),
     'receipt': P('effect_receipt', required=False), 'resolution': P('resolution', str)},
    resource='storage_read', effects=('product.publication',), providers=('products',),
    settlement_only=True, observes_mutable_state=True,
    source_binding=SourceBindingPolicy(bind_target=False),
    handler='stratbox.core.commands.releases:release_reconcile',
    summary='Resolve only the exact prior publication intent from canonical evidence.',
    action_stage='release', direct_errors=PUBLICATION_ERRORS,
)
