"""Canonical json failure definitions."""
from stratbox.shared.errors.contracts import ContextField, ErrorCategory, ErrorDefinition, RetryAdvice

DEFINITIONS = (
    ErrorDefinition('json.duplicate_key', ErrorCategory.FORMAT, 'Duplicate key', 'The duplicate key condition is established by json_decode.pairs when key in result.', 'stratbox.core.commands.decoding'),
    ErrorDefinition('json.nonfinite', ErrorCategory.FORMAT, 'Nonfinite', 'The JSON input contains NaN or Infinity, which are outside the finite-number contract of the decoded source representation.', 'stratbox.shared.json'),
)
