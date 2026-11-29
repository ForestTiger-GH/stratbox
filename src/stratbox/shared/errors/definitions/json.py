"""Canonical json failure definitions."""
from stratbox.shared.errors.contracts import ContextField, ErrorCategory, ErrorDefinition, RetryAdvice

DEFINITIONS = (
    ErrorDefinition('json.duplicate_key', ErrorCategory.FORMAT, 'Duplicate key', 'The json contract rejected the operation: duplicate key.', 'stratbox.shared.json'),
    ErrorDefinition('json.nonfinite', ErrorCategory.FORMAT, 'Nonfinite', 'The json contract rejected the operation: nonfinite.', 'stratbox.shared.json'),
)
