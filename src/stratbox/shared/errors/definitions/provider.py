"""Canonical provider failure definitions."""
from stratbox.shared.errors.contracts import ContextField, ErrorCategory, ErrorDefinition, RetryAdvice

DEFINITIONS = (
    ErrorDefinition('provider.binding_conflict', ErrorCategory.CONFIGURATION, 'Binding conflict', 'The provider contract rejected the operation: binding conflict.', 'stratbox.core.provider'),
    ErrorDefinition('provider.binding_mismatch', ErrorCategory.CONFIGURATION, 'Binding mismatch', 'The provider contract rejected the operation: binding mismatch.', 'stratbox.core.provider'),
    ErrorDefinition('provider.capability_missing', ErrorCategory.CONFIGURATION, 'Capability missing', 'The provider contract rejected the operation: capability missing.', 'stratbox.core.provider', context_schema={'subject':ContextField('reference')}),
    ErrorDefinition('provider.configuration_invalid', ErrorCategory.CONFIGURATION, 'Configuration invalid', 'The provider contract rejected the operation: configuration invalid.', 'stratbox.core.provider'),
    ErrorDefinition('provider.guarantee_missing', ErrorCategory.CONFIGURATION, 'Guarantee missing', 'The provider contract rejected the operation: guarantee missing.', 'stratbox.core.provider'),
    ErrorDefinition('provider.missing', ErrorCategory.CONFIGURATION, 'Missing', 'The provider contract rejected the operation: missing.', 'stratbox.core.provider', context_schema={'subject':ContextField('reference')}),
    ErrorDefinition('provider.not_configured', ErrorCategory.CONFIGURATION, 'Not configured', 'The provider contract rejected the operation: not configured.', 'stratbox.core.provider'),
    ErrorDefinition('provider.selection_required', ErrorCategory.CONFIGURATION, 'Selection required', 'The provider contract rejected the operation: selection required.', 'stratbox.core.provider'),
    ErrorDefinition('provider.unavailable', ErrorCategory.CONFIGURATION, 'Unavailable', 'The provider contract rejected the operation: unavailable.', 'stratbox.core.provider', context_schema={'subject':ContextField('reference')}),
    ErrorDefinition('provider.undeclared', ErrorCategory.CONFIGURATION, 'Undeclared', 'The provider contract rejected the operation: undeclared.', 'stratbox.core.provider', context_schema={'subject':ContextField('reference')}),
)
