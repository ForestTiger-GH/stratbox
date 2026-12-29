"""One full CBR industry issue with clearly separated Stratbox columns."""
from types import MappingProxyType

from stratbox.actions.model.domains import ProductSpec, CommandSpec
from stratbox.actions.model.methods import MethodRef
from stratbox.actions.model.parameter_profiles import parameter_contracts
from stratbox.domains.russia.cbr.errors.bindings.products import (
    METHODS_VIEWS_PRODUCTS_PREPARE, METHODS_RENDERING_PRODUCTS_RENDER,
)
from stratbox.domains.russia.cbr.products._common import ProductSettings, _RENDERER, _SCOPE_AXES, _XLSX
from stratbox.domains.lifecycle import author_product
from stratbox.domains.product_contracts import dataset_product_contract
from stratbox.shared.data.product_lifecycle import ProductLimits


INDUSTRY_ISSUE_WORKBOOK = author_product(ProductSpec('cbr.industries.issue_workbook', MappingProxyType({
    'command.view.prepare': CommandSpec(
        MethodRef('stratbox.domains.russia.cbr.methods.views.products:prepare'),
        ProductSettings('industry_issue'), parameters=parameter_contracts(('metrics',)),
        direct_errors=METHODS_VIEWS_PRODUCTS_PREPARE),
    'command.product.render': CommandSpec(
        MethodRef(_RENDERER), ProductSettings('industry_issue'), parameters=parameter_contracts(('format',)),
        direct_errors=METHODS_RENDERING_PRODUCTS_RENDER),
}), placement='industry-issue', product_contract=dataset_product_contract('cbr.industries.issue_workbook',
    targets=('cbr.corporate_lending.debt_0105a', 'cbr.corporate_lending.issuance_0104a'),
    allowed_types=('data.source_dataset',), slot_policy='fixed_scope',
    format='xlsx', media_type=_XLSX, renderer_id=_RENDERER, intended_use='human',
    allowed_axes=_SCOPE_AXES, required_axes=('selection',),
    limits=ProductLimits(max_proof_bytes=64 * 1024**2),
    limitations=('One validated native publication, with the analytical grouping clearly marked.',))),
    scientific_scope='A presentation of one industry release and its calculated APK or APK and LPK.',
    limitations=('An issue workbook is a Wiki product and cannot serve as publisher evidence.',))
