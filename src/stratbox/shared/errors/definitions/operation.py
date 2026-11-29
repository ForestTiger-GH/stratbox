"""Canonical operation failure definitions."""
from stratbox.shared.errors.contracts import ContextField, ErrorCategory, ErrorDefinition, RetryAdvice

DEFINITIONS = (
    ErrorDefinition('operation.cancelled', ErrorCategory.SEMANTIC, 'Cancelled', 'The operation contract rejected the operation: cancelled.', 'stratbox.shared.operation'),
)
