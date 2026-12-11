"""Assemble an independently required, exactly bound product candidate."""
from stratbox.actions.commands._contracts import C, P, product_access, PortContract
from stratbox.shared.data.product_lifecycle import (
    ProductCandidate, ProductManifest, ProductMemberBinding, ProductRequirements,
)
from stratbox.shared.data.processing.basis import BasisManifest
from stratbox.shared.data.expectations import CoverageEvaluation
from stratbox.actions.model.parameter_profiles import parameter_contracts
from stratbox.shared.errors import ErrorRef

from stratbox.actions.model import SourceBindingPolicy

DEFINITION = C(
    'command.release.assemble',
    {'requirements': P('product_requirements', ProductRequirements),
     'members': PortContract('product_members', tuple, element_types=(ProductMemberBinding,),
                             alternatives=frozenset({'result_collection'})),
     'basis': P('basis_manifest', BasisManifest, required=False)},
    {'candidate': P('product_candidate', ProductCandidate),
     'manifest': P('product_manifest', ProductManifest),
     'coverage': P('coverage_evaluation', CoverageEvaluation)},
    providers=('products',), observes_mutable_state=True,
    qualification_producers=frozenset({'product_composition'}),
    access_requirements=product_access(('members',), 'accepted_record'),
    source_binding=SourceBindingPolicy(bind_target=False),
    handler='stratbox.core.commands.releases:release_assemble',
    parameters=parameter_contracts(('observation_closed',)),
    summary='Compose exact accepted members against independent product requirements.',
    data_stages={'candidate': 'candidate'}, action_stage='prepare',
    direct_errors=tuple(ErrorRef(code) for code in (
        'product.requirements_invalid', 'product.definition_mismatch', 'product.member_invalid',
        'product.member_unqualified', 'product.artifact_binding_invalid', 'product.manifest_invalid',
        'product.retention_required', 'product.capacity_exceeded', 'evidence.accepted_use_invalid',
        'evidence.payload_unavailable', 'evidence.object_limit', 'evidence.scan_limit', 'evidence.query_invalid',
    )),
)
