"""Canonical completion failure definitions."""
from stratbox.shared.errors.contracts import ContextField, ErrorCategory, ErrorDefinition, RetryAdvice

DEFINITIONS = (
    ErrorDefinition('completion.invalid_outcome', ErrorCategory.EXECUTION, 'Invalid outcome', "The invalid outcome condition is established by ExecutionService._execute_command when outcome not in {'succeeded', 'partial', 'failed', 'unknown', 'cancelled'}.", 'stratbox.core.execution.service', context_schema={'subject': ContextField('reference')}),
    ErrorDefinition('completion.partial_not_allowed', ErrorCategory.EXECUTION, 'Partial not allowed', "The partial not allowed condition is established by ExecutionService._accept_outputs when outcome == 'partial' and (not command.acceptance.partial_allowed).", 'stratbox.core.execution.service', context_schema={'subject': ContextField('reference')}),
    ErrorDefinition('completion.typed_findings_required', ErrorCategory.EXECUTION, 'Typed findings required', 'The typed findings required condition is established by ExecutionService._execute_command when not isinstance(findings, (tuple, list)) or len(findings) > 1024 or any((not isinstance(item, (Diagnostic, ErrorRef)) for item in findings)).', 'stratbox.core.execution.service', context_schema={'subject': ContextField('reference')}),
)
