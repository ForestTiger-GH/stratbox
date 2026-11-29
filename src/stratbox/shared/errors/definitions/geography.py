"""Canonical geography failure definitions."""
from stratbox.shared.errors.contracts import ContextField, ErrorCategory, ErrorDefinition, RetryAdvice

DEFINITIONS = (
    ErrorDefinition('geography.dataset_invalid', ErrorCategory.SEMANTIC, 'Dataset invalid', 'The geography contract rejected the operation: dataset invalid.', 'stratbox.shared.geography'),
    ErrorDefinition('geography.date_required', ErrorCategory.SEMANTIC, 'Date required', 'The geography contract rejected the operation: date required.', 'stratbox.shared.geography'),
    ErrorDefinition('geography.hierarchy_cycle', ErrorCategory.SEMANTIC, 'Hierarchy cycle', 'The geography contract rejected the operation: hierarchy cycle.', 'stratbox.shared.geography'),
    ErrorDefinition('geography.hierarchy_gap', ErrorCategory.SEMANTIC, 'Hierarchy gap', 'The geography contract rejected the operation: hierarchy gap.', 'stratbox.shared.geography'),
    ErrorDefinition('geography.overlapping_code_validity', ErrorCategory.SEMANTIC, 'Overlapping code validity', 'The geography contract rejected the operation: overlapping code validity.', 'stratbox.shared.geography'),
    ErrorDefinition('geography.snapshot_fields', ErrorCategory.SEMANTIC, 'Snapshot fields', 'The geography contract rejected the operation: snapshot fields.', 'stratbox.shared.geography'),
    ErrorDefinition('geography.snapshot_identity_mismatch', ErrorCategory.SEMANTIC, 'Snapshot identity mismatch', 'The geography contract rejected the operation: snapshot identity mismatch.', 'stratbox.shared.geography'),
    ErrorDefinition('geography.snapshot_invalid', ErrorCategory.SEMANTIC, 'Snapshot invalid', 'The geography contract rejected the operation: snapshot invalid.', 'stratbox.shared.geography'),
    ErrorDefinition('geography.snapshot_required', ErrorCategory.SEMANTIC, 'Snapshot required', 'The geography contract rejected the operation: snapshot required.', 'stratbox.shared.geography'),
    ErrorDefinition('geography.transition_invalid', ErrorCategory.SEMANTIC, 'Transition invalid', 'The geography contract rejected the operation: transition invalid.', 'stratbox.shared.geography'),
    ErrorDefinition('geography.unit_invalid', ErrorCategory.SEMANTIC, 'Unit invalid', 'The geography contract rejected the operation: unit invalid.', 'stratbox.shared.geography'),
)
