"""Canonical diagnostic failure definitions."""
from stratbox.shared.errors.contracts import ContextField, ErrorCategory, ErrorDefinition, RetryAdvice

DEFINITIONS = (
    ErrorDefinition('diagnostic.context_invalid', ErrorCategory.OBSERVABILITY, 'Context invalid', 'The diagnostic contract rejected the operation: context invalid.', 'stratbox.shared.diagnostic', context_schema={'error_code':ContextField('reference'),'omitted_fields':ContextField('int',minimum=0)}),
    ErrorDefinition('diagnostic.contract_violation', ErrorCategory.OBSERVABILITY, 'Contract violation', 'An action emitted a failure outside its resolved diagnostic contract. The original occurrence remains available by its cause reference.', 'stratbox.shared.diagnostic', default_retry=RetryAdvice.INSPECT_DEFECT, context_schema={'undeclared_code':ContextField('reference',required=True),'occurrence_ref':ContextField('reference',required=True),'action_id':ContextField('reference',nullable=True)}),
)
