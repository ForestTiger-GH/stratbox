"""Canonical comparison failure definitions."""
from stratbox.shared.errors.contracts import ContextField, ErrorCategory, ErrorDefinition, RetryAdvice

DEFINITIONS = (
    ErrorDefinition('comparison.duplicate_grain', ErrorCategory.SEMANTIC, 'Duplicate grain', 'The duplicate grain condition is established by observations_compare when key in values.', 'stratbox.shared.data.datasets.calculations'),
)
