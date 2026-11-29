"""Canonical prepare failure definitions."""
from stratbox.shared.errors.contracts import ContextField, ErrorCategory, ErrorDefinition, RetryAdvice

DEFINITIONS = (
    ErrorDefinition('prepare.unknown_outputs', ErrorCategory.SEMANTIC, 'Unknown outputs', 'The unknown outputs condition is established by normalize_intent when unknown.', 'stratbox.actions.preparation.intent', context_schema={'subject': ContextField('reference')}),
)
