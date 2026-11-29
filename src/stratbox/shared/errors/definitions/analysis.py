"""Canonical analysis failure definitions."""
from stratbox.shared.errors.contracts import ContextField, ErrorCategory, ErrorDefinition, RetryAdvice

DEFINITIONS = (
    ErrorDefinition('analysis.operation_required', ErrorCategory.SEMANTIC, 'Operation required', 'The analysis contract rejected the operation: operation required.', 'stratbox.shared.analysis'),
    ErrorDefinition('analysis.product_requires_dataset_result', ErrorCategory.SEMANTIC, 'Product requires dataset result', 'The analysis contract rejected the operation: product requires dataset result.', 'stratbox.shared.analysis'),
)
