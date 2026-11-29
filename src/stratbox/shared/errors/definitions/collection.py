"""Canonical collection failure definitions."""
from stratbox.shared.errors.contracts import ContextField, ErrorCategory, ErrorDefinition, RetryAdvice

DEFINITIONS = (
    ErrorDefinition('collection.completed', ErrorCategory.EXECUTION, 'Completed', 'The collection contract rejected the operation: completed.', 'stratbox.shared.collection', context_schema={'subject':ContextField('reference')}),
    ErrorDefinition('collection.minimum_members_not_met', ErrorCategory.EXECUTION, 'Minimum members not met', 'The collection contract rejected the operation: minimum members not met.', 'stratbox.shared.collection', context_schema={'subject':ContextField('reference')}),
)
