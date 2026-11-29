"""Canonical readiness failure definitions."""
from stratbox.shared.errors.contracts import ContextField, ErrorCategory, ErrorDefinition, RetryAdvice

DEFINITIONS = (
    ErrorDefinition('readiness.limit_invalid', ErrorCategory.VALIDATION, 'Invalid readiness inspection limit',
        'Readiness inspection command, check, diagnostic, text and byte bounds must be positive integers within the supported range.',
        'stratbox.sdk.readiness'),
    ErrorDefinition('readiness.capacity_exhausted', ErrorCategory.RESOURCE,
        'Readiness inspection capacity exhausted',
        'Readiness inspection reached its configured command, check or diagnostic bound. The truncated inspection does not authorize execution.',
        'stratbox.sdk.readiness', default_retry=RetryAdvice.AFTER_RESOURCE_REVIEW,
        context_schema={'dimension': ContextField('enum', required=True, allowed_values=('checks', 'diagnostics', 'commands', 'text', 'bytes')),
                        'current': ContextField('int', required=True, minimum=0),
                        'limit': ContextField('int', required=True, minimum=1)}),
    ErrorDefinition('readiness.status_invalid', ErrorCategory.CONFIGURATION, 'Status invalid', "The status invalid condition is established by ReadinessCheck.__post_init__ when self.status not in {'ready', 'deferred', 'blocked'}.", 'stratbox.sdk.readiness'),
)
