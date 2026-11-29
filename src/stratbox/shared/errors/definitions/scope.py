"""Canonical scope failure definitions."""
from stratbox.shared.errors.contracts import ContextField, ErrorCategory, ErrorDefinition, RetryAdvice

DEFINITIONS = (
    ErrorDefinition('scope.cycle', ErrorCategory.EXECUTION, 'Cycle', 'The cycle condition is established by ExecutionService._finish.settle_scope when scope.scope_id in visiting.', 'stratbox.core.execution.service', context_schema={'subject': ContextField('reference')}),
)
