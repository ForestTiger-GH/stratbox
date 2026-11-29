"""Canonical command failure definitions."""
from stratbox.shared.errors.contracts import ContextField, ErrorCategory, ErrorDefinition, RetryAdvice

DEFINITIONS = (
    ErrorDefinition('command.invalid_resources', ErrorCategory.CATALOG, 'Invalid resources', 'The invalid resources condition is established by CommandDefinition.__post_init__ when any((type(n) is not int or n < 1 for n in self.resources.values())).', 'stratbox.actions.model.definitions'),
    ErrorDefinition('command.method_required', ErrorCategory.CATALOG, 'Method required', 'The method required condition is established by bind_command when method is None.', 'stratbox.actions.preparation.binding'),
    ErrorDefinition('command.specification_required', ErrorCategory.CATALOG, 'Specification required', 'The specification required condition is established by bind_command when definition.specification_required.', 'stratbox.actions.preparation.binding'),
)
