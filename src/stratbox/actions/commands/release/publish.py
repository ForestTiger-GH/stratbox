"""Canonical product publish action with explicit conditional intent."""
from stratbox.actions.commands._contracts import C, P, product_access
from stratbox.actions.commands.release._contracts import PUBLICATION_ERRORS
from stratbox.shared.data.product_lifecycle import ProductPublicationIntent, ProductPublicationReceipt

from stratbox.actions.model import EvidenceRequirement, SourceBindingPolicy

DEFINITION = C(
    'command.release.publish', {'intent': P('product_publication_intent', ProductPublicationIntent)},
    {'publication': P('product_publication_receipt', ProductPublicationReceipt),
     'receipt': P('effect_receipt')},
    resource='storage_write', effects=('product.publication',), providers=('products',),
    evidence_requirements=(EvidenceRequirement('retention_read', ('intent',)),),
    access_requirements=product_access(('intent',), 'resolve_product_transition', 'product_edition', 'accepted_record', 'value',
                'value_size', 'qualifications', 'currentness', 'available') + product_access((), 'knowledge_cut', 'storage_scope'),
    source_binding=SourceBindingPolicy(bind_target=False),
    handler='stratbox.core.commands.releases:release_publish',
    summary='Publish an exact qualified edition under the expected canonical slot token.',
    action_stage='release', data_stages={'publication': 'publication'},
    direct_errors=PUBLICATION_ERRORS,
)
