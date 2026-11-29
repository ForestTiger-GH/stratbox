"""Canonical formula failure definitions."""
from stratbox.shared.errors.contracts import ContextField, ErrorCategory, ErrorDefinition, RetryAdvice

DEFINITIONS = (
    ErrorDefinition('formula.dimension_mismatch', ErrorCategory.CALCULATION, 'Dimension mismatch', 'The formula contract rejected the operation: dimension mismatch.', 'stratbox.shared.formula'),
    ErrorDefinition('formula.duplicate_operand', ErrorCategory.CALCULATION, 'Duplicate operand', 'The formula contract rejected the operation: duplicate operand.', 'stratbox.shared.formula'),
    ErrorDefinition('formula.expression_not_admitted', ErrorCategory.CALCULATION, 'Expression not admitted', 'The formula contract rejected the operation: expression not admitted.', 'stratbox.shared.formula'),
    ErrorDefinition('formula.incompatible_unit', ErrorCategory.CALCULATION, 'Incompatible unit', 'The formula contract rejected the operation: incompatible unit.', 'stratbox.shared.formula'),
    ErrorDefinition('formula.no_eligible_group', ErrorCategory.CALCULATION, 'No eligible group', 'The formula contract rejected the operation: no eligible group.', 'stratbox.shared.formula'),
    ErrorDefinition('formula.operand_missing', ErrorCategory.CALCULATION, 'Operand missing', 'The formula contract rejected the operation: operand missing.', 'stratbox.shared.formula'),
    ErrorDefinition('formula.output_dimension_mismatch', ErrorCategory.CALCULATION, 'Output dimension mismatch', 'The formula contract rejected the operation: output dimension mismatch.', 'stratbox.shared.formula'),
    ErrorDefinition('formula.semantic_mismatch', ErrorCategory.CALCULATION, 'Semantic mismatch', 'The formula contract rejected the operation: semantic mismatch.', 'stratbox.shared.formula'),
    ErrorDefinition('formula.zero_denominator', ErrorCategory.CALCULATION, 'Zero denominator', 'The formula contract rejected the operation: zero denominator.', 'stratbox.shared.formula'),
)
