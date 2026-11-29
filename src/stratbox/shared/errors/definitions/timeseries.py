"""Canonical timeseries failure definitions."""
from stratbox.shared.errors.contracts import ContextField, ErrorCategory, ErrorDefinition, RetryAdvice

DEFINITIONS = (
    ErrorDefinition('timeseries.adjustment_input_mismatch', ErrorCategory.CALCULATION, 'Adjustment input mismatch', 'The timeseries contract rejected the operation: adjustment input mismatch.', 'stratbox.shared.timeseries'),
    ErrorDefinition('timeseries.adjustment_invalid_values', ErrorCategory.CALCULATION, 'Adjustment invalid values', 'The timeseries contract rejected the operation: adjustment invalid values.', 'stratbox.shared.timeseries'),
    ErrorDefinition('timeseries.adjustment_not_admitted', ErrorCategory.CALCULATION, 'Adjustment not admitted', 'The timeseries contract rejected the operation: adjustment not admitted.', 'stratbox.shared.timeseries'),
    ErrorDefinition('timeseries.adjustment_semantic_mismatch', ErrorCategory.CALCULATION, 'Adjustment semantic mismatch', 'The timeseries contract rejected the operation: adjustment semantic mismatch.', 'stratbox.shared.timeseries'),
    ErrorDefinition('timeseries.diagnostic_checks_required', ErrorCategory.CALCULATION, 'Diagnostic checks required', 'The timeseries contract rejected the operation: diagnostic checks required.', 'stratbox.shared.timeseries'),
    ErrorDefinition('timeseries.diagnostics_not_admitted', ErrorCategory.CALCULATION, 'Diagnostics not admitted', 'The timeseries contract rejected the operation: diagnostics not admitted.', 'stratbox.shared.timeseries'),
    ErrorDefinition('timeseries.insufficient_history', ErrorCategory.CALCULATION, 'Insufficient history', 'The timeseries contract rejected the operation: insufficient history.', 'stratbox.shared.timeseries'),
    ErrorDefinition('timeseries.invalid_periods', ErrorCategory.CALCULATION, 'Invalid periods', 'The timeseries contract rejected the operation: invalid periods.', 'stratbox.shared.timeseries'),
    ErrorDefinition('timeseries.missing_values', ErrorCategory.CALCULATION, 'Missing values', 'The timeseries contract rejected the operation: missing values.', 'stratbox.shared.timeseries'),
    ErrorDefinition('timeseries.semantics_required', ErrorCategory.CALCULATION, 'Semantics required', 'The timeseries contract rejected the operation: semantics required.', 'stratbox.shared.timeseries'),
    ErrorDefinition('timeseries.typed_adjustment_required', ErrorCategory.CALCULATION, 'Typed adjustment required', 'The timeseries contract rejected the operation: typed adjustment required.', 'stratbox.shared.timeseries'),
    ErrorDefinition('timeseries.unique_grain_required', ErrorCategory.CALCULATION, 'Unique grain required', 'The timeseries contract rejected the operation: unique grain required.', 'stratbox.shared.timeseries'),
)
