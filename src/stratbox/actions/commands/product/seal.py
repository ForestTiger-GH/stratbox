"""Seal a qualified edition through ordinary canonical result acceptance."""
from stratbox.actions.commands._contracts import C, P, product_access
from stratbox.shared.data.product_lifecycle import ProductCandidate, ProductAssessment, ProductEdition
from stratbox.shared.errors import ErrorRef

from stratbox.actions.model import EvidenceRequirement, SourceBindingPolicy

DEFINITION = C(
    'command.product.seal',
    {'candidate': P('product_candidate', ProductCandidate),
     'assessment': P('product_assessment', ProductAssessment)},
    {'edition': P('product_edition', ProductEdition)},
    providers=('products',), observes_mutable_state=True,
    qualification_producers=frozenset({'product_publication_eligibility'}),
    evidence_requirements=(EvidenceRequirement('retention_read', ('candidate',)),),
    access_requirements=product_access(('candidate', 'assessment'), 'accepted_record', 'value', 'value_size', 'qualifications', 'currentness',
                'available') + product_access((), 'knowledge_cut'),
    source_binding=SourceBindingPolicy(bind_target=False),
    handler='stratbox.core.commands.products:product_seal',
    summary='Seal an immutable edition from exact accepted candidate and assessment occurrences.',
    action_stage='retain', data_stages={'edition': 'edition'},
    direct_errors=tuple(ErrorRef(code) for code in (
        'product.candidate_invalid', 'product.assessment_invalid', 'product.candidate_unqualified',
        'product.edition_invalid', 'product.edition_unqualified', 'product.capacity_exceeded',
        'evidence.accepted_use_invalid', 'evidence.query_invalid', 'evidence.object_limit', 'evidence.scan_limit',
        'evidence.payload_unavailable',
    )),
)
