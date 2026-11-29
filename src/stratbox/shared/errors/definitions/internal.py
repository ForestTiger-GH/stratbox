"""Canonical internal failure definitions."""
from stratbox.shared.errors.contracts import ContextField, ErrorCategory, ErrorDefinition, RetryAdvice

DEFINITIONS = (
    ErrorDefinition('internal.error', ErrorCategory.INTERNAL, 'Error', 'An unexpected implementation failure occurred. Only its exception class and logical origin are disclosed.', 'stratbox.shared.internal', default_retry=RetryAdvice.INSPECT_DEFECT, context_schema={'exception_type':ContextField('reference')}),
)
