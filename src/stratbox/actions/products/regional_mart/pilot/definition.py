"""Authored obligations for the regional mart workbook edition."""

from stratbox.actions.model.domains import ProductSpec
from stratbox.actions.products.regional_mart.contracts import PRODUCT_ID, PROFILE_ID, ROLES, TOC, XLSX
from stratbox.actions.products.regional_mart.pilot.profile import MEMBERS, SHEETS, representation_id
from stratbox.shared.data.expectations import MemberKey
from stratbox.shared.data.product_lifecycle import (
    ProductContract, ProductCrossMemberRule, ProductLimits, ProductMemberRule,
    ProductPublicationPolicy, RepresentationProfile,
)

PROFILES = tuple(RepresentationProfile(representation_id(role), 'xlsx', XLSX,
    'command.regional_mart.verify', intended_use='human',
    required_sheets=(TOC, *(sheet.name for sheet in SHEETS))) for role in ROLES) + (
    RepresentationProfile(representation_id('index'), 'json', 'application/json', 'command.regional_mart.verify'),
)

MEMBER_RULES = tuple(ProductMemberRule(MemberKey('product_content', PRODUCT_ID, (('role', role),)),
    role, ('data.source_dataset',), producer_ids=('command.regional_mart.assemble',),
    completeness='known_partial', representation_profile_id=representation.profile_id,
    required_semantics=(('profile_id', PROFILE_ID),)) for role, representation in zip(MEMBERS, PROFILES))

# A transient aligned table is independent of the four-member workbook edition.
_PANEL = {
    'format': 'csv', 'product_id': PRODUCT_ID, 'column_panel': True, 'view_profile': 'aligned',
    'view_profiles': {'aligned': ('indicator', 'dimensions', 'territory', 'quantity',
                                  'aligned_date', 'comparable')},
}

REGIONAL_MART = ProductSpec(PRODUCT_ID, commands={}, settings=_PANEL, placement='regional-mart', product_contract=ProductContract(
    PRODUCT_ID, '1', 'fixed_scope', MEMBER_RULES, PROFILES,
    ProductPublicationPolicy(allow_known_partial=True, require_current=False,
                             required_profiles=tuple(profile.profile_id for profile in PROFILES)),
    required_roles=MEMBERS, cross_member_rules=(ProductCrossMemberRule('same_content', MEMBERS),),
    limits=ProductLimits(max_members=4, max_proof_bytes=64 * 1024**2),
    allowed_axes=('profile', 'dates', 'geography'), required_axes=('profile', 'dates', 'geography'),
    limitations=('Prepared regional observations and reviewed territory subset under the pilot profile.',),
))
