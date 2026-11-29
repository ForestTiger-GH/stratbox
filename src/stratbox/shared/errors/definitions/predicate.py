"""Canonical predicate failure definitions."""
from stratbox.shared.errors.contracts import ContextField, ErrorCategory, ErrorDefinition, RetryAdvice

DEFINITIONS = (
    ErrorDefinition('predicate.invalid_operator', ErrorCategory.VALIDATION, 'Invalid operator', 'The predicate contract rejected the operation: invalid operator.', 'stratbox.shared.predicate'),
    ErrorDefinition('predicate.invalid_path', ErrorCategory.VALIDATION, 'Invalid path', 'The predicate contract rejected the operation: invalid path.', 'stratbox.shared.predicate'),
)
