"""Canonical analysis failure definitions."""
from stratbox.shared.errors.contracts import ContextField, ErrorCategory, ErrorDefinition, RetryAdvice

DEFINITIONS = (
    ErrorDefinition('analysis.operation_required', ErrorCategory.SEMANTIC, 'Operation required', "The operation required condition is established by analysis when child.kind != 'operation'.", 'stratbox.actions.scenarios.analysis._recipe'),
    ErrorDefinition('analysis.product_requires_dataset_result', ErrorCategory.SEMANTIC, 'Product requires dataset result', "The product requires dataset result condition is established by analysis when 'dataset' not in outputs.", 'stratbox.actions.scenarios.analysis._recipe'),
)
