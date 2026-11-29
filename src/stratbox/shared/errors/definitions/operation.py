"""Canonical operation failure definitions."""
from stratbox.shared.errors.contracts import ContextField, ErrorCategory, ErrorDefinition, RetryAdvice

DEFINITIONS = (
    ErrorDefinition('operation.cancelled', ErrorCategory.SEMANTIC, 'Cancelled', 'The cancelled condition is established by _legacy_profile when cancelled is not None and cancelled().', 'stratbox.core.formats.spreadsheets.workbook_input'),
)
