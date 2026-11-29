"""Canonical cascade failure definitions."""
from stratbox.shared.errors.contracts import ContextField, ErrorCategory, ErrorDefinition, RetryAdvice

DEFINITIONS = (
    ErrorDefinition('cascade.members_required', ErrorCategory.SEMANTIC, 'Members required', 'The cascade contract rejected the operation: members required.', 'stratbox.shared.cascade'),
    ErrorDefinition('cascade.scenario_required', ErrorCategory.SEMANTIC, 'Scenario required', 'The cascade contract rejected the operation: scenario required.', 'stratbox.shared.cascade'),
)
