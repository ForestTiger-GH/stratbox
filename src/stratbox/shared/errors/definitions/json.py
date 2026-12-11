"""Canonical json failure definitions."""
from stratbox.shared.errors.contracts import ContextField, ErrorCategory, ErrorDefinition, RetryAdvice

DEFINITIONS = (
    ErrorDefinition('json.duplicate_key', ErrorCategory.FORMAT, 'Duplicate key', 'An object repeats a decoded member key.', 'stratbox.core.formats.json'),
    ErrorDefinition('json.nonfinite', ErrorCategory.FORMAT, 'Nonfinite', 'The JSON input contains NaN or Infinity, which are outside the finite-number contract of the decoded source representation.', 'stratbox.core.formats.json'),
    ErrorDefinition('json.encoding_invalid', ErrorCategory.FORMAT, 'Invalid character encoding', 'The supplied bytes cannot be decoded under the declared character encoding.', 'stratbox.core.formats.json'),
    ErrorDefinition('json.invalid_document', ErrorCategory.FORMAT, 'Malformed source document', 'The supplied source is malformed under the selected physical parser.', 'stratbox.core.formats.json'),
    ErrorDefinition('json.number_limit', ErrorCategory.FORMAT, 'JSON number limit', 'The numeric lexeme or its exact numeric conversion exceeds the admitted bounds.', 'stratbox.core.formats.json'),
    ErrorDefinition('json.structure_limit', ErrorCategory.FORMAT, 'JSON structure limit', 'Reading another value would exceed the admitted node or depth bound.', 'stratbox.core.formats.json'),
)
