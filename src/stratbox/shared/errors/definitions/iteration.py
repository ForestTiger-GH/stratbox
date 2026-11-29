"""Canonical iteration failure definitions."""
from stratbox.shared.errors.contracts import ContextField, ErrorCategory, ErrorDefinition, RetryAdvice

DEFINITIONS = (
    ErrorDefinition('iteration.assessed', ErrorCategory.EXECUTION, 'Assessed', 'The iteration contract rejected the operation: assessed.', 'stratbox.shared.iteration', context_schema={'subject':ContextField('reference')}),
    ErrorDefinition('iteration.limit_without_convergence', ErrorCategory.EXECUTION, 'Limit without convergence', 'The iteration contract rejected the operation: limit without convergence.', 'stratbox.shared.iteration', context_schema={'subject':ContextField('reference')}),
)
