"""Canonical format failure definitions."""
from stratbox.shared.errors.contracts import ContextField, ErrorCategory, ErrorDefinition, RetryAdvice

DEFINITIONS = (
    ErrorDefinition('format.inspection_identity_mismatch', ErrorCategory.FORMAT, 'Inspection identity mismatch', 'The format contract rejected the operation: inspection identity mismatch.', 'stratbox.shared.format', context_schema={'subject':ContextField('reference')}),
    ErrorDefinition('format.inspection_required', ErrorCategory.FORMAT, 'Inspection required', 'The format contract rejected the operation: inspection required.', 'stratbox.shared.format', context_schema={'subject':ContextField('reference')}),
    ErrorDefinition('format.unsupported', ErrorCategory.FORMAT, 'Unsupported', 'The format contract rejected the operation: unsupported.', 'stratbox.shared.format', context_schema={'subject':ContextField('reference')}),
)
