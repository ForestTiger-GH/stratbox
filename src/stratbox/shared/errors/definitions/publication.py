"""Canonical publication failure definitions."""
from stratbox.shared.errors.contracts import ContextField, ErrorCategory, ErrorDefinition, RetryAdvice

DEFINITIONS = (
    ErrorDefinition('publication.ambiguous_asset', ErrorCategory.SOURCE, 'Ambiguous asset', "The ambiguous asset condition is established by select_publication_assets when ambiguous and query.ambiguity == 'reject'.", 'stratbox.shared.data.selection', context_schema={'subject': ContextField('reference')}),
    ErrorDefinition('publication.conditional_provider_required', ErrorCategory.SOURCE, 'Conditional provider required', 'The conditional provider required condition is established by release_publish when publish is None.', 'stratbox.core.publication.releases'),
    ErrorDefinition('publication.current_postcondition_changed', ErrorCategory.SOURCE, 'Current postcondition changed', 'The current postcondition changed condition is established by release_publish when _read_identity(store, destination, identity, checkpoint=context.checkpoint) != identity.', 'stratbox.core.publication.releases'),
    ErrorDefinition('publication.destination_required', ErrorCategory.SOURCE, 'Destination required', 'The destination required condition is established by release_publish when not isinstance(destination, str) or not destination.', 'stratbox.core.publication.releases'),
    ErrorDefinition('publication.listing_required', ErrorCategory.SOURCE, 'Listing required', 'The listing required condition is established by select_publication_assets when not isinstance(listing, PublicationListing).', 'stratbox.shared.data.selection', context_schema={'subject': ContextField('reference')}),
    ErrorDefinition('publication.named_destination_required', ErrorCategory.SOURCE, 'Named destination required', "The named destination required condition is established by product when 'named_destination' not in values.", 'stratbox.actions.operations.product._recipe'),
    ErrorDefinition('publication.occurrence_identity_invalid', ErrorCategory.SOURCE, 'Occurrence identity invalid', 'The occurrence identity invalid condition is established by release_publish when occurrence is not None and (not isinstance(occurrence, str) or not occurrence or len(occurrence) > 1024).', 'stratbox.core.publication.releases'),
    ErrorDefinition('publication.source_specification_required', ErrorCategory.SOURCE, 'Source specification required', 'Publication scanning requires the selected domain publication method and settings. The generic scan placeholder has no source-specific interpretation authority.', 'stratbox.shared.publication'),
    ErrorDefinition('publication.unknown', ErrorCategory.SOURCE, 'Unknown', "The unknown condition is established by release_publish when receipt.status != 'confirmed'.", 'stratbox.core.publication.releases'),
)
