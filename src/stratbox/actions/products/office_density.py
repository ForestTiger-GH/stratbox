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

FIELDS = ('period', 'subject', 'perimeter', 'offices', 'population', 'value')
RECORD_SCHEMA = 'regional.office-density.annual.v1'


def direct_content(outputs):
    """Project already qualified terms without a second ratio or a model write."""
    from stratbox.shared.data.datasets.models import DerivedDataset

    dataset, proof = outputs['dataset'], outputs['proof']
    if (outputs['assessment'].status != 'complete' or outputs['gaps'] or not dataset.rows
            or dataset.semantics.get('applicability_outcome') != 'pass'
            or len(dataset.rows) != len(proof['requested']) or proof['method'] != DENSITY_ID):
        raise ValueError('space.complete_density_derivation_required')
    rows = []
    for row in dataset.rows:
        if row['metric'] != DENSITY_ID or row['value_status'] != 'derived':
            raise ValueError('space.density_coordinate_invalid')
        parts = row['annotations']['components']
        rows.append(dict(period=row['period'], subject=row['subject'], perimeter=row['perimeter'],
            offices=str(sum(int(part['value']) for part in parts)), population=str(row['denominator_value']),
            value=str(row['value']), metric=DENSITY_ID, unit=row['unit']))
    rows.sort(key=lambda r: (r['period'], r['subject'], r['perimeter']))
    return DerivedDataset(DENSITY_ID, tuple(rows), {'model_method': DENSITY_ID,
        'comparison_scope': proof['scope_identity']}, assessment=outputs['assessment'])
