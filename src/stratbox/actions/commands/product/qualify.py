"""Qualify an exact accepted candidate against its independent obligations."""
from stratbox.actions.commands._contracts import C, P
from stratbox.actions.model.parameter_profiles import parameter_contracts
from stratbox.shared.data.product_lifecycle import ProductCandidate, ProductAssessment
from stratbox.shared.errors import ErrorRef

from stratbox.actions.model import SourceBindingPolicy

DEFINITION = C(
    'command.product.qualify', {'candidate': P('product_candidate', ProductCandidate)},
    {'assessment': P('product_assessment', ProductAssessment)},
    providers=('products',), observes_mutable_state=True,
    qualification_producers=frozenset({'product_publication_eligibility', 'product_content_suitability'}),
    source_binding=SourceBindingPolicy(bind_target=False),
    handler='stratbox.core.commands.products:product_qualify',
    parameters=parameter_contracts(('permitted_assumptions',)),
    summary='Assess coverage and exact scientific authority at a canonical knowledge cut.',
    action_stage='validate', data_stages={'assessment': 'product_assessment'},
    direct_errors=tuple(ErrorRef(code) for code in (
        'product.candidate_invalid', 'product.member_unqualified', 'product.requirements_invalid',
        'product.assessment_invalid', 'product.capacity_exceeded', 'evidence.accepted_use_invalid',
        'evidence.query_invalid', 'evidence.object_limit', 'evidence.scan_limit', 'evidence.payload_unavailable',
    )),
)
