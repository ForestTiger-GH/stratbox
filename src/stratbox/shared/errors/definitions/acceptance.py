"""Canonical acceptance failure definitions."""
from stratbox.shared.errors.contracts import ContextField, ErrorCategory, ErrorDefinition, RetryAdvice

DEFINITIONS = (
    ErrorDefinition('acceptance.assessment_required', ErrorCategory.VALIDATION, 'Assessment required', 'The acceptance contract rejected the operation: assessment required.', 'stratbox.shared.acceptance'),
    ErrorDefinition('acceptance.coherent_outputs_missing', ErrorCategory.VALIDATION, 'Coherent outputs missing', 'The acceptance contract rejected the operation: coherent outputs missing.', 'stratbox.shared.acceptance'),
    ErrorDefinition('acceptance.collection_element_type_mismatch', ErrorCategory.VALIDATION, 'Collection element type mismatch', 'The acceptance contract rejected the operation: collection element type mismatch.', 'stratbox.shared.acceptance'),
    ErrorDefinition('acceptance.condition_not_satisfied', ErrorCategory.VALIDATION, 'Condition not satisfied', 'The acceptance contract rejected the operation: condition not satisfied.', 'stratbox.shared.acceptance', context_schema={'subject':ContextField('reference')}),
    ErrorDefinition('acceptance.coordinate_coverage_missing', ErrorCategory.VALIDATION, 'Coordinate coverage missing', 'The acceptance contract rejected the operation: coordinate coverage missing.', 'stratbox.shared.acceptance'),
    ErrorDefinition('acceptance.coverage_missing', ErrorCategory.VALIDATION, 'Coverage missing', 'The acceptance contract rejected the operation: coverage missing.', 'stratbox.shared.acceptance'),
    ErrorDefinition('acceptance.dynamic_scope_rejected', ErrorCategory.VALIDATION, 'Dynamic scope rejected', 'The acceptance contract rejected the operation: dynamic scope rejected.', 'stratbox.shared.acceptance', context_schema={'subject':ContextField('reference')}),
    ErrorDefinition('acceptance.output_outcome_not_admitted', ErrorCategory.VALIDATION, 'Output outcome not admitted', 'The acceptance contract rejected the operation: output outcome not admitted.', 'stratbox.shared.acceptance', context_schema={'subject':ContextField('reference')}),
    ErrorDefinition('acceptance.output_unavailable', ErrorCategory.VALIDATION, 'Output unavailable', 'The acceptance contract rejected the operation: output unavailable.', 'stratbox.shared.acceptance', context_schema={'subject':ContextField('reference')}),
    ErrorDefinition('acceptance.predicate', ErrorCategory.VALIDATION, 'Predicate', 'The acceptance contract rejected the operation: predicate.', 'stratbox.shared.acceptance'),
    ErrorDefinition('acceptance.qualification_missing', ErrorCategory.VALIDATION, 'Qualification missing', 'The acceptance contract rejected the operation: qualification missing.', 'stratbox.shared.acceptance'),
    ErrorDefinition('acceptance.required_obligation_failed', ErrorCategory.VALIDATION, 'Required obligation failed', 'The acceptance contract rejected the operation: required obligation failed.', 'stratbox.shared.acceptance', context_schema={'subject':ContextField('reference'),'obligation':ContextField('text',max_length=256),'outcome':ContextField('reference')}),
    ErrorDefinition('acceptance.unknown_obligation', ErrorCategory.VALIDATION, 'Unknown obligation', 'The acceptance contract rejected the operation: unknown obligation.', 'stratbox.shared.acceptance', context_schema={'subject':ContextField('reference')}),
    ErrorDefinition('acceptance.value_type_mismatch', ErrorCategory.VALIDATION, 'Value type mismatch', 'The acceptance contract rejected the operation: value type mismatch.', 'stratbox.shared.acceptance', context_schema={'subject':ContextField('reference')}),
)
