"""Canonical acquisition failure definitions."""
from stratbox.shared.errors.contracts import ContextField, ErrorCategory, ErrorDefinition, RetryAdvice

DEFINITIONS = (
    ErrorDefinition('acquisition.unsupported_delivery', ErrorCategory.SOURCE, 'Unsupported delivery', 'The unsupported delivery condition is established by ExecutionService._structural when template is None.', 'stratbox.core.execution.service', context_schema={'subject': ContextField('reference')}),
    ErrorDefinition('acquisition.unsupported_locator', ErrorCategory.SOURCE, 'Unsupported locator', "The unsupported locator condition is established by ExecutionService._structural when not (isinstance(locator, str) and ('://' not in locator or locator.startswith('file://'))).", 'stratbox.core.materials.selection', context_schema={'subject': ContextField('reference')}),
)
