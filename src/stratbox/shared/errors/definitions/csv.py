"""Canonical csv failure definitions."""
from stratbox.shared.errors.contracts import ContextField, ErrorCategory, ErrorDefinition, RetryAdvice

DEFINITIONS = (
    ErrorDefinition('csv.row_limit', ErrorCategory.FORMAT, 'Row limit', 'The csv contract rejected the operation: row limit.', 'stratbox.shared.csv'),
)
