"""Canonical lineage failure definitions."""
from stratbox.shared.errors.contracts import ContextField, ErrorCategory, ErrorDefinition, RetryAdvice

DEFINITIONS = (
    ErrorDefinition('lineage.identity_invalid', ErrorCategory.SEMANTIC, 'Identity invalid', 'The lineage contract rejected the operation: identity invalid.', 'stratbox.shared.lineage'),
    ErrorDefinition('lineage.input_invalid', ErrorCategory.SEMANTIC, 'Input invalid', 'The lineage contract rejected the operation: input invalid.', 'stratbox.shared.lineage'),
    ErrorDefinition('lineage.input_required', ErrorCategory.SEMANTIC, 'Input required', 'The lineage contract rejected the operation: input required.', 'stratbox.shared.lineage'),
)
