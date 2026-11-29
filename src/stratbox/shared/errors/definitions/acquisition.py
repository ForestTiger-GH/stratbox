"""Canonical acquisition failure definitions."""
from stratbox.shared.errors.contracts import ContextField, ErrorCategory, ErrorDefinition, RetryAdvice

DEFINITIONS = (
    ErrorDefinition('acquisition.unsupported_delivery', ErrorCategory.SOURCE, 'Unsupported delivery', 'The acquisition contract rejected the operation: unsupported delivery.', 'stratbox.shared.acquisition', context_schema={'subject':ContextField('reference')}),
    ErrorDefinition('acquisition.unsupported_locator', ErrorCategory.SOURCE, 'Unsupported locator', 'The acquisition contract rejected the operation: unsupported locator.', 'stratbox.shared.acquisition', context_schema={'subject':ContextField('reference')}),
)
