"""Canonical rule failure definitions."""
from stratbox.shared.errors.contracts import ContextField, ErrorCategory, ErrorDefinition, RetryAdvice

DEFINITIONS = (
    ErrorDefinition('rule.default_primary', ErrorCategory.SEMANTIC, 'Default primary', 'The rule contract rejected the operation: default primary.', 'stratbox.shared.rule'),
)
