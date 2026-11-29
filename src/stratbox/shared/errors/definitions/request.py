"""Canonical request failure definitions."""
from stratbox.shared.errors.contracts import ContextField, ErrorCategory, ErrorDefinition, RetryAdvice

DEFINITIONS = (
    ErrorDefinition('request.ambiguous_body', ErrorCategory.INPUT, 'Ambiguous body', 'The request contract rejected the operation: ambiguous body.', 'stratbox.shared.request'),
    ErrorDefinition('request.invalid', ErrorCategory.INPUT, 'Invalid', 'The request contract rejected the operation: invalid.', 'stratbox.shared.request'),
    ErrorDefinition('request.locator_required', ErrorCategory.INPUT, 'Locator required', 'The request contract rejected the operation: locator required.', 'stratbox.shared.request'),
)
