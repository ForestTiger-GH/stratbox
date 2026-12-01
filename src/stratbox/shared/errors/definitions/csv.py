"""CSV decoding capacity diagnostics."""
from stratbox.shared.errors.contracts import ContextField, ErrorCategory, ErrorDefinition, RetryAdvice

DEFINITIONS = (
    ErrorDefinition('csv.row_limit', ErrorCategory.RESOURCE, 'CSV row limit exceeded',
        'The next decoded CSV record exceeds the configured row bound. The partial table was not accepted.',
        'stratbox.core.formats.decoding', default_retry=RetryAdvice.AFTER_RESOURCE_REVIEW,
        context_schema={'format':ContextField('enum',required=True,allowed_values=('csv',)),
            'material_ref':ContextField('reference',required=True),
            'current':ContextField('int',required=True,minimum=0),
            'required':ContextField('int',required=True,minimum=1),
            'limit':ContextField('int',required=True,minimum=0)}),
    ErrorDefinition('csv.encoding_invalid', ErrorCategory.FORMAT, 'Invalid character encoding', 'The supplied bytes cannot be decoded under the declared character encoding.', "stratbox.core.formats.decoding"),
    ErrorDefinition('csv.invalid_document', ErrorCategory.FORMAT, 'Malformed source document', 'The supplied source is malformed under the selected physical parser.', "stratbox.core.formats.decoding"),
)
