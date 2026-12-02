"""Sors products failures."""
from stratbox.shared.errors import ContextField, ErrorCategory, ErrorDefinition, RetryAdvice
from stratbox.domains.cbr.errors._fields import _FORM_PERIOD, _refs, _counts

DEFINITIONS = (
        ErrorDefinition('sors.prepared_view_required', ErrorCategory.SEMANTIC, 'Prepared view required', 'The prepared view required condition is established by product_render when not isinstance(value, View) or not isinstance(value.value, SorsViewPack).', 'stratbox.domains.cbr.calculations.sors.products'),
        ErrorDefinition('sors.product_certified_result_required', ErrorCategory.SEMANTIC, 'Product certified result required', 'The product certified result required condition is established by view_prepare when not isinstance(result, (SorsRestorationResult, SorsCrosswalkResult)).', 'stratbox.domains.cbr.calculations.sors.products'),
        ErrorDefinition('sors.product_request_invalid', ErrorCategory.SEMANTIC, 'Product request invalid', 'The product request invalid condition is established by view_prepare when not isinstance(request, SorsWorkbookRequest).', 'stratbox.domains.cbr.calculations.sors.products'),
        ErrorDefinition('sors.view_sheet_invalid', ErrorCategory.SEMANTIC, 'View sheet invalid', "The view sheet invalid condition is established by validate_view_pack when any((not isinstance(name, str) or not 1 <= len(name) <= 31 or re.search('[:\\\\\\\\/?*\\\\[\\\\]]', name) for name in names)) or len({name.casefold() for name in names}) != len(names).", 'stratbox.domains.cbr.products.corporate_lending.sors.validation', context_schema={'subject': ContextField('reference')}),
        ErrorDefinition('sors.view_source_identity_required', ErrorCategory.SEMANTIC, 'View source identity required', 'The view source identity required condition is established by validate_view_pack when require_seal and value.source_identity is None.', 'stratbox.domains.cbr.products.corporate_lending.sors.validation', context_schema={'subject': ContextField('reference')}),
        ErrorDefinition('sors.views_invalid', ErrorCategory.SEMANTIC, 'Views invalid', 'The views invalid condition is established by validate_view_pack when not isinstance(value, SorsViewPack) or not value.tables.', 'stratbox.domains.cbr.products.corporate_lending.sors.validation', context_schema={'subject': ContextField('reference')}),
)
