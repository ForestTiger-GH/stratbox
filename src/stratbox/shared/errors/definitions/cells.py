"""Canonical cells failure definitions."""
from stratbox.shared.errors.contracts import ContextField, ErrorCategory, ErrorDefinition, RetryAdvice

DEFINITIONS = (
    ErrorDefinition('cells.scalar_invalid', ErrorCategory.FORMAT, 'Scalar invalid', 'The cells contract rejected the operation: scalar invalid.', 'stratbox.shared.cells'),
    ErrorDefinition('cells.scalar_noncanonical', ErrorCategory.FORMAT, 'Scalar noncanonical', 'The cells contract rejected the operation: scalar noncanonical.', 'stratbox.shared.cells'),
    ErrorDefinition('cells.scalar_unsupported', ErrorCategory.FORMAT, 'Scalar unsupported', 'The cells contract rejected the operation: scalar unsupported.', 'stratbox.shared.cells'),
)
