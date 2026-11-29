"""Canonical iteration failure definitions."""
from stratbox.shared.errors.contracts import ContextField, ErrorCategory, ErrorDefinition, RetryAdvice

DEFINITIONS = (
    ErrorDefinition('iteration.limit_without_convergence', ErrorCategory.EXECUTION, 'Limit without convergence', "The limit without convergence condition is established by ExecutionService._structural when state['pass'] >= spec.max_passes.", 'stratbox.core.execution.service', context_schema={'subject': ContextField('reference')}),
)
