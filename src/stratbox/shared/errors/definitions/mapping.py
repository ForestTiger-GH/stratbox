"""Canonical mapping failure definitions."""
from stratbox.shared.errors.contracts import ContextField, ErrorCategory, ErrorDefinition, RetryAdvice

DEFINITIONS = (
    ErrorDefinition('mapping.unresolved', ErrorCategory.SEMANTIC, 'Unresolved', 'The mapping contract rejected the operation: unresolved.', 'stratbox.shared.mapping', context_schema={'subject':ContextField('reference')}),
)
