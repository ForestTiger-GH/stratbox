"""Canonical release failure definitions."""
from stratbox.shared.errors.contracts import ContextField, ErrorCategory, ErrorDefinition, RetryAdvice

DEFINITIONS = (
    ErrorDefinition('release.accepted_lineage_required', ErrorCategory.STORAGE, 'Accepted lineage required', 'The release contract rejected the operation: accepted lineage required.', 'stratbox.shared.release'),
    ErrorDefinition('release.assessment_conflict', ErrorCategory.STORAGE, 'Assessment conflict', 'The release contract rejected the operation: assessment conflict.', 'stratbox.shared.release'),
    ErrorDefinition('release.caller_derivation_conflict', ErrorCategory.STORAGE, 'Caller derivation conflict', 'The release contract rejected the operation: caller derivation conflict.', 'stratbox.shared.release'),
    ErrorDefinition('release.confirmed_retention_required', ErrorCategory.STORAGE, 'Confirmed retention required', 'The release contract rejected the operation: confirmed retention required.', 'stratbox.shared.release'),
    ErrorDefinition('release.empty_members', ErrorCategory.STORAGE, 'Empty members', 'The release contract rejected the operation: empty members.', 'stratbox.shared.release'),
    ErrorDefinition('release.immutable_provider_required', ErrorCategory.STORAGE, 'Immutable provider required', 'The release contract rejected the operation: immutable provider required.', 'stratbox.shared.release'),
    ErrorDefinition('release.logical_lineage_conflict', ErrorCategory.STORAGE, 'Logical lineage conflict', 'The release contract rejected the operation: logical lineage conflict.', 'stratbox.shared.release'),
    ErrorDefinition('release.member_basis_mismatch', ErrorCategory.STORAGE, 'Member basis mismatch', 'The release contract rejected the operation: member basis mismatch.', 'stratbox.shared.release'),
    ErrorDefinition('release.member_identity_mismatch', ErrorCategory.STORAGE, 'Member identity mismatch', 'The release contract rejected the operation: member identity mismatch.', 'stratbox.shared.release'),
)
