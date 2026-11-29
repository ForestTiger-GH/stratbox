"""Canonical material failure definitions."""
from stratbox.shared.errors.contracts import ContextField, ErrorCategory, ErrorDefinition, RetryAdvice

DEFINITIONS = (
    ErrorDefinition('material.acquisition_evidence_required', ErrorCategory.INPUT, 'Acquisition evidence required', 'The material contract rejected the operation: acquisition evidence required.', 'stratbox.shared.material'),
    ErrorDefinition('material.already_sealed', ErrorCategory.INPUT, 'Already sealed', 'The material contract rejected the operation: already sealed.', 'stratbox.shared.material'),
    ErrorDefinition('material.assessment_required', ErrorCategory.INPUT, 'Assessment required', 'The material contract rejected the operation: assessment required.', 'stratbox.shared.material'),
    ErrorDefinition('material.buffered_required', ErrorCategory.INPUT, 'Buffered required', 'The material contract rejected the operation: buffered required.', 'stratbox.shared.material'),
    ErrorDefinition('material.byte_identity_required', ErrorCategory.INPUT, 'Byte identity required', 'The material contract rejected the operation: byte identity required.', 'stratbox.shared.material'),
    ErrorDefinition('material.bytes_required', ErrorCategory.INPUT, 'Bytes required', 'The material contract rejected the operation: bytes required.', 'stratbox.shared.material'),
    ErrorDefinition('material.decoded_identity_mismatch', ErrorCategory.INPUT, 'Decoded identity mismatch', 'The material contract rejected the operation: decoded identity mismatch.', 'stratbox.shared.material'),
    ErrorDefinition('material.identity_mismatch', ErrorCategory.INPUT, 'Identity mismatch', 'The material contract rejected the operation: identity mismatch.', 'stratbox.shared.material'),
    ErrorDefinition('material.materialization_limit', ErrorCategory.INPUT, 'Materialization limit', 'The material contract rejected the operation: materialization limit.', 'stratbox.shared.material'),
    ErrorDefinition('material.output_limit', ErrorCategory.INPUT, 'Output limit', 'The material contract rejected the operation: output limit.', 'stratbox.shared.material'),
    ErrorDefinition('material.output_limit_invalid', ErrorCategory.INPUT, 'Output limit invalid', 'The material contract rejected the operation: output limit invalid.', 'stratbox.shared.material'),
    ErrorDefinition('material.placement_invalid', ErrorCategory.INPUT, 'Placement invalid', 'The material contract rejected the operation: placement invalid.', 'stratbox.shared.material'),
    ErrorDefinition('material.readable_carrier_required', ErrorCategory.INPUT, 'Readable carrier required', 'The material contract rejected the operation: readable carrier required.', 'stratbox.shared.material'),
    ErrorDefinition('material.reader_context_required', ErrorCategory.INPUT, 'Reader context required', 'The material contract rejected the operation: reader context required.', 'stratbox.shared.material'),
    ErrorDefinition('material.short_write', ErrorCategory.INPUT, 'Short write', 'The material contract rejected the operation: short write.', 'stratbox.shared.material'),
    ErrorDefinition('material.staging_context_required', ErrorCategory.INPUT, 'Staging context required', 'The material contract rejected the operation: staging context required.', 'stratbox.shared.material'),
    ErrorDefinition('material.wrapper_cycle', ErrorCategory.INPUT, 'Wrapper cycle', 'The material contract rejected the operation: wrapper cycle.', 'stratbox.shared.material'),
    ErrorDefinition('material.wrapper_depth_limit', ErrorCategory.INPUT, 'Wrapper depth limit', 'The material contract rejected the operation: wrapper depth limit.', 'stratbox.shared.material'),
    ErrorDefinition('material.wrapper_limit_invalid', ErrorCategory.INPUT, 'Wrapper limit invalid', 'The material contract rejected the operation: wrapper limit invalid.', 'stratbox.shared.material'),
)
