"""Canonical format failure definitions."""
from stratbox.shared.errors.contracts import ContextField, ErrorCategory, ErrorDefinition, RetryAdvice

DEFINITIONS = (
    ErrorDefinition('format.inspection_identity_mismatch', ErrorCategory.FORMAT, 'Inspection identity mismatch', "The inspection identity mismatch condition is established by ExecutionService._structural when selected.material_identity != getattr(carrier(forwarded), 'identity', None).", 'stratbox.core.materials.selection', context_schema={'subject': ContextField('reference')}),
    ErrorDefinition('format.inspection_required', ErrorCategory.FORMAT, 'Inspection required', 'The inspection required condition is established by ExecutionService._structural when not isinstance(selected, MaterialInspection).', 'stratbox.core.materials.selection', context_schema={'subject': ContextField('reference')}),
    ErrorDefinition('format.unsupported', ErrorCategory.FORMAT, 'Unsupported', 'The unsupported condition is established by ExecutionService._structural when template is None.', 'stratbox.core.execution.service', context_schema={'subject': ContextField('reference')}),
)
