"""Canonical lineage failure definitions."""
from stratbox.shared.errors.contracts import ContextField, ErrorCategory, ErrorDefinition, RetryAdvice

DEFINITIONS = (
    ErrorDefinition('lineage.identity_invalid', ErrorCategory.SEMANTIC, 'Identity invalid', "The identity invalid condition is established by _read_identity when not isinstance(value, dict) or set(value) != {'sha256', 'size'} or type(value['size']) is not int.", 'stratbox.shared.data.lineage'),
    ErrorDefinition('lineage.input_invalid', ErrorCategory.SEMANTIC, 'Input invalid', 'The input invalid condition is established by input_from when not isinstance(value, dict) or set(value) != keys.', 'stratbox.shared.data.lineage'),
    ErrorDefinition('lineage.input_required', ErrorCategory.SEMANTIC, 'Input required', 'The input required condition is established by input_value when not isinstance(value, UsedInputReceipt).', 'stratbox.shared.data.lineage'),
)
