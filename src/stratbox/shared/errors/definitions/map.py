"""Canonical map failure definitions."""
from stratbox.shared.errors.contracts import ContextField, ErrorCategory, ErrorDefinition, RetryAdvice

DEFINITIONS = (
    ErrorDefinition('map.item_limit', ErrorCategory.EXECUTION, 'Item limit', 'The item limit condition is established by ExecutionService._structural when len(items) > spec.max_items.', 'stratbox.core.execution.service', context_schema={'subject': ContextField('reference')}),
    ErrorDefinition('map.membership_unavailable', ErrorCategory.EXECUTION, 'Membership unavailable', "The membership unavailable condition is established by ExecutionService._structural when kind == 'map'.", 'stratbox.core.execution.service', context_schema={'subject': ContextField('reference')}),
)
