"""fns observations failure concepts."""
from stratbox.shared.errors.contracts import ContextField, ErrorCategory, ErrorDefinition, RetryAdvice

DEFINITIONS = (
    ErrorDefinition('fns.count_invalid', ErrorCategory.SEMANTIC, 'Count invalid', "The count invalid condition is established by validate when row['unit'] != 'count' or type(row['value']) is not int or row['value'] < 0.", 'stratbox.domains.russia.fns.errors.observations', context_schema={'subject': ContextField('reference')}),
    ErrorDefinition('fns.duplicate_semantic_grain', ErrorCategory.SEMANTIC, 'Duplicate semantic grain', 'The duplicate semantic grain condition is established by validate when key in seen.', 'stratbox.domains.russia.fns.errors.observations', context_schema={'subject': ContextField('reference')}),
    ErrorDefinition('fns.source_mismatch', ErrorCategory.SEMANTIC, 'Source mismatch', 'The source mismatch condition is established by validate when dataset.source_id != settings.source_id.', 'stratbox.domains.russia.fns.errors.observations', context_schema={'subject': ContextField('reference')}),
)
