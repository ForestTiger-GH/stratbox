"""Canonical ratio failure definitions."""
from stratbox.shared.errors.contracts import ContextField, ErrorCategory, ErrorDefinition, RetryAdvice

DEFINITIONS = (
    ErrorDefinition('ratio.ambiguous_denominator', ErrorCategory.CALCULATION, 'Ambiguous denominator', 'The ratio contract rejected the operation: ambiguous denominator.', 'stratbox.shared.ratio'),
    ErrorDefinition('ratio.incompatible_inputs', ErrorCategory.CALCULATION, 'Incompatible inputs', 'The ratio contract rejected the operation: incompatible inputs.', 'stratbox.shared.ratio'),
    ErrorDefinition('ratio.measure_kind_mismatch', ErrorCategory.CALCULATION, 'Measure kind mismatch', 'The ratio contract rejected the operation: measure kind mismatch.', 'stratbox.shared.ratio'),
    ErrorDefinition('ratio.semantic_mismatch', ErrorCategory.CALCULATION, 'Semantic mismatch', 'The ratio contract rejected the operation: semantic mismatch.', 'stratbox.shared.ratio'),
)
