"""Canonical label failure definitions."""
from stratbox.shared.errors.contracts import ContextField, ErrorCategory, ErrorDefinition, RetryAdvice

DEFINITIONS = (
    ErrorDefinition('label.annex_without_identity', ErrorCategory.SEMANTIC, 'Annex without identity', 'The label contract rejected the operation: annex without identity.', 'stratbox.shared.label'),
    ErrorDefinition('label.appendix_number', ErrorCategory.SEMANTIC, 'Appendix number', 'The label contract rejected the operation: appendix number.', 'stratbox.shared.label'),
    ErrorDefinition('label.typed_asset', ErrorCategory.SEMANTIC, 'Typed asset', 'The label contract rejected the operation: typed asset.', 'stratbox.shared.label'),
)
