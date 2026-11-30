"""Canonical formula failure definitions."""
from stratbox.shared.errors.contracts import ContextField, ErrorCategory, ErrorDefinition, RetryAdvice

DEFINITIONS = (
    ErrorDefinition('formula.dimension_mismatch', ErrorCategory.CALCULATION, 'Dimension mismatch', 'The dimension mismatch condition is established by calculate_formula.evaluate when au != bu.', 'stratbox.shared.data.datasets.calculations'),
    ErrorDefinition('formula.duplicate_operand', ErrorCategory.CALCULATION, 'Duplicate operand', 'The duplicate operand condition is established by calculate_formula when name in bucket.', 'stratbox.shared.data.datasets.calculations'),
    ErrorDefinition('formula.expression_not_admitted', ErrorCategory.CALCULATION, 'Expression not admitted', 'A formula contains an AST node outside the admitted named operands, numeric constants, unary signs and arithmetic addition, subtraction, multiplication or division.', 'stratbox.shared.formula'),
    ErrorDefinition('formula.incompatible_unit', ErrorCategory.CALCULATION, 'Incompatible unit', "The incompatible unit condition is established by calculate_formula when len(units) != 1 or next(iter(units))[0] != _get(settings, 'unit').", 'stratbox.shared.data.datasets.calculations'),
    ErrorDefinition('formula.no_eligible_group', ErrorCategory.CALCULATION, 'No eligible group', 'The no eligible group condition is established by calculate_formula when not result.', 'stratbox.shared.data.datasets.calculations'),
    ErrorDefinition('formula.operand_missing', ErrorCategory.CALCULATION, 'Operand missing', 'The operand missing condition is established by calculate_formula when set(rows) != set(operands).', 'stratbox.shared.data.datasets.calculations'),
    ErrorDefinition('formula.output_dimension_mismatch', ErrorCategory.CALCULATION, 'Output dimension mismatch', 'The output dimension mismatch condition is established by calculate_formula when dimensions != expected.', 'stratbox.shared.data.datasets.calculations'),
    ErrorDefinition('formula.semantic_mismatch', ErrorCategory.CALCULATION, 'Semantic mismatch', 'The semantic mismatch condition is established by calculate_formula when len({_grain_key(row, semantic) for row in rows.values()}) != 1.', 'stratbox.shared.data.datasets.calculations'),
    ErrorDefinition('formula.zero_denominator', ErrorCategory.CALCULATION, 'Zero denominator', 'The zero denominator condition is established by calculate_formula.evaluate when b == 0.', 'stratbox.shared.data.datasets.calculations'),
)
