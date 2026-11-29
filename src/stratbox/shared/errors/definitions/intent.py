"""Canonical intent failure definitions."""
from stratbox.shared.errors.contracts import ContextField, ErrorCategory, ErrorDefinition, RetryAdvice

DEFINITIONS = (
    ErrorDefinition('intent.anchor_invalid', ErrorCategory.SEMANTIC, 'Anchor invalid', 'The intent contract rejected the operation: anchor invalid.', 'stratbox.shared.intent'),
    ErrorDefinition('intent.catalog_mismatch', ErrorCategory.SEMANTIC, 'Catalog mismatch', 'The intent contract rejected the operation: catalog mismatch.', 'stratbox.shared.intent'),
    ErrorDefinition('intent.destination_scopes_invalid', ErrorCategory.SEMANTIC, 'Destination scopes invalid', 'The intent contract rejected the operation: destination scopes invalid.', 'stratbox.shared.intent'),
    ErrorDefinition('intent.effect_policy_invalid', ErrorCategory.SEMANTIC, 'Effect policy invalid', 'The intent contract rejected the operation: effect policy invalid.', 'stratbox.shared.intent'),
    ErrorDefinition('intent.effects_invalid', ErrorCategory.SEMANTIC, 'Effects invalid', 'The intent contract rejected the operation: effects invalid.', 'stratbox.shared.intent'),
    ErrorDefinition('intent.identity_mismatch', ErrorCategory.SEMANTIC, 'Identity mismatch', 'The intent contract rejected the operation: identity mismatch.', 'stratbox.shared.intent'),
    ErrorDefinition('intent.persistence_invalid', ErrorCategory.SEMANTIC, 'Persistence invalid', 'The intent contract rejected the operation: persistence invalid.', 'stratbox.shared.intent'),
    ErrorDefinition('intent.request_mismatch', ErrorCategory.SEMANTIC, 'Request mismatch', 'The intent contract rejected the operation: request mismatch.', 'stratbox.shared.intent'),
)
