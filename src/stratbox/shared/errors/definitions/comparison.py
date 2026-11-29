"""Canonical comparison failure definitions."""
from stratbox.shared.errors.contracts import ContextField, ErrorCategory, ErrorDefinition, RetryAdvice

DEFINITIONS = (
    ErrorDefinition('comparison.duplicate_grain', ErrorCategory.SEMANTIC, 'Duplicate grain', 'The comparison contract rejected the operation: duplicate grain.', 'stratbox.shared.comparison'),
)
