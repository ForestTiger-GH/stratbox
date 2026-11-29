"""Canonical scientific failure definitions."""
from stratbox.shared.errors.contracts import ContextField, ErrorCategory, ErrorDefinition, RetryAdvice

DEFINITIONS = (
    ErrorDefinition('scientific.binding_unavailable', ErrorCategory.SEMANTIC, 'Binding unavailable', 'The scientific contract rejected the operation: binding unavailable.', 'stratbox.shared.scientific', context_schema={'subject':ContextField('reference')}),
)
