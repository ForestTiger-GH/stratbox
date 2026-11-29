"""Canonical publication failure definitions."""
from stratbox.shared.errors.contracts import ContextField, ErrorCategory, ErrorDefinition, RetryAdvice

DEFINITIONS = (
    ErrorDefinition('publication.ambiguous_asset', ErrorCategory.SOURCE, 'Ambiguous asset', 'The publication contract rejected the operation: ambiguous asset.', 'stratbox.shared.publication', context_schema={'subject':ContextField('reference')}),
    ErrorDefinition('publication.conditional_provider_required', ErrorCategory.SOURCE, 'Conditional provider required', 'The publication contract rejected the operation: conditional provider required.', 'stratbox.shared.publication'),
    ErrorDefinition('publication.current_postcondition_changed', ErrorCategory.SOURCE, 'Current postcondition changed', 'The publication contract rejected the operation: current postcondition changed.', 'stratbox.shared.publication'),
    ErrorDefinition('publication.destination_required', ErrorCategory.SOURCE, 'Destination required', 'The publication contract rejected the operation: destination required.', 'stratbox.shared.publication'),
    ErrorDefinition('publication.listing_required', ErrorCategory.SOURCE, 'Listing required', 'The publication contract rejected the operation: listing required.', 'stratbox.shared.publication', context_schema={'subject':ContextField('reference')}),
    ErrorDefinition('publication.named_destination_required', ErrorCategory.SOURCE, 'Named destination required', 'The publication contract rejected the operation: named destination required.', 'stratbox.shared.publication'),
    ErrorDefinition('publication.occurrence_identity_invalid', ErrorCategory.SOURCE, 'Occurrence identity invalid', 'The publication contract rejected the operation: occurrence identity invalid.', 'stratbox.shared.publication'),
    ErrorDefinition('publication.source_specification_required', ErrorCategory.SOURCE, 'Source specification required', 'The publication contract rejected the operation: source specification required.', 'stratbox.shared.publication'),
    ErrorDefinition('publication.unknown', ErrorCategory.SOURCE, 'Unknown', 'The publication contract rejected the operation: unknown.', 'stratbox.shared.publication'),
)
