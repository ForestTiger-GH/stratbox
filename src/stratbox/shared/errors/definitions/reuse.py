"""Canonical reuse failure definitions."""
from stratbox.shared.errors.contracts import ContextField, ErrorCategory, ErrorDefinition, RetryAdvice

DEFINITIONS = (
    ErrorDefinition('reuse.boolean_policy_required', ErrorCategory.CATALOG, 'Boolean policy required', "The boolean policy required condition is established by ReuseContract.__post_init__ when any((type(getattr(self, name)) is not bool for name in ('deterministic', 'shareable', 'completed', 'observation_scoped'))).", 'stratbox.actions.model.reuse'),
    ErrorDefinition('reuse.invalid_mutation', ErrorCategory.CATALOG, 'Invalid mutation', "The invalid mutation condition is established by ReuseContract.__post_init__ when self.mutation not in {'immutable', 'isolated', 'exclusive'}.", 'stratbox.actions.model.reuse'),
    ErrorDefinition('reuse.opaque_callable_state', ErrorCategory.CATALOG, 'Opaque callable state', "The opaque callable state condition is established by code_identity when not isinstance(method, BuiltinFunctionType) or (getattr(method, '__self__', None) is not None and (not isinstance(method.__self__, ModuleType))).", 'stratbox.core.execution.values.identity'),
)
