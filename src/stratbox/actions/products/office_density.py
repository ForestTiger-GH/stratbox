"""An explicit January table, separate from the ordinary regional products."""
from stratbox.actions.model.domains import ProductSpec
from stratbox.shared.data.datasets.comparison import DENSITY_ID
from stratbox.shared.data.expectations import MemberKey
from stratbox.shared.data.product_lifecycle import (
    ProductContract, ProductMemberRule, ProductPublicationPolicy, RepresentationProfile,
)

TABLE_ID = DENSITY_ID + '.table'
_CSV = RepresentationProfile(TABLE_ID + '.csv', 'csv', 'text/csv', 'command.product.render')
_RULE = ProductMemberRule(
    MemberKey('product_content', TABLE_ID, (('role', 'table'),)), 'table',
    ('data.derived_dataset',), target_ids=(DENSITY_ID,), producer_ids=('command.observations.validate',),
    required_semantics=(('model_method', DENSITY_ID),),
    representation_profile_id=_CSV.profile_id)
DENSITY_TABLE = ProductSpec(TABLE_ID, commands={}, placement='office-density',
    product_contract=ProductContract(TABLE_ID, '1', 'fixed_scope', (_RULE,), (_CSV,),
        ProductPublicationPolicy(require_current=False, required_profiles=(_CSV.profile_id,)),
        required_roles=('table',), limitations=(
            'Only a complete verified January derivation can supply this table.',
            'The reporting perimeter applies to both counts. Rates cannot be added or averaged.',)))
