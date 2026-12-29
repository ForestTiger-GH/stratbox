"""cbr.forms.workbook canonical definition."""
from stratbox.domains.russia.cbr.errors.bindings.reporting_forms import METHODS_VIEWS_PRODUCTS_FORMS_PREPARE
from stratbox.domains.russia.cbr.errors.bindings.products import METHODS_RENDERING_PRODUCTS_RENDER
from stratbox.actions.model.parameter_profiles import parameter_contracts
from types import MappingProxyType
from stratbox.actions.model.domains import Applicability, ProductSpec, CommandSpec
from stratbox.actions.model.methods import MethodRef
from stratbox.domains.product_contracts import dataset_product_contract
from stratbox.domains.russia.cbr.products._common import ProductSettings, _RENDERER, _SCOPE_AXES, _XLSX
from stratbox.domains.lifecycle import author_product

FORM_WORKBOOK = author_product(ProductSpec("cbr.forms.workbook", MappingProxyType({
    "command.view.prepare": CommandSpec(MethodRef("stratbox.domains.russia.cbr.methods.views.products:prepare"), ProductSettings("forms"), parameters=parameter_contracts(('metrics', 'missing_display', 'observation_query', 'regions', 'require_complete_history', 'subject_selection')), direct_errors=METHODS_VIEWS_PRODUCTS_FORMS_PREPARE),
    "command.product.render": CommandSpec(
        MethodRef("stratbox.domains.russia.cbr.methods.rendering.products:render"), ProductSettings("forms"),
        Applicability(optional_providers=frozenset({'excel_styles'})),
        parameters=parameter_contracts(('format',)), direct_errors=METHODS_RENDERING_PRODUCTS_RENDER),
}), placement='banking-forms', product_contract=dataset_product_contract('cbr.forms.workbook',
    targets=tuple('cbr.forms.f' + code + '.model' for code in ('101', '102', '123', '134', '135', '802', '803', '805')),
    slot_policy='fixed_scope', format='xlsx', media_type=_XLSX, renderer_id=_RENDERER,
    intended_use='human', qualification_kinds=('scientific_derivation',),
    allowed_types=('data.derived_dataset',), allowed_axes=_SCOPE_AXES,
    required_axes=('form', 'selection'), limitations=(
        'Only the declared financial form model and selected bank scope are represented.',
        'Reporting dates, year-to-date flows and stock periods retain their distinct meanings.',
        'Unknown historical layouts and unverified bank membership remain outside qualified completeness.',))), scientific_scope='Representations of explicitly qualified selected input; display does not establish source truth.', limitations=('Exact selected members and qualification are required before publication.', 'Presentation does not establish source completeness or scientific validity.'))
