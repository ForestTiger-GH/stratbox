"""Canonical artifact failure definitions."""
from stratbox.shared.errors.contracts import ContextField, ErrorCategory, ErrorDefinition, RetryAdvice

DEFINITIONS = (
    ErrorDefinition('artifact.commit.rejected', ErrorCategory.SEMANTIC, 'Commit rejected', 'The requested immutable artifact commit was rejected before a confirmed publication was established. Review the destination preconditions and the referenced writer failure.', 'stratbox.core.publication.artifacts'),
    ErrorDefinition('artifact.commit.unknown', ErrorCategory.SEMANTIC, 'Commit unknown', 'Artifact publication may have taken effect, but its acknowledgement could not be established. Reconcile the effect identity before another write.', 'stratbox.core.publication.artifacts'),
    ErrorDefinition('artifact.materialize.rejected', ErrorCategory.SEMANTIC, 'Materialize rejected', 'Materialization to the requested destination was rejected before a confirmed publication was established. Review the writer preconditions.', 'stratbox.core.publication.artifacts'),
    ErrorDefinition('artifact.materialize.unknown', ErrorCategory.SEMANTIC, 'Materialize unknown', 'Materialization may have changed the destination, but the resulting effect could not be confirmed. Reconcile the effect identity before retrying.', 'stratbox.core.publication.artifacts'),
)
