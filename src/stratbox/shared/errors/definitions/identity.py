"""Canonical identity failure definitions."""
from stratbox.shared.errors.contracts import ContextField, ErrorCategory, ErrorDefinition, RetryAdvice

DEFINITIONS = (
    ErrorDefinition('identity.cyclic_value', ErrorCategory.SEMANTIC, 'Cyclic value', 'The identity contract rejected the operation: cyclic value.', 'stratbox.shared.identity'),
    ErrorDefinition('identity.decimal_expansion_limit', ErrorCategory.SEMANTIC, 'Decimal expansion limit', 'The identity contract rejected the operation: decimal expansion limit.', 'stratbox.shared.identity'),
    ErrorDefinition('identity.decimal_nan', ErrorCategory.SEMANTIC, 'Decimal nan', 'The identity contract rejected the operation: decimal nan.', 'stratbox.shared.identity'),
    ErrorDefinition('identity.opaque_value', ErrorCategory.SEMANTIC, 'Opaque value', 'The identity contract rejected the operation: opaque value.', 'stratbox.shared.identity'),
    ErrorDefinition('identity.structure_limit', ErrorCategory.SEMANTIC, 'Structure limit', 'The identity contract rejected the operation: structure limit.', 'stratbox.shared.identity'),
)
