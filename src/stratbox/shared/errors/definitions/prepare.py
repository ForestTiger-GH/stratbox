"""Canonical prepare failure definitions."""
from stratbox.shared.errors.contracts import ContextField, ErrorCategory, ErrorDefinition, RetryAdvice

DEFINITIONS = (
    ErrorDefinition('prepare.unknown_outputs', ErrorCategory.SEMANTIC, 'Unknown outputs', 'The prepare contract rejected the operation: unknown outputs.', 'stratbox.shared.prepare'),
)
