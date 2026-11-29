"""Canonical machine failure definitions."""
from stratbox.shared.errors.contracts import ContextField, ErrorCategory, ErrorDefinition, RetryAdvice

DEFINITIONS = (
    ErrorDefinition('machine.invalid_projection_limit', ErrorCategory.CONFIGURATION, 'Invalid projection limit', 'The machine contract rejected the operation: invalid projection limit.', 'stratbox.shared.machine'),
    ErrorDefinition('machine.invocation_required', ErrorCategory.CONFIGURATION, 'Invocation required', 'The machine contract rejected the operation: invocation required.', 'stratbox.shared.machine'),
    ErrorDefinition('machine.nonfinite', ErrorCategory.CONFIGURATION, 'Nonfinite', 'The machine contract rejected the operation: nonfinite.', 'stratbox.shared.machine'),
    ErrorDefinition('machine.request_field_type', ErrorCategory.CONFIGURATION, 'Request field type', 'The machine contract rejected the operation: request field type.', 'stratbox.shared.machine'),
    ErrorDefinition('machine.string_keys_required', ErrorCategory.CONFIGURATION, 'String keys required', 'The machine contract rejected the operation: string keys required.', 'stratbox.shared.machine'),
    ErrorDefinition('machine.unknown_request_fields', ErrorCategory.CONFIGURATION, 'Unknown request fields', 'The machine contract rejected the operation: unknown request fields.', 'stratbox.shared.machine'),
    ErrorDefinition('machine.unsupported_projection', ErrorCategory.CONFIGURATION, 'Unsupported projection', 'The machine contract rejected the operation: unsupported projection.', 'stratbox.shared.machine'),
)
