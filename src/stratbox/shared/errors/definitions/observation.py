"""Canonical observation failure definitions."""
from stratbox.shared.errors.contracts import ContextField, ErrorCategory, ErrorDefinition, RetryAdvice

DEFINITIONS = (
    ErrorDefinition('observation.callback_required', ErrorCategory.OBSERVABILITY, 'Callback required', 'The observation contract rejected the operation: callback required.', 'stratbox.shared.observation', context_schema={'stream_id':ContextField('reference'),'sequence':ContextField('int',minimum=0),'subject':ContextField('reference')}),
    ErrorDefinition('observation.optional_sink_closed', ErrorCategory.OBSERVABILITY, 'Optional sink closed', 'The observation contract rejected the operation: optional sink closed.', 'stratbox.shared.observation', context_schema={'stream_id':ContextField('reference'),'sequence':ContextField('int',minimum=0)}),
    ErrorDefinition('observation.optional_sink_failed', ErrorCategory.OBSERVABILITY, 'Optional sink failed', 'The observation contract rejected the operation: optional sink failed.', 'stratbox.shared.observation', context_schema={'stream_id':ContextField('reference'),'sequence':ContextField('int',minimum=0)}),
    ErrorDefinition('observation.optional_sink_overflow', ErrorCategory.OBSERVABILITY, 'Optional sink overflow', 'The observation contract rejected the operation: optional sink overflow.', 'stratbox.shared.observation', context_schema={'stream_id':ContextField('reference'),'sequence':ContextField('int',minimum=0)}),
)
