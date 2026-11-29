"""Canonical port failure definitions."""
from stratbox.shared.errors.contracts import ContextField, ErrorCategory, ErrorDefinition, RetryAdvice

DEFINITIONS = (
    ErrorDefinition('port.duplicate_coverage_coordinate', ErrorCategory.CATALOG, 'Duplicate coverage coordinate', 'The port contract rejected the operation: duplicate coverage coordinate.', 'stratbox.shared.port'),
    ErrorDefinition('port.invalid_coverage_coordinate', ErrorCategory.CATALOG, 'Invalid coverage coordinate', 'The port contract rejected the operation: invalid coverage coordinate.', 'stratbox.shared.port'),
    ErrorDefinition('port.invalid_outcomes', ErrorCategory.CATALOG, 'Invalid outcomes', 'The port contract rejected the operation: invalid outcomes.', 'stratbox.shared.port'),
    ErrorDefinition('port.invalid_type', ErrorCategory.CATALOG, 'Invalid type', 'The port contract rejected the operation: invalid type.', 'stratbox.shared.port'),
)
