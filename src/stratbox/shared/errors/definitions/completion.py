"""Canonical completion failure definitions."""
from stratbox.shared.errors.contracts import ContextField, ErrorCategory, ErrorDefinition, RetryAdvice

DEFINITIONS = (
    ErrorDefinition('completion.invalid_outcome', ErrorCategory.EXECUTION, 'Invalid outcome', 'The completion contract rejected the operation: invalid outcome.', 'stratbox.shared.completion', context_schema={'subject':ContextField('reference')}),
    ErrorDefinition('completion.partial_not_allowed', ErrorCategory.EXECUTION, 'Partial not allowed', 'The completion contract rejected the operation: partial not allowed.', 'stratbox.shared.completion', context_schema={'subject':ContextField('reference')}),
    ErrorDefinition('completion.typed_findings_required', ErrorCategory.EXECUTION, 'Typed findings required', 'The completion contract rejected the operation: typed findings required.', 'stratbox.shared.completion', context_schema={'subject':ContextField('reference')}),
)
