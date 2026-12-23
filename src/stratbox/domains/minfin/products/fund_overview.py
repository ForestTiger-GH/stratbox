"""minfin / products / fund overview."""
from stratbox.domains.lifecycle import author_product
from stratbox.actions.model.domains import ProductSpec
from stratbox.domains.product_contracts import dataset_product_contract
from dataclasses import replace
from stratbox.shared.data.expectations import MemberKey
from stratbox.shared.data.product_lifecycle import ProductCrossMemberRule


_FUND = dataset_product_contract('minfin.nwf.overview',
        targets=('minfin.nwf.flows',), slot_policy='fixed_scope',
        format='csv', media_type='text/csv', renderer_id='stratbox.core.commands.products:product_render',
        intended_use='machine', metrics=('nwf.total', 'nwf.other_assets'),
        allowed_axes=('selection', 'perimeter', 'currency'), required_axes=('selection',),
        limitations=('Total assets, other assets and liquid assets preserve the exact stock date and units.',
                    'Derived liquid assets require scientifically qualified exact source operands.'))


_SOURCE = replace(_FUND.member_rules[0], role='source_balances',
    key=MemberKey('product_content', _FUND.product_id, (('role', 'source_balances'),)))


_LIQUID = replace(_SOURCE, role='liquid_assets',
    key=MemberKey('product_content', _FUND.product_id, (('role', 'liquid_assets'),)),
    allowed_types=('data.derived_dataset',), target_ids=('minfin.nwf.liquid_assets',),
    required_metrics=('nwf.liquid',), required_qualification_kinds=('scientific_derivation',))


FUND_OVERVIEW = author_product(ProductSpec("minfin.nwf.overview", commands={},
    settings={"format": "csv",
              "columns": ("metric", "perimeter", "frequency", "period", "value_basis", "unit", "scale", "value", "value_status"),
              "filters": {"metric": ("nwf.total", "nwf.other_assets", "nwf.liquid")}},
    placement='nwf-overview', product_contract=replace(_FUND, member_rules=(_SOURCE, _LIQUID),
        profiles=(replace(_FUND.profiles[0], required_metrics=()),),
        required_roles=('source_balances', 'liquid_assets'),
        cross_member_rules=tuple(ProductCrossMemberRule(kind, ('source_balances', 'liquid_assets'))
            for kind in ('same_period', 'same_unit', 'same_perimeter')))), scientific_scope='Exact fund stock balances together with independently qualified liquid-assets derivation.', limitations=('The exact product contract controls required members and selected scope.', 'Rendering and publication do not establish independent source truth or historical coverage.'))
