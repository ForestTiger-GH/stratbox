"""Canonical stage failure definitions."""
from stratbox.shared.errors.contracts import ContextField, ErrorCategory, ErrorDefinition, RetryAdvice

DEFINITIONS = (
    ErrorDefinition('stage.binary_write_required', ErrorCategory.RESOURCE, 'Binary write required', 'The stage contract rejected the operation: binary write required.', 'stratbox.core.stage'),
    ErrorDefinition('stage.byte_identity_required', ErrorCategory.RESOURCE, 'Byte identity required', 'The stage contract rejected the operation: byte identity required.', 'stratbox.core.stage'),
    ErrorDefinition('stage.byte_limit', ErrorCategory.RESOURCE, 'Byte limit', 'The stage contract rejected the operation: byte limit.', 'stratbox.core.stage'),
    ErrorDefinition('stage.cleanup_limit_invalid', ErrorCategory.RESOURCE, 'Cleanup limit invalid', 'The stage contract rejected the operation: cleanup limit invalid.', 'stratbox.core.stage'),
    ErrorDefinition('stage.conflicting_descriptor', ErrorCategory.RESOURCE, 'Conflicting descriptor', 'The stage contract rejected the operation: conflicting descriptor.', 'stratbox.core.stage'),
    ErrorDefinition('stage.descriptor_mismatch', ErrorCategory.RESOURCE, 'Descriptor mismatch', 'The stage contract rejected the operation: descriptor mismatch.', 'stratbox.core.stage'),
    ErrorDefinition('stage.expired_reference', ErrorCategory.RESOURCE, 'Expired reference', 'The stage contract rejected the operation: expired reference.', 'stratbox.core.stage'),
    ErrorDefinition('stage.foreign_session', ErrorCategory.RESOURCE, 'Foreign session', 'The stage contract rejected the operation: foreign session.', 'stratbox.core.stage'),
    ErrorDefinition('stage.identity_required', ErrorCategory.RESOURCE, 'Identity required', 'The stage contract rejected the operation: identity required.', 'stratbox.core.stage'),
    ErrorDefinition('stage.invalid_limits', ErrorCategory.RESOURCE, 'Invalid limits', 'The stage contract rejected the operation: invalid limits.', 'stratbox.core.stage'),
    ErrorDefinition('stage.object_limit', ErrorCategory.RESOURCE, 'Object limit', 'The stage contract rejected the operation: object limit.', 'stratbox.core.stage'),
    ErrorDefinition('stage.reader_limit', ErrorCategory.RESOURCE, 'Reader limit', 'The stage contract rejected the operation: reader limit.', 'stratbox.core.stage'),
    ErrorDefinition('stage.reference_required', ErrorCategory.RESOURCE, 'Reference required', 'The stage contract rejected the operation: reference required.', 'stratbox.core.stage'),
    ErrorDefinition('stage.session_closed', ErrorCategory.RESOURCE, 'Session closed', 'The stage contract rejected the operation: session closed.', 'stratbox.core.stage'),
    ErrorDefinition('stage.short_write', ErrorCategory.RESOURCE, 'Short write', 'The stage contract rejected the operation: short write.', 'stratbox.core.stage'),
    ErrorDefinition('stage.truncate_size_invalid', ErrorCategory.RESOURCE, 'Truncate size invalid', 'The stage contract rejected the operation: truncate size invalid.', 'stratbox.core.stage'),
    ErrorDefinition('stage.writer_closed', ErrorCategory.RESOURCE, 'Writer closed', 'The stage contract rejected the operation: writer closed.', 'stratbox.core.stage'),
)
