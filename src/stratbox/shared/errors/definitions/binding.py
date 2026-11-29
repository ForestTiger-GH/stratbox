"""Canonical binding failure definitions."""
from stratbox.shared.errors.contracts import ContextField, ErrorCategory, ErrorDefinition, RetryAdvice

DEFINITIONS = (
    ErrorDefinition('binding.conflicting_attribution', ErrorCategory.SEMANTIC, 'Conflicting attribution', 'The conflicting attribution condition is established by SourceBindingPolicy.__post_init__ when set(self.asserted_inputs) & set(self.identified_inputs).', 'stratbox.actions.model.binding'),
    ErrorDefinition('binding.conflicting_evidence', ErrorCategory.SEMANTIC, 'Conflicting evidence', 'The conflicting evidence condition is established by _combine when first is not None and second is not None and (first != second).', 'stratbox.actions.preparation.binding'),
    ErrorDefinition('binding.conflicting_issue', ErrorCategory.SEMANTIC, 'Conflicting issue', 'The conflicting issue condition is established by _combine when first is not None and second is not None and (first != second).', 'stratbox.actions.preparation.binding'),
    ErrorDefinition('binding.conflicting_source', ErrorCategory.SEMANTIC, 'Conflicting source', 'The conflicting source condition is established by _combine when first and second and (not selected).', 'stratbox.actions.preparation.binding'),
    ErrorDefinition('binding.invalid_carrier_policy', ErrorCategory.SEMANTIC, 'Invalid carrier policy', 'The invalid carrier policy condition is established by CarrierOutputPolicy.__post_init__ when not self.port or not self.placement_parameter or (not self.buffered_value_types).', 'stratbox.actions.model.binding'),
    ErrorDefinition('binding.invalid_ports', ErrorCategory.SEMANTIC, 'Invalid ports', 'The invalid ports condition is established by SourceBindingPolicy.__post_init__ when len(set(items)) != len(items) or any((not isinstance(item, str) or not item for item in items)).', 'stratbox.actions.model.binding'),
    ErrorDefinition('binding.policy_required', ErrorCategory.SEMANTIC, 'Policy required', 'The policy required condition is established by ActionDefinition.__post_init__ when not isinstance(self.source_binding, SourceBindingPolicy).', 'stratbox.actions.model.definitions', context_schema={'subject': ContextField('reference')}),
    ErrorDefinition('binding.provider_changed', ErrorCategory.SEMANTIC, 'Provider changed', 'The provider changed condition is established by ExecutionService._verify_bound_providers when current != previous.', 'stratbox.core.execution.service', context_schema={'subject': ContextField('reference')}),
    ErrorDefinition('binding.target_mismatch', ErrorCategory.SEMANTIC, 'Target mismatch', "The target mismatch condition is established by bind_command when 'source_id' in effective and effective['source_id'] != resolved.", 'stratbox.actions.preparation.binding'),
)
