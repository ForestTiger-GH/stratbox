"""Canonical coverage failure definitions."""
from stratbox.shared.errors.contracts import ContextField, ErrorCategory, ErrorDefinition, RetryAdvice

DEFINITIONS = (
    ErrorDefinition('coverage.axis_name_invalid', ErrorCategory.VALIDATION, 'Axis name invalid', 'The coverage contract rejected the operation: axis name invalid.', 'stratbox.shared.coverage'),
    ErrorDefinition('coverage.selected_members_invalid', ErrorCategory.VALIDATION, 'Selected members invalid', 'The coverage contract rejected the operation: selected members invalid.', 'stratbox.shared.coverage'),
    ErrorDefinition('coverage.selected_scope_conflict', ErrorCategory.VALIDATION, 'Selected scope conflict', 'The coverage contract rejected the operation: selected scope conflict.', 'stratbox.shared.coverage'),
    ErrorDefinition('coverage.selected_scope_invalid', ErrorCategory.VALIDATION, 'Selected scope invalid', 'The coverage contract rejected the operation: selected scope invalid.', 'stratbox.shared.coverage'),
)
