"""Canonical observations failure definitions."""
from stratbox.shared.errors.contracts import ContextField, ErrorCategory, ErrorDefinition, RetryAdvice

DEFINITIONS = (
    ErrorDefinition('observations.datasets_required', ErrorCategory.SEMANTIC, 'Datasets required', 'The observations contract rejected the operation: datasets required.', 'stratbox.shared.observations'),
    ErrorDefinition('observations.duplicate_grain', ErrorCategory.SEMANTIC, 'Duplicate grain', 'The observations contract rejected the operation: duplicate grain.', 'stratbox.shared.observations', context_schema={'subject':ContextField('reference')}),
    ErrorDefinition('observations.semantic_mismatch', ErrorCategory.SEMANTIC, 'Semantic mismatch', 'The observations contract rejected the operation: semantic mismatch.', 'stratbox.shared.observations'),
    ErrorDefinition('observations.source_mismatch', ErrorCategory.SEMANTIC, 'Source mismatch', 'The observations contract rejected the operation: source mismatch.', 'stratbox.shared.observations'),
)
