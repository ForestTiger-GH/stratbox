"""Canonical calculation failure definitions."""
from stratbox.shared.errors.contracts import ContextField, ErrorCategory, ErrorDefinition, RetryAdvice

DEFINITIONS = (
    ErrorDefinition('calculation.accumulation_window_mismatch', ErrorCategory.CALCULATION, 'Accumulation window mismatch', 'The calculation contract rejected the operation: accumulation window mismatch.', 'stratbox.shared.calculation'),
    ErrorDefinition('calculation.change_selection_invalid', ErrorCategory.CALCULATION, 'Change selection invalid', 'The calculation contract rejected the operation: change selection invalid.', 'stratbox.shared.calculation'),
    ErrorDefinition('calculation.cumulative_flow_required', ErrorCategory.CALCULATION, 'Cumulative flow required', 'The calculation contract rejected the operation: cumulative flow required.', 'stratbox.shared.calculation'),
    ErrorDefinition('calculation.duplicate_period', ErrorCategory.CALCULATION, 'Duplicate period', 'The calculation contract rejected the operation: duplicate period.', 'stratbox.shared.calculation'),
    ErrorDefinition('calculation.explicit_flow_period_required', ErrorCategory.CALCULATION, 'Explicit flow period required', 'The calculation contract rejected the operation: explicit flow period required.', 'stratbox.shared.calculation'),
    ErrorDefinition('calculation.flow_frequency_unsupported', ErrorCategory.CALCULATION, 'Flow frequency unsupported', 'The calculation contract rejected the operation: flow frequency unsupported.', 'stratbox.shared.calculation'),
    ErrorDefinition('calculation.flow_period_invalid', ErrorCategory.CALCULATION, 'Flow period invalid', 'The calculation contract rejected the operation: flow period invalid.', 'stratbox.shared.calculation'),
    ErrorDefinition('calculation.index_required', ErrorCategory.CALCULATION, 'Index required', 'The calculation contract rejected the operation: index required.', 'stratbox.shared.calculation'),
    ErrorDefinition('calculation.input_topology', ErrorCategory.CALCULATION, 'Input topology', 'The calculation contract rejected the operation: input topology.', 'stratbox.shared.calculation', context_schema={'subject':ContextField('reference')}),
    ErrorDefinition('calculation.invalid_change_mode', ErrorCategory.CALCULATION, 'Invalid change mode', 'The calculation contract rejected the operation: invalid change mode.', 'stratbox.shared.calculation'),
    ErrorDefinition('calculation.measure_kind_mismatch', ErrorCategory.CALCULATION, 'Measure kind mismatch', 'The calculation contract rejected the operation: measure kind mismatch.', 'stratbox.shared.calculation'),
    ErrorDefinition('calculation.model_specification_required', ErrorCategory.CALCULATION, 'Model specification required', 'The calculation contract rejected the operation: model specification required.', 'stratbox.shared.calculation'),
    ErrorDefinition('calculation.no_comparable_pair', ErrorCategory.CALCULATION, 'No comparable pair', 'The calculation contract rejected the operation: no comparable pair.', 'stratbox.shared.calculation'),
    ErrorDefinition('calculation.nonfinite', ErrorCategory.CALCULATION, 'Nonfinite', 'The calculation contract rejected the operation: nonfinite.', 'stratbox.shared.calculation'),
    ErrorDefinition('calculation.numeric_value_required', ErrorCategory.CALCULATION, 'Numeric value required', 'The calculation contract rejected the operation: numeric value required.', 'stratbox.shared.calculation'),
    ErrorDefinition('calculation.preceding_ytd_required', ErrorCategory.CALCULATION, 'Preceding ytd required', 'The calculation contract rejected the operation: preceding ytd required.', 'stratbox.shared.calculation'),
    ErrorDefinition('calculation.precision_limit', ErrorCategory.CALCULATION, 'Precision limit', 'The calculation contract rejected the operation: precision limit.', 'stratbox.shared.calculation'),
    ErrorDefinition('calculation.selected_period_missing', ErrorCategory.CALCULATION, 'Selected period missing', 'The calculation contract rejected the operation: selected period missing.', 'stratbox.shared.calculation'),
    ErrorDefinition('calculation.ytd_period_gap', ErrorCategory.CALCULATION, 'Ytd period gap', 'The calculation contract rejected the operation: ytd period gap.', 'stratbox.shared.calculation'),
)
