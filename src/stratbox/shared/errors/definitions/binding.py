"""Canonical binding failure definitions."""
from stratbox.shared.errors.contracts import ContextField, ErrorCategory, ErrorDefinition, RetryAdvice

DEFINITIONS = (
    ErrorDefinition('binding.conflicting_attribution', ErrorCategory.SEMANTIC, 'Conflicting attribution', 'The binding contract rejected the operation: conflicting attribution.', 'stratbox.shared.binding'),
    ErrorDefinition('binding.conflicting_evidence', ErrorCategory.SEMANTIC, 'Conflicting evidence', 'The binding contract rejected the operation: conflicting evidence.', 'stratbox.shared.binding'),
    ErrorDefinition('binding.conflicting_issue', ErrorCategory.SEMANTIC, 'Conflicting issue', 'The binding contract rejected the operation: conflicting issue.', 'stratbox.shared.binding'),
    ErrorDefinition('binding.conflicting_source', ErrorCategory.SEMANTIC, 'Conflicting source', 'The binding contract rejected the operation: conflicting source.', 'stratbox.shared.binding'),
    ErrorDefinition('binding.invalid_carrier_policy', ErrorCategory.SEMANTIC, 'Invalid carrier policy', 'The binding contract rejected the operation: invalid carrier policy.', 'stratbox.shared.binding'),
    ErrorDefinition('binding.invalid_ports', ErrorCategory.SEMANTIC, 'Invalid ports', 'The binding contract rejected the operation: invalid ports.', 'stratbox.shared.binding'),
    ErrorDefinition('binding.policy_required', ErrorCategory.SEMANTIC, 'Policy required', 'The binding contract rejected the operation: policy required.', 'stratbox.shared.binding', context_schema={'subject':ContextField('reference')}),
    ErrorDefinition('binding.provider_changed', ErrorCategory.SEMANTIC, 'Provider changed', 'The binding contract rejected the operation: provider changed.', 'stratbox.shared.binding', context_schema={'subject':ContextField('reference')}),
    ErrorDefinition('binding.target_mismatch', ErrorCategory.SEMANTIC, 'Target mismatch', 'The binding contract rejected the operation: target mismatch.', 'stratbox.shared.binding'),
)
