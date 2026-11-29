"""Canonical readiness failure definitions."""
from stratbox.shared.errors.contracts import ContextField, ErrorCategory, ErrorDefinition, RetryAdvice

DEFINITIONS = (
    ErrorDefinition('readiness.status_invalid', ErrorCategory.CONFIGURATION, 'Status invalid', 'The readiness contract rejected the operation: status invalid.', 'stratbox.shared.readiness'),
)
