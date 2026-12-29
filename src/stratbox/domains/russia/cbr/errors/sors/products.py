"""Sors products failures."""
from stratbox.shared.errors import ContextField, ErrorCategory, ErrorDefinition, RetryAdvice
from stratbox.domains.russia.cbr.errors._fields import _FORM_PERIOD, _refs, _counts

DEFINITIONS = (
        ErrorDefinition('sors.prepared_view_required', ErrorCategory.SEMANTIC, 'Prepared SORS view required', 'SORS rendering requires a prepared workbook view containing a SORS view pack; the supplied value does not provide one.', 'stratbox.domains.russia.cbr.calculations.sors.products'),
        ErrorDefinition('sors.product_certified_result_required', ErrorCategory.SEMANTIC, 'SORS calculation result required', 'Workbook preparation requires a SORS restoration or crosswalk result, supplied directly or as the native result of a dataset.', 'stratbox.domains.russia.cbr.calculations.sors.products'),
        ErrorDefinition('sors.product_request_invalid', ErrorCategory.SEMANTIC, 'Invalid SORS workbook request', 'The supplied request is not a SORS workbook request, so its table selections and worksheet options cannot be applied.', 'stratbox.domains.russia.cbr.calculations.sors.products'),
        ErrorDefinition('sors.view_sheet_invalid', ErrorCategory.SEMANTIC, 'Invalid SORS worksheet name', 'A worksheet name is empty, exceeds 31 characters, contains a colon, slash, backslash, question mark, asterisk or square bracket, or duplicates another name ignoring case.', 'stratbox.domains.russia.cbr.products.corporate_lending.sors.validation', context_schema={'subject': ContextField('reference')}),
        ErrorDefinition('sors.view_source_identity_required', ErrorCategory.SEMANTIC, 'SORS view source identity required', 'The prepared SORS workbook lacks the source identity required by this validation request.', 'stratbox.domains.russia.cbr.products.corporate_lending.sors.validation', context_schema={'subject': ContextField('reference')}),
        ErrorDefinition('sors.views_invalid', ErrorCategory.SEMANTIC, 'Invalid SORS view pack', 'The supplied value does not provide a SORS view pack with at least one table.', 'stratbox.domains.russia.cbr.products.corporate_lending.sors.validation', context_schema={'subject': ContextField('reference')}),
)
