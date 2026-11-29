"""Canonical identity failure definitions."""
from stratbox.shared.errors.contracts import ContextField, ErrorCategory, ErrorDefinition, RetryAdvice

DEFINITIONS = (
    ErrorDefinition('identity.cyclic_value', ErrorCategory.SEMANTIC, 'Cyclic value', 'The cyclic value condition is established by exact_fingerprint.emit when key in active.', 'stratbox.shared.data.codecs.identity'),
    ErrorDefinition('identity.decimal_expansion_limit', ErrorCategory.SEMANTIC, 'Decimal expansion limit', 'The decimal expansion limit condition is established by _canonical when len(parts.digits) + abs(parts.exponent) > 100000.', 'stratbox.shared.identity'),
    ErrorDefinition('identity.decimal_nan', ErrorCategory.SEMANTIC, 'Decimal nan', 'The decimal nan condition is established by _node when not value.is_finite().', 'stratbox.shared.data.codecs.canonical'),
    ErrorDefinition('identity.opaque_value', ErrorCategory.SEMANTIC, 'Opaque value', 'Exact portable identity cannot be derived for this value type because it has no admitted canonical scalar, collection, table or explicit semantic-type representation.', 'stratbox.shared.identity'),
    ErrorDefinition('identity.structure_limit', ErrorCategory.SEMANTIC, 'Structure limit', 'The structure limit condition is established by exact_fingerprint.emit when nodes > max_nodes or depth > max_depth.', 'stratbox.shared.data.codecs.identity'),
)
