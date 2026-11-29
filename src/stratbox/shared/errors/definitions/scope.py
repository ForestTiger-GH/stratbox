"""Canonical scope failure definitions."""
from stratbox.shared.errors.contracts import ContextField, ErrorCategory, ErrorDefinition, RetryAdvice

DEFINITIONS = (
    ErrorDefinition('scope.cycle', ErrorCategory.EXECUTION, 'Cycle', 'The scope contract rejected the operation: cycle.', 'stratbox.shared.scope', context_schema={'subject':ContextField('reference')}),
)
