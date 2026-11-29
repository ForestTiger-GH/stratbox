"""Canonical parameter failure definitions."""
from stratbox.shared.errors.contracts import ContextField, ErrorCategory, ErrorDefinition, RetryAdvice

DEFINITIONS = (
    ErrorDefinition('parameter.choice', ErrorCategory.SEMANTIC, 'Choice', 'The parameter contract rejected the operation: choice.', 'stratbox.shared.parameter'),
    ErrorDefinition('parameter.conflicting_contract', ErrorCategory.SEMANTIC, 'Conflicting contract', 'The parameter contract rejected the operation: conflicting contract.', 'stratbox.shared.parameter'),
    ErrorDefinition('parameter.contract_required', ErrorCategory.SEMANTIC, 'Contract required', 'The parameter contract rejected the operation: contract required.', 'stratbox.shared.parameter', context_schema={'subject':ContextField('reference')}),
    ErrorDefinition('parameter.invalid_metadata', ErrorCategory.SEMANTIC, 'Invalid metadata', 'The parameter contract rejected the operation: invalid metadata.', 'stratbox.shared.parameter'),
    ErrorDefinition('parameter.invalid_range', ErrorCategory.SEMANTIC, 'Invalid range', 'The parameter contract rejected the operation: invalid range.', 'stratbox.shared.parameter'),
    ErrorDefinition('parameter.invalid_type', ErrorCategory.SEMANTIC, 'Invalid type', 'The parameter contract rejected the operation: invalid type.', 'stratbox.shared.parameter'),
    ErrorDefinition('parameter.mapping_required', ErrorCategory.SEMANTIC, 'Mapping required', 'The parameter contract rejected the operation: mapping required.', 'stratbox.shared.parameter'),
    ErrorDefinition('parameter.maximum', ErrorCategory.SEMANTIC, 'Maximum', 'The parameter contract rejected the operation: maximum.', 'stratbox.shared.parameter'),
    ErrorDefinition('parameter.minimum', ErrorCategory.SEMANTIC, 'Minimum', 'The parameter contract rejected the operation: minimum.', 'stratbox.shared.parameter'),
    ErrorDefinition('parameter.nonfinite', ErrorCategory.SEMANTIC, 'Nonfinite', 'The parameter contract rejected the operation: nonfinite.', 'stratbox.shared.parameter'),
    ErrorDefinition('parameter.required', ErrorCategory.SEMANTIC, 'Required', 'The parameter contract rejected the operation: required.', 'stratbox.shared.parameter'),
    ErrorDefinition('parameter.required_default', ErrorCategory.SEMANTIC, 'Required default', 'The parameter contract rejected the operation: required default.', 'stratbox.shared.parameter'),
    ErrorDefinition('parameter.type_mismatch', ErrorCategory.SEMANTIC, 'Type mismatch', 'The parameter contract rejected the operation: type mismatch.', 'stratbox.shared.parameter'),
    ErrorDefinition('parameter.unknown', ErrorCategory.SEMANTIC, 'Unknown', 'The parameter contract rejected the operation: unknown.', 'stratbox.shared.parameter', context_schema={'subject':ContextField('reference')}),
)
