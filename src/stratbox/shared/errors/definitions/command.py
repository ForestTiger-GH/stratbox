"""Canonical command failure definitions."""
from stratbox.shared.errors.contracts import ContextField, ErrorCategory, ErrorDefinition, RetryAdvice

DEFINITIONS = (
    ErrorDefinition('command.invalid_resources', ErrorCategory.CATALOG, 'Invalid resources', 'The command contract rejected the operation: invalid resources.', 'stratbox.shared.command'),
    ErrorDefinition('command.method_required', ErrorCategory.CATALOG, 'Method required', 'The command contract rejected the operation: method required.', 'stratbox.shared.command'),
    ErrorDefinition('command.specification_required', ErrorCategory.CATALOG, 'Specification required', 'The command contract rejected the operation: specification required.', 'stratbox.shared.command'),
)
