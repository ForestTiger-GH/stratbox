"""cbr.escrow.history canonical definition."""
from stratbox.domains.russia.cbr.errors.bindings.products import METHODS_VIEWS_PRODUCTS_PREPARE, METHODS_RENDERING_PRODUCTS_RENDER
from stratbox.actions.model.parameter_profiles import parameter_contracts
from types import MappingProxyType
from stratbox.actions.model.domains import ProductSpec, CommandSpec
from stratbox.actions.model.methods import MethodRef
from stratbox.domains.product_contracts import dataset_product_contract
from stratbox.domains.russia.cbr.products._common import ESCROW_CONTENT, _RENDERER, _SCOPE_AXES, _XLSX
from stratbox.domains.lifecycle import author_product

ESCROW_HISTORY = author_product(ProductSpec("cbr.escrow.history", MappingProxyType({
    "command.view.prepare": CommandSpec(MethodRef("stratbox.domains.russia.cbr.methods.views.products:prepare"), ESCROW_CONTENT, parameters=parameter_contracts(('metrics', 'missing_display', 'observation_query', 'regions', 'geography_issue', 'require_complete_history')), direct_errors=METHODS_VIEWS_PRODUCTS_PREPARE),
    "command.product.render": CommandSpec(MethodRef("stratbox.domains.russia.cbr.methods.rendering.products:render"), ESCROW_CONTENT, parameters=parameter_contracts(('format',)), direct_errors=METHODS_RENDERING_PRODUCTS_RENDER),
}), placement='escrow-history', product_contract=dataset_product_contract('cbr.escrow.history',
    targets=('cbr.project_finance.escrow',), slot_policy='rolling_window', format='xlsx',
    media_type=_XLSX, renderer_id=_RENDERER, intended_use='human',
    metrics=tuple(sheet.metric for sheet in ESCROW_CONTENT.sheets),
    sheets=tuple(sheet.name for sheet in ESCROW_CONTENT.sheets), allowed_axes=_SCOPE_AXES,
    required_axes=('selection',), completeness='complete', limitations=(
        'Ten declared escrow measures must be present in the selected qualified history.',
        'Geography and history closure are limited to independently selected, accepted source scope.',))), scientific_scope='Representations of explicitly qualified selected input; display does not establish source truth.', limitations=('Exact selected members and qualification are required before publication.', 'Presentation does not establish source completeness or scientific validity.'))
