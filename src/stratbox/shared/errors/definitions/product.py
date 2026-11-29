"""Canonical product failure definitions."""
from stratbox.shared.errors.contracts import ContextField, ErrorCategory, ErrorDefinition, RetryAdvice

DEFINITIONS = (
    ErrorDefinition('product.assessment_required', ErrorCategory.SEMANTIC, 'Assessment required', 'The product contract rejected the operation: assessment required.', 'stratbox.shared.product'),
)
