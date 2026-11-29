"""Canonical collection failure definitions."""
from stratbox.shared.errors.contracts import ContextField, ErrorCategory, ErrorDefinition, RetryAdvice

DEFINITIONS = (
    ErrorDefinition('collection.minimum_members_not_met', ErrorCategory.EXECUTION, 'Minimum members not met', 'The minimum members not met condition is established by ExecutionService._structural when len(values) < spec.min_items.', 'stratbox.core.execution.service', context_schema={'subject': ContextField('reference')}),
)
