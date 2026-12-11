"""Bind exact accepted content and representation to independent member coordinates."""
from stratbox.actions.commands._contracts import C, P, product_access, PortContract
from stratbox.shared.data.expectations import MemberKey
from stratbox.shared.data.materials.carriers import Material, ImmutableMaterialRef
from stratbox.shared.data.products import EncodedProduct
from stratbox.shared.data.product_lifecycle import ProductMemberBinding, RepresentationProfile
from stratbox.shared.errors import ErrorRef
from stratbox.actions.model.parameter_profiles import parameter_contracts

from stratbox.actions.model import EvidenceRequirement, SourceBindingPolicy

DEFINITION = C(
    'command.product.bind',
    {'content': PortContract('product_content', object, alternatives=frozenset({
        'dataset', 'calculation', 'view', 'representation', 'product', 'material', 'artifact', 'value'})),
     'representation': PortContract('representation', (EncodedProduct, Material, ImmutableMaterialRef),
                                   alternatives=frozenset({'product', 'material', 'artifact'})),
     'reference': P('artifact', ImmutableMaterialRef),
     'key': P('product_member_key', MemberKey), 'profile': P('representation_profile', RepresentationProfile)},
    {'member': P('product_member', ProductMemberBinding)},
    providers=('products',), resource='storage_read', observes_mutable_state=True,
    parameters=parameter_contracts(('max_bytes', 'max_scan')),
    qualification_producers=frozenset({'product_member_binding', 'product_representation_binding'}),
    evidence_requirements=(EvidenceRequirement('retention_read', ('reference',)),),
    access_requirements=product_access(('content', 'representation', 'reference'), 'accepted_record', 'value', 'value_size', 'available'),
    source_binding=SourceBindingPolicy(bind_target=False),
    handler='stratbox.core.commands.products:product_bind',
    summary='Bind exact accepted content and representation to a verified retained artifact.',
    action_stage='prepare',
    direct_errors=tuple(ErrorRef(code) for code in (
        'product.member_invalid', 'product.member_unqualified', 'product.artifact_binding_invalid',
        'product.retention_required', 'product.capacity_exceeded', 'evidence.accepted_use_invalid',
        'evidence.query_invalid', 'evidence.object_limit', 'evidence.scan_limit', 'evidence.payload_unavailable',
        'storage.identity_mismatch', 'storage.confirmed_retention_required', 'storage.read_limit',
        'storage.streaming_read_required', 'storage.immutable_provider_required',
    )),
)
