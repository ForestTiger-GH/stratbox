"""Canonical artifact failure definitions."""
from stratbox.shared.errors.contracts import ContextField, ErrorCategory, ErrorDefinition, RetryAdvice

DEFINITIONS = (
    ErrorDefinition('artifact.commit.rejected', ErrorCategory.SEMANTIC, 'Commit rejected', 'The artifact contract rejected the operation: commit rejected.', 'stratbox.shared.artifact'),
    ErrorDefinition('artifact.commit.unknown', ErrorCategory.SEMANTIC, 'Commit unknown', 'The artifact contract rejected the operation: commit unknown.', 'stratbox.shared.artifact'),
    ErrorDefinition('artifact.materialize.rejected', ErrorCategory.SEMANTIC, 'Materialize rejected', 'The artifact contract rejected the operation: materialize rejected.', 'stratbox.shared.artifact'),
    ErrorDefinition('artifact.materialize.unknown', ErrorCategory.SEMANTIC, 'Materialize unknown', 'The artifact contract rejected the operation: materialize unknown.', 'stratbox.shared.artifact'),
)
