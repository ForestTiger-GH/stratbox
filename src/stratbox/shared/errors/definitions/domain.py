"""Canonical domain failure definitions."""
from stratbox.shared.errors.contracts import ContextField, ErrorCategory, ErrorDefinition, RetryAdvice

DEFINITIONS = (
    ErrorDefinition('domain.command_required', ErrorCategory.CATALOG, 'Command required', 'The domain contract rejected the operation: command required.', 'stratbox.shared.domain', context_schema={'subject':ContextField('reference')}),
    ErrorDefinition('domain.id_required', ErrorCategory.CATALOG, 'Id required', 'The domain contract rejected the operation: id required.', 'stratbox.shared.domain', context_schema={'subject':ContextField('reference')}),
    ErrorDefinition('domain.invalid_command_spec', ErrorCategory.CATALOG, 'Invalid command spec', 'The domain contract rejected the operation: invalid command spec.', 'stratbox.shared.domain', context_schema={'subject':ContextField('reference')}),
    ErrorDefinition('domain.invalid_commands', ErrorCategory.CATALOG, 'Invalid commands', 'The domain contract rejected the operation: invalid commands.', 'stratbox.shared.domain', context_schema={'subject':ContextField('reference')}),
    ErrorDefinition('domain.invalid_publication_descriptor', ErrorCategory.CATALOG, 'Invalid publication descriptor', 'The domain contract rejected the operation: invalid publication descriptor.', 'stratbox.shared.domain', context_schema={'subject':ContextField('reference')}),
    ErrorDefinition('domain.invalid_publication_facets', ErrorCategory.CATALOG, 'Invalid publication facets', 'The domain contract rejected the operation: invalid publication facets.', 'stratbox.shared.domain', context_schema={'subject':ContextField('reference')}),
    ErrorDefinition('domain.record_identity', ErrorCategory.CATALOG, 'Record identity', 'The domain contract rejected the operation: record identity.', 'stratbox.shared.domain', context_schema={'subject':ContextField('reference')}),
)
