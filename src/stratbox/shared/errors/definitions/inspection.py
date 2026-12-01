"""Canonical inspection failure definitions."""
from stratbox.shared.errors.contracts import ContextField, ErrorCategory, ErrorDefinition, RetryAdvice

DEFINITIONS = (
    ErrorDefinition('inspection.content_types_limit', ErrorCategory.INPUT, 'Content types limit', 'The content types limit condition is established by material_inspect when part.file_size > min(metadata_limit, 1024 * 1024).', 'stratbox.core.materials.inspection'),
    ErrorDefinition('inspection.content_types_size_mismatch', ErrorCategory.INPUT, 'Content types size mismatch', 'The content types size mismatch condition is established by material_inspect when len(types) != part.file_size.', 'stratbox.core.materials.inspection'),
    ErrorDefinition('inspection.identity_and_format_required', ErrorCategory.INPUT, 'Identity and format required', 'The identity and format required condition is established by MaterialInspection.__post_init__ when not isinstance(self.material_identity, ByteIdentity) or not self.format.', 'stratbox.shared.data.materials.inspection'),
    ErrorDefinition('inspection.limits_invalid', ErrorCategory.INPUT, 'Inspection limits are invalid', 'Metadata and entry limits must be positive finite integers.', 'stratbox.shared.data.materials'),
    ErrorDefinition('inspection.entries_limit', ErrorCategory.INPUT, 'Compound document directory exceeds the bound', 'The compound document directory exceeds the selected entry bound.', 'stratbox.shared.data.materials'),
    ErrorDefinition('inspection.status_invalid', ErrorCategory.INPUT, 'Inspection status is invalid', 'Inspection outcome must belong to the finite physical readiness vocabulary.', 'stratbox.shared.data.materials'),
    ErrorDefinition('inspection.declared_format_invalid', ErrorCategory.INPUT, 'Declared format is invalid', 'A declared format must be a nonempty string.', 'stratbox.shared.data.materials'),
)
