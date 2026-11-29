"""Canonical invocation failure definitions."""
from stratbox.shared.errors.contracts import ContextField, ErrorCategory, ErrorDefinition, RetryAdvice

DEFINITIONS = (
    ErrorDefinition('invocation.action_required', ErrorCategory.INPUT, 'Action required', 'The invocation contract rejected the operation: action required.', 'stratbox.shared.invocation'),
    ErrorDefinition('invocation.constraints_invalid', ErrorCategory.INPUT, 'Constraints invalid', 'The invocation contract rejected the operation: constraints invalid.', 'stratbox.shared.invocation'),
    ErrorDefinition('invocation.input_required', ErrorCategory.INPUT, 'Input required', 'The invocation contract rejected the operation: input required.', 'stratbox.shared.invocation', context_schema={'subject':ContextField('reference')}),
    ErrorDefinition('invocation.intent_required', ErrorCategory.INPUT, 'Intent required', 'The invocation contract rejected the operation: intent required.', 'stratbox.shared.invocation'),
    ErrorDefinition('invocation.outputs_invalid', ErrorCategory.INPUT, 'Outputs invalid', 'The invocation contract rejected the operation: outputs invalid.', 'stratbox.shared.invocation'),
    ErrorDefinition('invocation.request_arguments_conflict', ErrorCategory.INPUT, 'Request arguments conflict', 'The invocation contract rejected the operation: request arguments conflict.', 'stratbox.shared.invocation', context_schema={'subject':ContextField('reference')}),
    ErrorDefinition('invocation.request_required', ErrorCategory.INPUT, 'Request required', 'The invocation contract rejected the operation: request required.', 'stratbox.shared.invocation', context_schema={'subject':ContextField('reference')}),
    ErrorDefinition('invocation.target_invalid', ErrorCategory.INPUT, 'Target invalid', 'The invocation contract rejected the operation: target invalid.', 'stratbox.shared.invocation'),
    ErrorDefinition('invocation.unknown_input', ErrorCategory.INPUT, 'Unknown input', 'The invocation contract rejected the operation: unknown input.', 'stratbox.shared.invocation', context_schema={'subject':ContextField('reference')}),
    ErrorDefinition('invocation.unknown_output', ErrorCategory.INPUT, 'Unknown output', 'The invocation contract rejected the operation: unknown output.', 'stratbox.shared.invocation', context_schema={'subject':ContextField('reference')}),
)
