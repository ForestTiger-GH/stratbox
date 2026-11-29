"""Canonical map failure definitions."""
from stratbox.shared.errors.contracts import ContextField, ErrorCategory, ErrorDefinition, RetryAdvice

DEFINITIONS = (
    ErrorDefinition('map.completed', ErrorCategory.EXECUTION, 'Completed', 'The map contract rejected the operation: completed.', 'stratbox.shared.map', context_schema={'subject':ContextField('reference')}),
    ErrorDefinition('map.item_limit', ErrorCategory.EXECUTION, 'Item limit', 'The map contract rejected the operation: item limit.', 'stratbox.shared.map', context_schema={'subject':ContextField('reference')}),
    ErrorDefinition('map.membership_unavailable', ErrorCategory.EXECUTION, 'Membership unavailable', 'The map contract rejected the operation: membership unavailable.', 'stratbox.shared.map', context_schema={'subject':ContextField('reference')}),
)
