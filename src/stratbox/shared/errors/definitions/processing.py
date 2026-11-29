"""Canonical processing failure definitions."""
from stratbox.shared.errors.contracts import ContextField, ErrorCategory, ErrorDefinition, RetryAdvice

DEFINITIONS = (
    ErrorDefinition('processing.action_invalid', ErrorCategory.SEMANTIC, 'Action invalid', 'The processing contract rejected the operation: action invalid.', 'stratbox.shared.processing'),
    ErrorDefinition('processing.availability_invalid', ErrorCategory.SEMANTIC, 'Availability invalid', 'The processing contract rejected the operation: availability invalid.', 'stratbox.shared.processing'),
    ErrorDefinition('processing.availability_required', ErrorCategory.SEMANTIC, 'Availability required', 'The processing contract rejected the operation: availability required.', 'stratbox.shared.processing'),
    ErrorDefinition('processing.aware_time_required', ErrorCategory.SEMANTIC, 'Aware time required', 'The processing contract rejected the operation: aware time required.', 'stratbox.shared.processing'),
    ErrorDefinition('processing.basis_invalid', ErrorCategory.SEMANTIC, 'Basis invalid', 'The processing contract rejected the operation: basis invalid.', 'stratbox.shared.processing'),
    ErrorDefinition('processing.bound_command_required', ErrorCategory.SEMANTIC, 'Bound command required', 'The processing contract rejected the operation: bound command required.', 'stratbox.shared.processing'),
    ErrorDefinition('processing.direct_command_required', ErrorCategory.SEMANTIC, 'Direct command required', 'The processing contract rejected the operation: direct command required.', 'stratbox.shared.processing'),
    ErrorDefinition('processing.duplicate_requirement', ErrorCategory.SEMANTIC, 'Duplicate requirement', 'The processing contract rejected the operation: duplicate requirement.', 'stratbox.shared.processing'),
    ErrorDefinition('processing.evaluation_time_required', ErrorCategory.SEMANTIC, 'Evaluation time required', 'The processing contract rejected the operation: evaluation time required.', 'stratbox.shared.processing'),
    ErrorDefinition('processing.freshness_invalid', ErrorCategory.SEMANTIC, 'Freshness invalid', 'The processing contract rejected the operation: freshness invalid.', 'stratbox.shared.processing'),
    ErrorDefinition('processing.future_availability', ErrorCategory.SEMANTIC, 'Future availability', 'The processing contract rejected the operation: future availability.', 'stratbox.shared.processing'),
    ErrorDefinition('processing.future_observation_cutoff', ErrorCategory.SEMANTIC, 'Future observation cutoff', 'The processing contract rejected the operation: future observation cutoff.', 'stratbox.shared.processing'),
    ErrorDefinition('processing.goal_invalid', ErrorCategory.SEMANTIC, 'Goal invalid', 'The processing contract rejected the operation: goal invalid.', 'stratbox.shared.processing'),
    ErrorDefinition('processing.identity_limit', ErrorCategory.SEMANTIC, 'Identity limit', 'The processing contract rejected the operation: identity limit.', 'stratbox.shared.processing'),
    ErrorDefinition('processing.identity_limits_invalid', ErrorCategory.SEMANTIC, 'Identity limits invalid', 'The processing contract rejected the operation: identity limits invalid.', 'stratbox.shared.processing'),
    ErrorDefinition('processing.invalid_members', ErrorCategory.SEMANTIC, 'Invalid members', 'The processing contract rejected the operation: invalid members.', 'stratbox.shared.processing'),
    ErrorDefinition('processing.named_inputs_required', ErrorCategory.SEMANTIC, 'Named inputs required', 'The processing contract rejected the operation: named inputs required.', 'stratbox.shared.processing'),
    ErrorDefinition('processing.observation_scope_conflict', ErrorCategory.SEMANTIC, 'Observation scope conflict', 'The processing contract rejected the operation: observation scope conflict.', 'stratbox.shared.processing'),
    ErrorDefinition('processing.output_name_invalid', ErrorCategory.SEMANTIC, 'Output name invalid', 'The processing contract rejected the operation: output name invalid.', 'stratbox.shared.processing'),
    ErrorDefinition('processing.policy_conflict', ErrorCategory.SEMANTIC, 'Policy conflict', 'The processing contract rejected the operation: policy conflict.', 'stratbox.shared.processing'),
    ErrorDefinition('processing.requirement_invalid', ErrorCategory.SEMANTIC, 'Requirement invalid', 'The processing contract rejected the operation: requirement invalid.', 'stratbox.shared.processing'),
    ErrorDefinition('processing.source_observation_required', ErrorCategory.SEMANTIC, 'Source observation required', 'The processing contract rejected the operation: source observation required.', 'stratbox.shared.processing'),
    ErrorDefinition('processing.state_snapshot_required', ErrorCategory.SEMANTIC, 'State snapshot required', 'The processing contract rejected the operation: state snapshot required.', 'stratbox.shared.processing'),
    ErrorDefinition('processing.typed_input_required', ErrorCategory.SEMANTIC, 'Typed input required', 'The processing contract rejected the operation: typed input required.', 'stratbox.shared.processing', context_schema={'subject':ContextField('reference')}),
)
