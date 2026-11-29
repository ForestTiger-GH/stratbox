"""Canonical reuse failure definitions."""
from stratbox.shared.errors.contracts import ContextField, ErrorCategory, ErrorDefinition, RetryAdvice

DEFINITIONS = (
    ErrorDefinition('reuse.boolean_policy_required', ErrorCategory.CATALOG, 'Boolean policy required', 'The reuse contract rejected the operation: boolean policy required.', 'stratbox.shared.reuse'),
    ErrorDefinition('reuse.invalid_mutation', ErrorCategory.CATALOG, 'Invalid mutation', 'The reuse contract rejected the operation: invalid mutation.', 'stratbox.shared.reuse'),
    ErrorDefinition('reuse.opaque_callable_state', ErrorCategory.CATALOG, 'Opaque callable state', 'The reuse contract rejected the operation: opaque callable state.', 'stratbox.shared.reuse'),
)
