"""Canonical admission failure definitions."""
from stratbox.shared.errors.contracts import ContextField, ErrorCategory, ErrorDefinition, RetryAdvice

DEFINITIONS = (
    ErrorDefinition('admission.cyclic_plan_value', ErrorCategory.EXECUTION, 'Cyclic plan value', 'The admission contract rejected the operation: cyclic plan value.', 'stratbox.shared.admission'),
    ErrorDefinition('admission.decision_invalid', ErrorCategory.EXECUTION, 'Decision invalid', 'The admission contract rejected the operation: decision invalid.', 'stratbox.shared.admission'),
    ErrorDefinition('admission.decision_mismatch', ErrorCategory.EXECUTION, 'Decision mismatch', 'The admission contract rejected the operation: decision mismatch.', 'stratbox.shared.admission', context_schema={'subject':ContextField('reference')}),
    ErrorDefinition('admission.decision_required', ErrorCategory.EXECUTION, 'Decision required', 'The admission contract rejected the operation: decision required.', 'stratbox.shared.admission', context_schema={'subject':ContextField('reference')}),
    ErrorDefinition('admission.effect_constraint', ErrorCategory.EXECUTION, 'Effect constraint', 'The admission contract rejected the operation: effect constraint.', 'stratbox.shared.admission'),
    ErrorDefinition('admission.guard_callable_required', ErrorCategory.EXECUTION, 'Guard callable required', 'The admission contract rejected the operation: guard callable required.', 'stratbox.shared.admission', context_schema={'subject':ContextField('reference')}),
    ErrorDefinition('admission.opaque_callable', ErrorCategory.EXECUTION, 'Opaque callable', 'The admission contract rejected the operation: opaque callable.', 'stratbox.shared.admission'),
    ErrorDefinition('admission.open_runs', ErrorCategory.EXECUTION, 'Open runs', 'The admission contract rejected the operation: open runs.', 'stratbox.shared.admission', context_schema={'subject':ContextField('reference')}),
    ErrorDefinition('admission.pending_runs', ErrorCategory.EXECUTION, 'Pending runs', 'The admission contract rejected the operation: pending runs.', 'stratbox.shared.admission', context_schema={'subject':ContextField('reference')}),
    ErrorDefinition('admission.phase_invalid', ErrorCategory.EXECUTION, 'Phase invalid', 'The admission contract rejected the operation: phase invalid.', 'stratbox.shared.admission'),
    ErrorDefinition('admission.plan_bytes', ErrorCategory.EXECUTION, 'Plan bytes', 'The admission contract rejected the operation: plan bytes.', 'stratbox.shared.admission', context_schema={'subject':ContextField('reference')}),
    ErrorDefinition('admission.plan_depth', ErrorCategory.EXECUTION, 'Plan depth', 'The admission contract rejected the operation: plan depth.', 'stratbox.shared.admission'),
    ErrorDefinition('admission.plan_nodes', ErrorCategory.EXECUTION, 'Plan nodes', 'The admission contract rejected the operation: plan nodes.', 'stratbox.shared.admission', context_schema={'subject':ContextField('reference')}),
    ErrorDefinition('admission.plan_objects', ErrorCategory.EXECUTION, 'Plan objects', 'The admission contract rejected the operation: plan objects.', 'stratbox.shared.admission'),
    ErrorDefinition('admission.prepared_plan_required', ErrorCategory.EXECUTION, 'Prepared plan required', 'The admission contract rejected the operation: prepared plan required.', 'stratbox.shared.admission'),
    ErrorDefinition('admission.rejection_reason_required', ErrorCategory.EXECUTION, 'Rejection reason required', 'The admission contract rejected the operation: rejection reason required.', 'stratbox.shared.admission'),
    ErrorDefinition('admission.total_nodes', ErrorCategory.EXECUTION, 'Total nodes', 'The admission contract rejected the operation: total nodes.', 'stratbox.shared.admission', context_schema={'subject':ContextField('reference')}),
    ErrorDefinition('admission.total_plan_bytes', ErrorCategory.EXECUTION, 'Total plan bytes', 'The admission contract rejected the operation: total plan bytes.', 'stratbox.shared.admission', context_schema={'subject':ContextField('reference')}),
)
