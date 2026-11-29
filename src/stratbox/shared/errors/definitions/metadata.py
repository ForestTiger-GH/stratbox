"""Canonical metadata failure definitions."""
from stratbox.shared.errors.contracts import ContextField, ErrorCategory, ErrorDefinition, RetryAdvice

DEFINITIONS = (
    ErrorDefinition('metadata.mutable_dataclass', ErrorCategory.CATALOG, 'Mutable dataclass', 'The mutable dataclass condition is established by freeze when not value.__dataclass_params__.frozen.', 'stratbox.actions.model.immutable'),
    ErrorDefinition('metadata.nonfinite', ErrorCategory.CATALOG, 'Nonfinite', "The nonfinite condition is established by canonical when value != value or value in (float('inf'), -float('inf')).", 'stratbox.actions.model.immutable'),
    ErrorDefinition('metadata.opaque_identity', ErrorCategory.CATALOG, 'Opaque identity', 'Catalog metadata contains an object without an admitted canonical identity. Supply explicit immutable values or a declared callable reference.', 'stratbox.shared.metadata', context_schema={'subject': ContextField('reference')}),
    ErrorDefinition('metadata.string_keys_required', ErrorCategory.CATALOG, 'String keys required', 'The string keys required condition is established by freeze when not _typed and any((not isinstance(key, str) for key in value)).', 'stratbox.actions.model.immutable'),
)
