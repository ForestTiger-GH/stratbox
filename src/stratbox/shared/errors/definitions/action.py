"""Canonical action failure definitions."""
from stratbox.shared.errors.contracts import ContextField, ErrorCategory, ErrorDefinition, RetryAdvice

DEFINITIONS = (
    ErrorDefinition('action.unknown', ErrorCategory.CATALOG, 'Unknown', 'No action definition resolves the requested identity in the selected immutable catalog.', 'stratbox.shared.action'),
)
