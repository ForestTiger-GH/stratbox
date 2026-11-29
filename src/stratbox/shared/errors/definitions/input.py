"""Canonical input failure definitions."""
from stratbox.shared.errors.contracts import ContextField, ErrorCategory, ErrorDefinition, RetryAdvice

DEFINITIONS = (
    ErrorDefinition('input.condition_unavailable', ErrorCategory.INPUT, 'Condition unavailable', 'The input contract rejected the operation: condition unavailable.', 'stratbox.shared.input', context_schema={'subject':ContextField('reference')}),
    ErrorDefinition('input.payload_required', ErrorCategory.INPUT, 'Payload required', 'The input contract rejected the operation: payload required.', 'stratbox.shared.input', context_schema={'subject':ContextField('reference')}),
    ErrorDefinition('input.receipt_invalid', ErrorCategory.INPUT, 'Receipt invalid', 'The input contract rejected the operation: receipt invalid.', 'stratbox.shared.input'),
    ErrorDefinition('input.required', ErrorCategory.INPUT, 'Required', 'The input contract rejected the operation: required.', 'stratbox.shared.input', context_schema={'subject':ContextField('reference')}),
)
