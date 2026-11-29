"""Canonical cells failure definitions."""
from stratbox.shared.errors.contracts import ContextField, ErrorCategory, ErrorDefinition, RetryAdvice

DEFINITIONS = (
    ErrorDefinition('cells.scalar_invalid', ErrorCategory.FORMAT, 'Scalar invalid', "The scalar invalid condition is established by decode_scalar when not (kind == 'duration').", 'stratbox.shared.data.scalars'),
    ErrorDefinition('cells.scalar_noncanonical', ErrorCategory.FORMAT, 'Scalar noncanonical', 'The scalar noncanonical condition is established by decode_scalar when encode_scalar(value) != (kind, text).', 'stratbox.shared.data.scalars'),
    ErrorDefinition('cells.scalar_unsupported', ErrorCategory.FORMAT, 'Scalar unsupported', 'A source cell is outside the admitted null, boolean, integer, finite Decimal, text, date/time and duration scalar vocabulary.', 'stratbox.shared.cells'),
)
