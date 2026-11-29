"""Canonical catalog failure definitions."""
from stratbox.shared.errors.contracts import ContextField, ErrorCategory, ErrorDefinition, RetryAdvice

DEFINITIONS = (
    ErrorDefinition('catalog.conflicting_definition', ErrorCategory.CATALOG, 'Conflicting definition', 'The catalog contract rejected the operation: conflicting definition.', 'stratbox.shared.catalog'),
    ErrorDefinition('catalog.definition_identity', ErrorCategory.CATALOG, 'Definition identity', 'The catalog contract rejected the operation: definition identity.', 'stratbox.shared.catalog'),
    ErrorDefinition('catalog.domain_identity', ErrorCategory.CATALOG, 'Domain identity', 'The catalog contract rejected the operation: domain identity.', 'stratbox.shared.catalog', context_schema={'subject':ContextField('reference')}),
    ErrorDefinition('catalog.duplicate_id', ErrorCategory.CATALOG, 'Duplicate id', 'The catalog contract rejected the operation: duplicate id.', 'stratbox.shared.catalog'),
    ErrorDefinition('catalog.duplicate_target', ErrorCategory.CATALOG, 'Duplicate target', 'The catalog contract rejected the operation: duplicate target.', 'stratbox.shared.catalog', context_schema={'subject':ContextField('reference')}),
    ErrorDefinition('catalog.feed_identity', ErrorCategory.CATALOG, 'Feed identity', 'The catalog contract rejected the operation: feed identity.', 'stratbox.shared.catalog', context_schema={'subject':ContextField('reference')}),
    ErrorDefinition('catalog.snapshot_arguments_conflict', ErrorCategory.CATALOG, 'Snapshot arguments conflict', 'The catalog contract rejected the operation: snapshot arguments conflict.', 'stratbox.shared.catalog', context_schema={'subject':ContextField('reference')}),
    ErrorDefinition('catalog.target_ambiguous', ErrorCategory.CATALOG, 'Target ambiguous', 'The catalog contract rejected the operation: target ambiguous.', 'stratbox.shared.catalog', context_schema={'subject':ContextField('reference')}),
    ErrorDefinition('catalog.target_unknown', ErrorCategory.CATALOG, 'Target unknown', 'The catalog contract rejected the operation: target unknown.', 'stratbox.shared.catalog', context_schema={'subject':ContextField('reference')}),
    ErrorDefinition('catalog.unknown_action', ErrorCategory.CATALOG, 'Unknown action', 'The catalog contract rejected the operation: unknown action.', 'stratbox.shared.catalog'),
    ErrorDefinition('catalog.unknown_domain', ErrorCategory.CATALOG, 'Unknown domain', 'The catalog contract rejected the operation: unknown domain.', 'stratbox.shared.catalog', context_schema={'subject':ContextField('reference')}),
)
