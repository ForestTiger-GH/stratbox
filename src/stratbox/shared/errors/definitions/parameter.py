"""Canonical parameter failure definitions."""
from stratbox.shared.errors.contracts import ContextField, ErrorCategory, ErrorDefinition, RetryAdvice

DEFINITIONS = (
    ErrorDefinition('parameter.choice', ErrorCategory.SEMANTIC, 'Choice', 'The choice condition is established by ParameterContract.validate when self.choices and value not in self.choices.', 'stratbox.actions.model.parameters'),
    ErrorDefinition('parameter.conflicting_contract', ErrorCategory.SEMANTIC, 'Conflicting contract', 'The conflicting contract condition is established by merge_parameter_contracts when not types.', 'stratbox.actions.model.parameters'),
    ErrorDefinition('parameter.contract_required', ErrorCategory.SEMANTIC, 'Contract required', 'The contract required condition is established by normalize_parameters when not isinstance(contract, ParameterContract).', 'stratbox.actions.model.parameters', context_schema={'subject': ContextField('reference')}),
    ErrorDefinition('parameter.invalid_metadata', ErrorCategory.SEMANTIC, 'Invalid metadata', "The invalid metadata condition is established by ParameterContract.__post_init__ when self.sensitivity not in {'public', 'sensitive', 'secret'} or not self.role.", 'stratbox.actions.model.parameters'),
    ErrorDefinition('parameter.invalid_range', ErrorCategory.SEMANTIC, 'Invalid range', 'The invalid range condition is established by ParameterContract.__post_init__ when self.minimum is not None and self.maximum is not None and (self.minimum > self.maximum).', 'stratbox.actions.model.parameters'),
    ErrorDefinition('parameter.invalid_type', ErrorCategory.SEMANTIC, 'Invalid type', 'The invalid type condition is established by ParameterContract.__post_init__ when not types or any((not isinstance(value, type) for value in types)).', 'stratbox.actions.model.parameters'),
    ErrorDefinition('parameter.mapping_required', ErrorCategory.SEMANTIC, 'Mapping required', 'The mapping required condition is established by normalize_parameters when not isinstance(values, Mapping).', 'stratbox.actions.model.parameters'),
    ErrorDefinition('parameter.maximum', ErrorCategory.SEMANTIC, 'Maximum', 'The maximum condition is established by ParameterContract.validate when self.maximum is not None and value > self.maximum.', 'stratbox.actions.model.parameters'),
    ErrorDefinition('parameter.minimum', ErrorCategory.SEMANTIC, 'Minimum', 'The minimum condition is established by ParameterContract.validate when self.minimum is not None and value < self.minimum.', 'stratbox.actions.model.parameters'),
    ErrorDefinition('parameter.nonfinite', ErrorCategory.SEMANTIC, 'Nonfinite', 'The nonfinite condition is established by ParameterContract.validate when type(value) is float and (not isfinite(value)).', 'stratbox.actions.model.parameters'),
    ErrorDefinition('parameter.required', ErrorCategory.SEMANTIC, 'Required', 'The required condition is established by normalize_parameters when contract.required.', 'stratbox.actions.model.parameters'),
    ErrorDefinition('parameter.required_default', ErrorCategory.SEMANTIC, 'Required default', 'The required default condition is established by ParameterContract.__post_init__ when self.required and self.default is not ABSENT.', 'stratbox.actions.model.parameters'),
    ErrorDefinition('parameter.type_mismatch', ErrorCategory.SEMANTIC, 'Type mismatch', 'The type mismatch condition is established by ParameterContract.validate when value is None.', 'stratbox.actions.model.parameters'),
    ErrorDefinition('parameter.unknown', ErrorCategory.SEMANTIC, 'Unknown', 'The unknown condition is established by Compiler.call_parameters when set(explicit) - contracts.keys().', 'stratbox.actions.preparation.compilation', context_schema={'subject': ContextField('reference')}),
)
