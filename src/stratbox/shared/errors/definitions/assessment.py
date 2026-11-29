"""Canonical assessment failure definitions."""
from stratbox.shared.errors.contracts import ContextField, ErrorCategory, ErrorDefinition, RetryAdvice

DEFINITIONS = (
    ErrorDefinition('assessment.coordinate_invalid', ErrorCategory.VALIDATION, 'Coordinate invalid', 'The assessment contract rejected the operation: coordinate invalid.', 'stratbox.shared.assessment'),
    ErrorDefinition('assessment.coordinate_period_invalid', ErrorCategory.VALIDATION, 'Coordinate period invalid', 'The assessment contract rejected the operation: coordinate period invalid.', 'stratbox.shared.assessment'),
    ErrorDefinition('assessment.coverage_invalid', ErrorCategory.VALIDATION, 'Coverage invalid', 'The assessment contract rejected the operation: coverage invalid.', 'stratbox.shared.assessment'),
    ErrorDefinition('assessment.encoding_invalid', ErrorCategory.VALIDATION, 'Encoding invalid', 'The assessment contract rejected the operation: encoding invalid.', 'stratbox.shared.assessment'),
    ErrorDefinition('assessment.expected_coordinates_invalid', ErrorCategory.VALIDATION, 'Expected coordinates invalid', 'The assessment contract rejected the operation: expected coordinates invalid.', 'stratbox.shared.assessment'),
    ErrorDefinition('assessment.finding_invalid', ErrorCategory.VALIDATION, 'Finding invalid', 'The assessment contract rejected the operation: finding invalid.', 'stratbox.shared.assessment'),
    ErrorDefinition('assessment.finding_scope_invalid', ErrorCategory.VALIDATION, 'Finding scope invalid', 'The assessment contract rejected the operation: finding scope invalid.', 'stratbox.shared.assessment'),
    ErrorDefinition('assessment.selection_invalid', ErrorCategory.VALIDATION, 'Selection invalid', 'The assessment contract rejected the operation: selection invalid.', 'stratbox.shared.assessment'),
    ErrorDefinition('assessment.source_identity_invalid', ErrorCategory.VALIDATION, 'Source identity invalid', 'The assessment contract rejected the operation: source identity invalid.', 'stratbox.shared.assessment'),
)
