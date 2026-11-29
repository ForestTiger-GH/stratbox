"""Canonical dataset failure definitions."""
from stratbox.shared.errors.contracts import ContextField, ErrorCategory, ErrorDefinition, RetryAdvice

DEFINITIONS = (
    ErrorDefinition('dataset.conflicting_coverage', ErrorCategory.STORAGE, 'Conflicting coverage', 'The dataset contract rejected the operation: conflicting coverage.', 'stratbox.shared.dataset'),
    ErrorDefinition('dataset.coverage_scope_mismatch', ErrorCategory.STORAGE, 'Coverage scope mismatch', 'The dataset contract rejected the operation: coverage scope mismatch.', 'stratbox.shared.dataset'),
    ErrorDefinition('dataset.explicit_scope_required', ErrorCategory.STORAGE, 'Explicit scope required', 'The dataset contract rejected the operation: explicit scope required.', 'stratbox.shared.dataset'),
    ErrorDefinition('dataset.identity_mismatch', ErrorCategory.STORAGE, 'Identity mismatch', 'The dataset contract rejected the operation: identity mismatch.', 'stratbox.shared.dataset'),
    ErrorDefinition('dataset.invalid_coverage', ErrorCategory.STORAGE, 'Invalid coverage', 'The dataset contract rejected the operation: invalid coverage.', 'stratbox.shared.dataset'),
    ErrorDefinition('dataset.invalid_coverage_dimension', ErrorCategory.STORAGE, 'Invalid coverage dimension', 'The dataset contract rejected the operation: invalid coverage dimension.', 'stratbox.shared.dataset'),
    ErrorDefinition('dataset.invalid_coverage_dimensions', ErrorCategory.STORAGE, 'Invalid coverage dimensions', 'The dataset contract rejected the operation: invalid coverage dimensions.', 'stratbox.shared.dataset'),
    ErrorDefinition('dataset.invalid_coverage_encoding', ErrorCategory.STORAGE, 'Invalid coverage encoding', 'The dataset contract rejected the operation: invalid coverage encoding.', 'stratbox.shared.dataset'),
    ErrorDefinition('dataset.provider_mismatch', ErrorCategory.STORAGE, 'Provider mismatch', 'The dataset contract rejected the operation: provider mismatch.', 'stratbox.shared.dataset'),
    ErrorDefinition('dataset.provider_scope_required', ErrorCategory.STORAGE, 'Provider scope required', 'The dataset contract rejected the operation: provider scope required.', 'stratbox.shared.dataset'),
    ErrorDefinition('dataset.replay_identity_mismatch', ErrorCategory.STORAGE, 'Replay identity mismatch', 'The dataset contract rejected the operation: replay identity mismatch.', 'stratbox.shared.dataset'),
    ErrorDefinition('dataset.required', ErrorCategory.STORAGE, 'Required', 'The dataset contract rejected the operation: required.', 'stratbox.shared.dataset'),
    ErrorDefinition('dataset.snapshot_conflict', ErrorCategory.STORAGE, 'Snapshot conflict', 'The dataset contract rejected the operation: snapshot conflict.', 'stratbox.shared.dataset'),
    ErrorDefinition('dataset.snapshot_size_limit', ErrorCategory.STORAGE, 'Snapshot size limit', 'The dataset contract rejected the operation: snapshot size limit.', 'stratbox.shared.dataset'),
    ErrorDefinition('dataset.unknown', ErrorCategory.STORAGE, 'Unknown', 'The dataset contract rejected the operation: unknown.', 'stratbox.shared.dataset'),
)
