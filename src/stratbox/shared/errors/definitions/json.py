"""Canonical json failure definitions."""
from stratbox.shared.errors.contracts import ContextField, ErrorCategory, ErrorDefinition, RetryAdvice

DEFINITIONS = (
    ErrorDefinition('json.duplicate_key', ErrorCategory.FORMAT, 'Duplicate key', 'The duplicate key condition is established by json_decode.pairs when key in result.', 'stratbox.core.formats.decoding'),
    ErrorDefinition('json.nonfinite', ErrorCategory.FORMAT, 'Nonfinite', 'The JSON input contains NaN or Infinity, which are outside the finite-number contract of the decoded source representation.', 'stratbox.shared.json'),
    ErrorDefinition('json.encoding_invalid', ErrorCategory.FORMAT, 'Invalid character encoding', 'The supplied bytes cannot be decoded under the declared character encoding.', "stratbox.core.formats.decoding"),
    ErrorDefinition('json.invalid_document', ErrorCategory.FORMAT, 'Malformed source document', 'The supplied source is malformed under the selected physical parser.', "stratbox.core.formats.decoding"),
)
