"""Canonical metadata failure definitions."""
from stratbox.shared.errors.contracts import ContextField, ErrorCategory, ErrorDefinition, RetryAdvice

DEFINITIONS = (
    ErrorDefinition('metadata.mutable_dataclass', ErrorCategory.CATALOG, 'Mutable dataclass', 'The metadata contract rejected the operation: mutable dataclass.', 'stratbox.shared.metadata'),
    ErrorDefinition('metadata.nonfinite', ErrorCategory.CATALOG, 'Nonfinite', 'The metadata contract rejected the operation: nonfinite.', 'stratbox.shared.metadata'),
    ErrorDefinition('metadata.opaque_identity', ErrorCategory.CATALOG, 'Opaque identity', 'The metadata contract rejected the operation: opaque identity.', 'stratbox.shared.metadata'),
    ErrorDefinition('metadata.string_keys_required', ErrorCategory.CATALOG, 'String keys required', 'The metadata contract rejected the operation: string keys required.', 'stratbox.shared.metadata'),
)
