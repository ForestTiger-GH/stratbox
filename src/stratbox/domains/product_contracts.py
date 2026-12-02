"""Pure construction helper for explicitly authored domain product obligations.

Each caller supplies its actual source competence, logical scope, presentation
profile and limitations. No observed source universe or qualification is inferred.
"""
from stratbox.shared.data.expectations import AlternativeGroup, MemberKey
from stratbox.shared.data.product_lifecycle import (
    ProductContract, ProductLimits, ProductMemberRule, ProductPublicationPolicy,
    RepresentationProfile,
)


def dataset_product_contract(product_id, *, targets, slot_policy, format,
        media_type, renderer_id, intended_use, limitations,
        allowed_axes=(), required_axes=(), metrics=(), sheets=(),
        qualification_kinds=('valid_observations',),
        allowed_types=('data.source_dataset', 'data.integrated_dataset', 'data.derived_dataset'),
        producer_ids=(), native_type_id=None, required_semantics=(), completeness='selected_scope',
        derived_targets=(), limits=None):
    """One exact content role with an independently required representation."""
    profile = RepresentationProfile(product_id + '.' + format, format, media_type,
        renderer_id, intended_use=intended_use, required_metrics=metrics,
        required_sheets=sheets, limitations=limitations)
    rule = ProductMemberRule(MemberKey('product_content', product_id, (('role', 'content'),)),
        'content', allowed_types, producer_ids=producer_ids, target_ids=targets,
        completeness=completeness, representation_profile_id=profile.profile_id,
        required_metrics=metrics, required_qualification_kinds=qualification_kinds,
        required_semantics=required_semantics, native_type_id=native_type_id)
    rules, required_roles, alternatives = (rule,), ('content',), ()
    if derived_targets:
        derived = ProductMemberRule(MemberKey('product_content', product_id, (('role', 'derived_content'),)),
            'derived_content', ('data.derived_dataset',), target_ids=derived_targets,
            completeness=completeness, representation_profile_id=profile.profile_id,
            required_metrics=metrics, required_qualification_kinds=('scientific_derivation',))
        rules, required_roles = (rule, derived), ()
        alternatives = (AlternativeGroup('qualified_content', (rule.key, derived.key)),)
    return ProductContract(product_id, '1', slot_policy, rules, (profile,),
        ProductPublicationPolicy(required_profiles=(profile.profile_id,)),
        required_roles=required_roles, alternatives=alternatives,
        allowed_axes=allowed_axes, required_axes=required_axes,
        limits=limits if limits is not None else ProductLimits(max_members=1000), limitations=limitations)
