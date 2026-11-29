"""Canonical resource failure definitions."""
from stratbox.shared.errors.contracts import ContextField, ErrorCategory, ErrorDefinition, RetryAdvice

DEFINITIONS = (
    ErrorDefinition('resource.impossible_claim', ErrorCategory.RESOURCE, 'Impossible claim', 'The impossible claim condition is established by ExecutionService.submit when amount > self._capacity(resource).', 'stratbox.core.execution.service', context_schema={'subject': ContextField('reference')}),
    ErrorDefinition('resource.invalid_claim', ErrorCategory.RESOURCE, 'Invalid claim', 'The invalid claim condition is established by validate_plan when any((type(amount) is not int or amount < 0 for amount in claims.values())).', 'stratbox.actions.plan.validation', context_schema={'subject': ContextField('reference')}),
)
