"""Canonical view failure definitions."""
from stratbox.shared.errors.contracts import ContextField, ErrorCategory, ErrorDefinition, RetryAdvice

DEFINITIONS = (
    ErrorDefinition('view.assessment_required', ErrorCategory.SEMANTIC, 'Assessment required', 'The assessment required condition is established by View.__post_init__ when assessment is not None and (not isinstance(assessment, Assessment)).', 'stratbox.shared.data.products'),
)
