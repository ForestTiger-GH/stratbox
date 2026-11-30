"""Canonical diagnostic failure definitions."""
from stratbox.shared.errors.contracts import ContextField, ErrorCategory, ErrorDefinition, RetryAdvice

DEFINITIONS = (
    ErrorDefinition('diagnostic.invalid_contract', ErrorCategory.VALIDATION, 'Invalid diagnostic contract', 'A prepared scope or bound command lacks the immutable DiagnosticContract required to establish its applicable failures. Plan validation rejects this value before execution.', 'stratbox.actions.plan.validation', context_schema={'contract_role': ContextField('enum', required=True, allowed_values=('scope', 'command'))}),
    ErrorDefinition('diagnostic.context_invalid', ErrorCategory.OBSERVABILITY, 'Context invalid', 'A typed occurrence contains context fields outside its declared schema or omits required context. Preserve the primary error and discard the unsafe fields.', 'stratbox.core.observability.diagnostics', context_schema={'error_code': ContextField('reference'), 'omitted_fields': ContextField('int', minimum=0)}),
    ErrorDefinition('diagnostic.contract_violation', ErrorCategory.OBSERVABILITY, 'Contract violation', 'An action emitted a failure outside its resolved diagnostic contract. The original occurrence remains available by its cause reference.', 'stratbox.shared.diagnostic', default_retry=RetryAdvice.INSPECT_DEFECT, context_schema={'undeclared_code':ContextField('reference',required=True),'occurrence_ref':ContextField('reference',required=True),'action_id':ContextField('reference',nullable=True)}),
)
