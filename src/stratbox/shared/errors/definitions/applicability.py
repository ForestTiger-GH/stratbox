"""Canonical applicability failure definitions."""
from stratbox.shared.errors.contracts import ContextField, ErrorCategory, ErrorDefinition, RetryAdvice

DEFINITIONS = (
    ErrorDefinition('applicability.date', ErrorCategory.CATALOG, 'Date', 'The applicability contract rejected the operation: date.', 'stratbox.shared.applicability', context_schema={'subject':ContextField('reference')}),
    ErrorDefinition('applicability.date_range', ErrorCategory.CATALOG, 'Date range', 'The applicability contract rejected the operation: date range.', 'stratbox.shared.applicability', context_schema={'subject':ContextField('reference')}),
    ErrorDefinition('applicability.format', ErrorCategory.CATALOG, 'Format', 'The applicability contract rejected the operation: format.', 'stratbox.shared.applicability', context_schema={'subject':ContextField('reference')}),
    ErrorDefinition('applicability.predicate', ErrorCategory.CATALOG, 'Predicate', 'The applicability contract rejected the operation: predicate.', 'stratbox.shared.applicability', context_schema={'subject':ContextField('reference')}),
    ErrorDefinition('applicability.source_id', ErrorCategory.CATALOG, 'Source id', 'The applicability contract rejected the operation: source id.', 'stratbox.shared.applicability', context_schema={'subject':ContextField('reference')}),
)
