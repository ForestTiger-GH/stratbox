"""Canonical build failure definitions."""
from stratbox.shared.errors.contracts import ContextField, ErrorCategory, ErrorDefinition, RetryAdvice

DEFINITIONS = (
    ErrorDefinition('build.reference_integrity_mismatch', ErrorCategory.SEMANTIC, 'Reference integrity mismatch', 'The build contract rejected the operation: reference integrity mismatch.', 'stratbox.shared.build'),
)
