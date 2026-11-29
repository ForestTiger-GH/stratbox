"""Canonical sdk failure definitions."""
from stratbox.shared.errors.contracts import ContextField, ErrorCategory, ErrorDefinition, RetryAdvice

DEFINITIONS = (
    ErrorDefinition('sdk.action_required', ErrorCategory.CONFIGURATION, 'Action required', 'The sdk contract rejected the operation: action required.', 'stratbox.shared.sdk'),
    ErrorDefinition('sdk.closed', ErrorCategory.CONFIGURATION, 'Closed', 'The sdk contract rejected the operation: closed.', 'stratbox.shared.sdk'),
    ErrorDefinition('sdk.intent_arguments', ErrorCategory.CONFIGURATION, 'Intent arguments', 'The sdk contract rejected the operation: intent arguments.', 'stratbox.shared.sdk'),
    ErrorDefinition('sdk.kind_invalid', ErrorCategory.CONFIGURATION, 'Kind invalid', 'The sdk contract rejected the operation: kind invalid.', 'stratbox.shared.sdk'),
    ErrorDefinition('sdk.page_invalid', ErrorCategory.CONFIGURATION, 'Page invalid', 'The sdk contract rejected the operation: page invalid.', 'stratbox.shared.sdk'),
    ErrorDefinition('sdk.prepared_plan_arguments', ErrorCategory.CONFIGURATION, 'Prepared plan arguments', 'The sdk contract rejected the operation: prepared plan arguments.', 'stratbox.shared.sdk'),
    ErrorDefinition('sdk.query_invalid', ErrorCategory.CONFIGURATION, 'Query invalid', 'The sdk contract rejected the operation: query invalid.', 'stratbox.shared.sdk'),
    ErrorDefinition('sdk.request_arguments', ErrorCategory.CONFIGURATION, 'Request arguments', 'The sdk contract rejected the operation: request arguments.', 'stratbox.shared.sdk'),
    ErrorDefinition('sdk.snapshot_arguments', ErrorCategory.CONFIGURATION, 'Snapshot arguments', 'The sdk contract rejected the operation: snapshot arguments.', 'stratbox.shared.sdk'),
)
