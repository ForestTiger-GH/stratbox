"""Canonical action failure definitions."""
from stratbox.shared.errors.contracts import ContextField, ErrorCategory, ErrorDefinition, RetryAdvice

DEFINITIONS = (
    ErrorDefinition('action.unknown', ErrorCategory.CATALOG, 'Unknown', 'The action contract rejected the operation: unknown.', 'stratbox.shared.action'),
)
