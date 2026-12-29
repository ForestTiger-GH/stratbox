"""cbr.industries.workbook canonical definition."""
from stratbox.domains.russia.cbr.errors.bindings.products import METHODS_VIEWS_PRODUCTS_PREPARE, METHODS_RENDERING_PRODUCTS_RENDER
from stratbox.actions.model.parameter_profiles import parameter_contracts
from types import MappingProxyType
from stratbox.actions.model.domains import ProductSpec, CommandSpec
from stratbox.actions.model.methods import MethodRef
from stratbox.actions.model.parameters import ParameterContract
from stratbox.domains.product_contracts import dataset_product_contract
from stratbox.shared.data.product_lifecycle import ProductLimits
from stratbox.domains.russia.cbr.products._common import ProductSettings, _INDUSTRY_TARGETS, _RENDERER, _SCOPE_AXES, _XLSX
from stratbox.domains.lifecycle import author_product

INDUSTRY_WORKBOOK = author_product(ProductSpec("cbr.industries.workbook", MappingProxyType({
    "command.view.prepare": CommandSpec(
        MethodRef("stratbox.domains.russia.cbr.methods.views.products:prepare"),
        ProductSettings("industries"),
        parameters={
            **parameter_contracts(('metrics', 'missing_display', 'observation_query', 'regions', 'require_complete_history')),
            'geography_policy': ParameterContract(str, choices=('strict', 'latest', 'as_of')),
            'geography_date': ParameterContract(str, nullable=True),
            'include_metadata': ParameterContract(bool),
        },
        direct_errors=METHODS_VIEWS_PRODUCTS_PREPARE,
    ),
    "command.product.render": CommandSpec(MethodRef("stratbox.domains.russia.cbr.methods.rendering.products:render"), ProductSettings("industries"), parameters=parameter_contracts(('format',)), direct_errors=METHODS_RENDERING_PRODUCTS_RENDER),
}), placement='industry-apk', product_contract=dataset_product_contract('cbr.industries.workbook',
    targets=_INDUSTRY_TARGETS,
    derived_targets=('cbr.corporate_lending.debt_apk', 'cbr.corporate_lending.issuance_apk'),
    slot_policy='fixed_scope', format='xlsx', media_type=_XLSX, renderer_id=_RENDERER,
    # A selected 576-row industry retains its exact source-evidence closure
    # (6,606,390 decoded bytes in the controlled baseline), plus its View and
    # qualification proofs. Ordinary products retain the default 4 MiB limit.
    limits=ProductLimits(max_proof_bytes=32 * 1024**2),
    intended_use='human', allowed_axes=_SCOPE_AXES, required_axes=('selection',), limitations=(
        'Selected industry measures preserve debt stocks, period issuance and explicit perimeter.',
        'A source-qualified table and a scientifically derived table are distinct accepted entrances.',))), scientific_scope='Representations of explicitly qualified selected input; display does not establish source truth.', limitations=('Exact selected members and qualification are required before publication.', 'Presentation does not establish source completeness or scientific validity.'))
