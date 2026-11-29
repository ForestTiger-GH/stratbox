"""Canonical product failure definitions."""
from stratbox.shared.errors.contracts import ContextField, ErrorCategory, ErrorDefinition, RetryAdvice

DEFINITIONS = (
    ErrorDefinition('product.assessment_required', ErrorCategory.SEMANTIC, 'Assessment required', 'The assessment required condition is established by EncodedProduct.__post_init__ when self.assessment is not None and (not isinstance(self.assessment, Assessment)).', 'stratbox.shared.data.products'),
)
