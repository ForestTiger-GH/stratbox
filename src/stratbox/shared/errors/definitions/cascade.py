"""Canonical cascade failure definitions."""
from stratbox.shared.errors.contracts import ContextField, ErrorCategory, ErrorDefinition, RetryAdvice

DEFINITIONS = (
    ErrorDefinition('cascade.members_required', ErrorCategory.SEMANTIC, 'Members required', "The members required condition is established by _compose when not parameters.get('allow_empty', False) or publish_release.", 'stratbox.actions.cascades._composition'),
    ErrorDefinition('cascade.scenario_required', ErrorCategory.SEMANTIC, 'Scenario required', "The scenario required condition is established by _compose when catalog.get(action).kind != 'scenario'.", 'stratbox.actions.cascades._composition'),
)
