"""Diagnostics for the regional mart's product-specific admission gates."""

from stratbox.shared.errors.contracts import ContextField, ErrorCategory, ErrorDefinition

DEFINITIONS = (
    ErrorDefinition('regional_mart.input_invalid', ErrorCategory.INPUT, 'Regional input rejected',
        'The pinned snapshot, a selected input representation, or a requested projection failed its contract.',
        'stratbox.actions.products.regional_mart', context_schema={
            'subject': ContextField('reference'), 'reason': ContextField('text', max_length=400)}),
    ErrorDefinition('regional_mart.coverage_incomplete', ErrorCategory.VALIDATION, 'Regional coverage incomplete',
        'This request requires complete independently declared regional coverage.',
        'stratbox.actions.products.regional_mart', context_schema={'subject': ContextField('reference')}),
    ErrorDefinition('regional_mart.workbook_invalid', ErrorCategory.VALIDATION, 'Regional workbook rejected',
        'A workbook failed the byte, projection or navigation contract of the exact matrix.',
        'stratbox.actions.products.regional_mart', context_schema={'reason': ContextField('text', max_length=400)}),
)
