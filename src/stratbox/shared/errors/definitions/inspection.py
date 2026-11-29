"""Canonical inspection failure definitions."""
from stratbox.shared.errors.contracts import ContextField, ErrorCategory, ErrorDefinition, RetryAdvice

DEFINITIONS = (
    ErrorDefinition('inspection.content_types_limit', ErrorCategory.INPUT, 'Content types limit', 'The inspection contract rejected the operation: content types limit.', 'stratbox.shared.inspection'),
    ErrorDefinition('inspection.content_types_size_mismatch', ErrorCategory.INPUT, 'Content types size mismatch', 'The inspection contract rejected the operation: content types size mismatch.', 'stratbox.shared.inspection'),
    ErrorDefinition('inspection.identity_and_format_required', ErrorCategory.INPUT, 'Identity and format required', 'The inspection contract rejected the operation: identity and format required.', 'stratbox.shared.inspection'),
)
