"""Observed source-asset content and canonical comparison failures."""
from stratbox.shared.errors.contracts import ErrorCategory, ErrorDefinition

DEFINITIONS = (
    ErrorDefinition('source.asset_basis_unqualified', ErrorCategory.SEMANTIC, 'Source asset basis unqualified', 'An observed asset basis requires an exact typed source, asset and physical byte identity.', 'stratbox.shared.data.processing.basis'),
    ErrorDefinition('source.asset_representation_unqualified', ErrorCategory.SEMANTIC, 'Source asset representation unqualified', 'The observed representation must be a bounded normalized media type or the explicit generic namespace.', 'stratbox.shared.data.processing.basis'),
    ErrorDefinition('source.asset_scope_mismatch', ErrorCategory.SEMANTIC, 'Source asset scope mismatch', 'The qualified source-attribution scope differs from the exact observed asset source.', 'stratbox.shared.data.processing.basis'),
    ErrorDefinition('source.change_budget_invalid', ErrorCategory.INPUT, 'Source comparison budget invalid', 'The canonical source comparison requires a finite byte budget within its supported range.', 'stratbox.sdk.source_changes'),
    ErrorDefinition('source.change_budget_exhausted', ErrorCategory.RESOURCE, 'Source comparison budget exhausted', 'Canonical source comparison exhausted its total reserved read budget.', 'stratbox.sdk.source_changes'),
    ErrorDefinition('source.change_reference_invalid', ErrorCategory.INPUT, 'Source comparison reference invalid', 'Source-content comparison requires an exact accepted occurrence from the selected canonical stream.', 'stratbox.sdk.source_changes'),
    ErrorDefinition('source.change_qualification_unproved', ErrorCategory.SEMANTIC, 'Source attribution unproved', 'The exact source attribution lacks a complete competent claim, receipt or current scoped suitability proof.', 'stratbox.sdk.source_changes'),
    ErrorDefinition('source.change_asset_unproved', ErrorCategory.SEMANTIC, 'Observed asset unproved', 'The accepted occurrence does not establish an observed source asset with an exact trusted typed coordinate.', 'stratbox.sdk.source_changes'),
    ErrorDefinition('source.change_asset_ambiguous', ErrorCategory.SEMANTIC, 'Observed asset ambiguous', 'The occurrence contains multiple independently qualified logical source assets and needs a narrower selection.', 'stratbox.sdk.source_changes'),
    ErrorDefinition('source.change_asset_mismatch', ErrorCategory.SEMANTIC, 'Source assets differ', 'The previous and candidate occurrences refer to different logical assets, representations or qualified scopes.', 'stratbox.sdk.source_changes'),
    ErrorDefinition('source.change_clock_unproved', ErrorCategory.SEMANTIC, 'Source comparison clock unproved', 'The canonical acquisition clock is unavailable or the comparison instant precedes the acquired evidence.', 'stratbox.sdk.source_changes'),
    ErrorDefinition('source.change_order_unproved', ErrorCategory.SEMANTIC, 'Source observation order unproved', 'The candidate acquisition predates the previous observation or changed contents have tied acquisition clocks.', 'stratbox.sdk.source_changes'),
    ErrorDefinition('source.change_horizon_changed', ErrorCategory.SEMANTIC, 'Source comparison horizon changed', 'The canonical knowledge cut advanced during source comparison and its witnesses must be read again.', 'stratbox.sdk.source_changes'),
)
