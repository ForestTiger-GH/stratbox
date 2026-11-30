"""Canonical ratio failure definitions."""
from stratbox.shared.errors.contracts import ContextField, ErrorCategory, ErrorDefinition, RetryAdvice

DEFINITIONS = (
    ErrorDefinition('ratio.ambiguous_denominator', ErrorCategory.CALCULATION, 'Ambiguous denominator', 'The ambiguous denominator condition is established by calculate_ratio when key in right.', 'stratbox.shared.data.datasets.calculations'),
    ErrorDefinition('ratio.incompatible_inputs', ErrorCategory.CALCULATION, 'Incompatible inputs', "The incompatible inputs condition is established by calculate_ratio when matching is None or row.get('unit') != matching.get('unit') or row.get('scale', 1) != matching.get('scale', 1).", 'stratbox.shared.data.datasets.calculations'),
    ErrorDefinition('ratio.measure_kind_mismatch', ErrorCategory.CALCULATION, 'Measure kind mismatch', "The measure kind mismatch condition is established by calculate_ratio when required_kind and any((row.get('measure_kind') != required_kind for item in (numerator, denominator) for row in item.rows)).", 'stratbox.shared.data.datasets.calculations'),
    ErrorDefinition('ratio.semantic_mismatch', ErrorCategory.CALCULATION, 'Semantic mismatch', "The semantic mismatch condition is established by calculate_ratio when any((row.get(key) != matching.get(key) for key in OBSERVATION_GRAIN if key not in {'metric', 'unit', 'scale'})).", 'stratbox.shared.data.datasets.calculations'),
)
