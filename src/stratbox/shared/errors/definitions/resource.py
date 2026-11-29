"""Canonical resource failure definitions."""
from stratbox.shared.errors.contracts import ContextField, ErrorCategory, ErrorDefinition, RetryAdvice

DEFINITIONS = (
    ErrorDefinition('resource.impossible_claim', ErrorCategory.RESOURCE, 'Impossible claim', 'The resource contract rejected the operation: impossible claim.', 'stratbox.shared.resource', context_schema={'subject':ContextField('reference')}),
    ErrorDefinition('resource.invalid_claim', ErrorCategory.RESOURCE, 'Invalid claim', 'The resource contract rejected the operation: invalid claim.', 'stratbox.shared.resource', context_schema={'subject':ContextField('reference')}),
)
