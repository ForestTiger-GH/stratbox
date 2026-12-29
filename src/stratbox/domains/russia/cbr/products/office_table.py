"""cbr.offices.table canonical definition."""
from stratbox.domains.russia.cbr.errors.bindings.products import METHODS_VIEWS_PRODUCTS_PREPARE, METHODS_RENDERING_PRODUCTS_RENDER
from stratbox.actions.model.parameter_profiles import parameter_contracts
from types import MappingProxyType
from stratbox.actions.model.domains import ProductSpec, CommandSpec
from stratbox.actions.model.methods import MethodRef
from stratbox.domains.product_contracts import dataset_product_contract
from stratbox.domains.russia.cbr.products._common import ProductSettings, _RENDERER, _SCOPE_AXES, _XLSX
from stratbox.domains.lifecycle import author_product

OFFICE_TABLE = author_product(ProductSpec("cbr.offices.table", MappingProxyType({
    "command.view.prepare": CommandSpec(MethodRef("stratbox.domains.russia.cbr.methods.views.products:prepare"), ProductSettings("offices"), parameters=parameter_contracts(('metrics', 'missing_display', 'observation_query', 'regions', 'require_complete_history')), direct_errors=METHODS_VIEWS_PRODUCTS_PREPARE),
    "command.product.render": CommandSpec(MethodRef("stratbox.domains.russia.cbr.methods.rendering.products:render"), ProductSettings("offices"), parameters=parameter_contracts(('format',)), direct_errors=METHODS_RENDERING_PRODUCTS_RENDER),
}), placement='bank-offices', product_contract=dataset_product_contract('cbr.offices.table',
    targets=('cbr.service_network.bank_offices', 'cbr.service_network.territorial_offices'),
    slot_policy='fixed_scope', format='xlsx', media_type=_XLSX, renderer_id=_RENDERER,
    intended_use='human', allowed_axes=_SCOPE_AXES, required_axes=('selection',), limitations=(
        'The report covers the selected office inventory and its actual capture or observation date.',
        'An observed inventory does not establish a complete historical office universe.',))), scientific_scope='Representations of explicitly qualified selected input; display does not establish source truth.', limitations=('Exact selected members and qualification are required before publication.', 'Presentation does not establish source completeness or scientific validity.'))
