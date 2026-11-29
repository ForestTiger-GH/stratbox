"""Canonical method failure definitions."""
from stratbox.shared.errors.contracts import ContextField, ErrorCategory, ErrorDefinition, RetryAdvice

DEFINITIONS = (
    ErrorDefinition('method.invalid_locator', ErrorCategory.CATALOG, 'Invalid locator', 'The method contract rejected the operation: invalid locator.', 'stratbox.shared.method'),
    ErrorDefinition('method.not_callable', ErrorCategory.CATALOG, 'Not callable', 'The method contract rejected the operation: not callable.', 'stratbox.shared.method'),
)
