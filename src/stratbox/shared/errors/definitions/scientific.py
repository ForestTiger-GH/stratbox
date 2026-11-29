"""Canonical scientific failure definitions."""
from stratbox.shared.errors.contracts import ContextField, ErrorCategory, ErrorDefinition, RetryAdvice

DEFINITIONS = (
    ErrorDefinition('scientific.binding_unavailable', ErrorCategory.SEMANTIC, 'Binding unavailable', 'The binding unavailable condition is established by ExecutionService._execute_command when task.spec.command.scientific_limitations.', 'stratbox.core.execution.service', context_schema={'subject': ContextField('reference')}),
)
