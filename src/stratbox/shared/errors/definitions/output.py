"""Canonical output failure definitions."""
from stratbox.shared.errors.contracts import ContextField, ErrorCategory, ErrorDefinition, RetryAdvice

DEFINITIONS = (
    ErrorDefinition('output.mapping_required', ErrorCategory.EXECUTION, 'Mapping required', 'The output contract rejected the operation: mapping required.', 'stratbox.shared.output', context_schema={'subject':ContextField('reference')}),
    ErrorDefinition('output.reported', ErrorCategory.EXECUTION, 'Reported', 'The output contract rejected the operation: reported.', 'stratbox.shared.output', context_schema={'subject':ContextField('reference')}),
    ErrorDefinition('output.required', ErrorCategory.EXECUTION, 'Required', 'The output contract rejected the operation: required.', 'stratbox.shared.output', context_schema={'subject':ContextField('reference')}),
    ErrorDefinition('output.unknown', ErrorCategory.EXECUTION, 'Unknown', 'The output contract rejected the operation: unknown.', 'stratbox.shared.output', context_schema={'subject':ContextField('reference')}),
)
