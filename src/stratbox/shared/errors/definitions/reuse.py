"""Canonical reuse failure definitions."""
from stratbox.shared.errors.contracts import ContextField, ErrorCategory, ErrorDefinition, RetryAdvice

DEFINITIONS = (
    ErrorDefinition('reuse.boolean_policy_required', ErrorCategory.CATALOG, 'Boolean policy required', "The boolean policy required condition is established by ReuseContract.__post_init__ when any((type(getattr(self, name)) is not bool for name in ('deterministic', 'shareable', 'completed', 'observation_scoped'))).", 'stratbox.actions.model.reuse'),
    ErrorDefinition('reuse.invalid_mutation', ErrorCategory.CATALOG, 'Invalid mutation', "The invalid mutation condition is established by ReuseContract.__post_init__ when self.mutation not in {'immutable', 'isolated', 'exclusive'}.", 'stratbox.actions.model.reuse'),
    ErrorDefinition('reuse.inconsistent_policy', ErrorCategory.CATALOG, 'Inconsistent reuse policy', 'The reuse flags must describe an independent invocation, deterministic work or a live observation.', 'stratbox.actions.model.reuse'),
    ErrorDefinition('reuse.contract_required', ErrorCategory.CATALOG, 'Reuse contract required', 'An authored reuse policy must be a ReuseContract.', 'stratbox.actions.model.reuse'),
    ErrorDefinition('reuse.incompatible_effects', ErrorCategory.CATALOG, 'Effects prohibit reuse', 'Reuse of effectful work is limited to network reads during a live observation.', 'stratbox.actions.model.reuse'),
    ErrorDefinition('reuse.mutable_state', ErrorCategory.CATALOG, 'Mutable state prohibits reuse', 'A standard handler that observes mutable state must execute independently.', 'stratbox.actions.commands._contracts'),
    ErrorDefinition('reuse.invalid_dependency', ErrorCategory.CATALOG, 'Invalid work dependency', 'A work dependency requires a supported kind and bounded nonempty name and reference strings.', 'stratbox.actions.model.reuse'),
    ErrorDefinition('reuse.invalid_dependencies', ErrorCategory.CATALOG, 'Invalid work dependency declarations', 'A method declares at most 32 work dependencies in a tuple with unique names.', 'stratbox.actions.model.methods'),
    ErrorDefinition('reuse.dependency_required', ErrorCategory.CATALOG, 'Work dependency required', 'Every entry in the declared dependency tuple must be a WorkDependency.', 'stratbox.actions.model.methods'),
    ErrorDefinition('reuse.opaque_callable_state', ErrorCategory.CATALOG, 'Opaque callable state', "The opaque callable state condition is established by code_identity when not isinstance(method, BuiltinFunctionType) or (getattr(method, '__self__', None) is not None and (not isinstance(method.__self__, ModuleType))).", 'stratbox.core.execution.values.identity'),
)
