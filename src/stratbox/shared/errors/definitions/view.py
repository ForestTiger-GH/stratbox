"""Canonical view failure definitions."""
from stratbox.shared.errors.contracts import ContextField, ErrorCategory, ErrorDefinition, RetryAdvice

DEFINITIONS = (
    ErrorDefinition('view.assessment_required', ErrorCategory.SEMANTIC, 'Assessment required', 'The view contract rejected the operation: assessment required.', 'stratbox.shared.view'),
)
