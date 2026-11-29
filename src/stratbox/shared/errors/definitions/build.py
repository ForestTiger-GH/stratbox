"""Canonical build failure definitions."""
from stratbox.shared.errors.contracts import ContextField, ErrorCategory, ErrorDefinition, RetryAdvice

DEFINITIONS = (
    ErrorDefinition('build.reference_integrity_mismatch', ErrorCategory.SEMANTIC, 'Reference integrity mismatch', 'The reference integrity mismatch condition is established by implementation_identity when actual != (asset.identity.sha256, asset.identity.size).', 'stratbox.shared.build'),
)
