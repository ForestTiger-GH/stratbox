"""Canonical output failure definitions."""
from stratbox.shared.errors.contracts import ContextField, ErrorCategory, ErrorDefinition, RetryAdvice

DEFINITIONS = (
    ErrorDefinition('output.mapping_required', ErrorCategory.EXECUTION, 'Mapping required', 'The mapping required condition is established by ExecutionService._execute_command when not (len(task.spec.command.outputs) == 1).', 'stratbox.core.execution.service', context_schema={'subject': ContextField('reference')}),
    ErrorDefinition('output.required', ErrorCategory.EXECUTION, 'Required', 'The required condition is established by ExecutionService._accept_outputs when port.required.', 'stratbox.core.execution.service', context_schema={'subject': ContextField('reference')}),
    ErrorDefinition('output.unknown', ErrorCategory.EXECUTION, 'Unknown', 'The unknown condition is established by ExecutionService._accept_outputs when set(outputs) - command.outputs.keys().', 'stratbox.core.execution.service', context_schema={'subject': ContextField('reference')}),
)
