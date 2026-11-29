"""Canonical table failure definitions."""
from stratbox.shared.errors.contracts import ContextField, ErrorCategory, ErrorDefinition, RetryAdvice

DEFINITIONS = (
    ErrorDefinition('table.semantic_specification_required', ErrorCategory.SCHEMA, 'Semantic specification required', 'The table contract rejected the operation: semantic specification required.', 'stratbox.shared.table'),
    ErrorDefinition('table.source_specification_required', ErrorCategory.SCHEMA, 'Source specification required', 'The table contract rejected the operation: source specification required.', 'stratbox.shared.table'),
)
