"""Fiscal products are declared content, not their own execution pipelines."""
from stratbox.actions.model.domains import ProductSpec
from stratbox.domains.product_contracts import dataset_product_contract
from dataclasses import replace
from stratbox.shared.data.expectations import MemberKey
from stratbox.shared.data.product_lifecycle import ProductCrossMemberRule

BUDGET_OVERVIEW = ProductSpec("minfin.budget.overview", commands={},
    settings={"format": "csv", "filters": {"metric": ("budget.revenue", "budget.expenditure", "budget.balance")}},
    product_contract=dataset_product_contract('minfin.budget.overview',
        targets=tuple('minfin.' + family + '.' + frequency
            for family in ('fedbud.annex3', 'conbud', 'subbud')
            for frequency in ('monthly', 'quarterly', 'annual')),
        slot_policy='fixed_scope', format='csv', media_type='text/csv',
        renderer_id='stratbox.core.commands.products:product_render', intended_use='machine',
        metrics=('budget.revenue', 'budget.expenditure', 'budget.balance'),
        allowed_axes=('selection', 'budget', 'frequency', 'perimeter'), required_axes=('selection',),
        limitations=('Revenue, expenditure and balance must retain one selected budget perimeter and measured interval.',
                    'Year-to-date values are not silently reclassified as single-period flows.')))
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
FUND_OVERVIEW = ProductSpec("minfin.nwf.overview", commands={},
    settings={"format": "csv", "filters": {"metric": ("nwf.total", "nwf.other_assets", "nwf.liquid")}},
    product_contract=replace(_FUND, member_rules=(_SOURCE, _LIQUID),
        profiles=(replace(_FUND.profiles[0], required_metrics=()),),
        required_roles=('source_balances', 'liquid_assets'),
        cross_member_rules=tuple(ProductCrossMemberRule(kind, ('source_balances', 'liquid_assets'))
            for kind in ('same_period', 'same_unit', 'same_perimeter'))))
