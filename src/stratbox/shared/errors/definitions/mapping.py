"""Canonical mapping failure definitions."""
from stratbox.shared.errors.contracts import ContextField, ErrorCategory, ErrorDefinition, RetryAdvice

DEFINITIONS = (
    ErrorDefinition('mapping.unresolved', ErrorCategory.SEMANTIC, 'Unresolved', 'The unresolved condition is established by observations_align when converted.get(axis) not in mapping.', 'stratbox.shared.data.datasets.operations', context_schema={'subject': ContextField('reference')}),
)
