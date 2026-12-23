"""minfin / products / budget overview."""
from stratbox.domains.lifecycle import author_product
from stratbox.actions.model.domains import ProductSpec
from stratbox.domains.product_contracts import dataset_product_contract


BUDGET_OVERVIEW = author_product(ProductSpec("minfin.budget.overview", commands={},
    settings={"format": "csv",
              "columns": ("metric", "perimeter", "frequency", "period", "value_basis", "unit", "scale", "value", "value_status"),
              "filters": {"metric": ("budget.revenue", "budget.expenditure", "budget.balance")}},
    placement='budget-overview', product_contract=dataset_product_contract('minfin.budget.overview',
        targets=tuple('minfin.' + family + '.' + frequency
            for family in ('fedbud.annex3', 'conbud', 'subbud')
            for frequency in ('monthly', 'quarterly', 'annual')),
        slot_policy='fixed_scope', format='csv', media_type='text/csv',
        renderer_id='stratbox.core.commands.products:product_render', intended_use='machine',
        metrics=('budget.revenue', 'budget.expenditure', 'budget.balance'),
        allowed_axes=('selection', 'budget', 'frequency', 'perimeter'), required_axes=('selection',),
        limitations=('Revenue, expenditure and balance must retain one selected budget perimeter and measured interval.',
                    'Year-to-date values are not silently reclassified as single-period flows.'))), scientific_scope='Reviewed fiscal revenue, expenditure and balance for explicitly selected budget scope and interval.', limitations=('The exact product contract controls required members and selected scope.', 'Rendering and publication do not establish independent source truth or historical coverage.'))
