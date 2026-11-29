"""Canonical input failure definitions."""
from stratbox.shared.errors.contracts import ContextField, ErrorCategory, ErrorDefinition, RetryAdvice

DEFINITIONS = (
    ErrorDefinition('input.condition_unavailable', ErrorCategory.INPUT, 'Condition unavailable', 'A task condition depends on a value reference that is unavailable. The task cannot evaluate its declared execution condition.', 'stratbox.core.execution.service', context_schema={'subject': ContextField('reference')}),
    ErrorDefinition('input.payload_required', ErrorCategory.INPUT, 'Payload required', 'The payload required condition is established by use_payload when not isinstance(payload, SourcePayload).', 'stratbox.core.formats.source_validation', context_schema={'subject': ContextField('reference')}),
    ErrorDefinition('input.receipt_invalid', ErrorCategory.INPUT, 'Receipt invalid', 'The receipt invalid condition is established by UsedInputReceipt.__post_init__ when any((value is not None and (not isinstance(value, str) or not value) for value in (self.source_id, self.member))).', 'stratbox.shared.evidence'),
    ErrorDefinition('input.required', ErrorCategory.INPUT, 'Required', 'The required condition is established by ExecutionService._coordinate when port.required.', 'stratbox.core.execution.service', context_schema={'subject': ContextField('reference')}),
)
