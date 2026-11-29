"""Canonical validation failure definitions."""
from stratbox.shared.errors.contracts import ContextField, ErrorCategory, ErrorDefinition, RetryAdvice

DEFINITIONS = (
    ErrorDefinition('validation.assessment_required', ErrorCategory.VALIDATION, 'Assessment required', 'The validation contract rejected the operation: assessment required.', 'stratbox.shared.validation'),
    ErrorDefinition('validation.certificate_authority_or_binding_required', ErrorCategory.VALIDATION, 'Certificate authority or binding required', 'The validation contract rejected the operation: certificate authority or binding required.', 'stratbox.shared.validation'),
    ErrorDefinition('validation.certificate_binding_required', ErrorCategory.VALIDATION, 'Certificate binding required', 'The validation contract rejected the operation: certificate binding required.', 'stratbox.shared.validation'),
    ErrorDefinition('validation.certificate_rows_invalid', ErrorCategory.VALIDATION, 'Certificate rows invalid', 'The validation contract rejected the operation: certificate rows invalid.', 'stratbox.shared.validation'),
    ErrorDefinition('validation.history_evidence_unverified', ErrorCategory.VALIDATION, 'History evidence unverified', 'The validation contract rejected the operation: history evidence unverified.', 'stratbox.shared.validation'),
    ErrorDefinition('validation.semantic_binding_invalid', ErrorCategory.VALIDATION, 'Semantic binding invalid', 'The validation contract rejected the operation: semantic binding invalid.', 'stratbox.shared.validation'),
    ErrorDefinition('validation.typed_certificate_required', ErrorCategory.VALIDATION, 'Typed certificate required', 'The validation contract rejected the operation: typed certificate required.', 'stratbox.shared.validation'),
)
