"""Canonical method failure definitions."""
from stratbox.shared.errors.contracts import ContextField, ErrorCategory, ErrorDefinition, RetryAdvice

DEFINITIONS = (
    ErrorDefinition('method.invalid_progress', ErrorCategory.CATALOG, 'Invalid progress declaration',
                    'An activity declaration requires a bounded set of unique phases and one unit per phase.',
                    'stratbox.actions.model.activity'),
    ErrorDefinition('method.invalid_locator', ErrorCategory.CATALOG, 'Invalid locator', "The invalid locator condition is established by MethodRef.__post_init__ when not sep or not all((p.isidentifier() and (not p.startswith('__')) for p in module.split('.'))) or (not name.isidentifier()) or name.startswith('_').", 'stratbox.actions.model.methods'),
    ErrorDefinition('method.not_callable', ErrorCategory.CATALOG, 'Not callable', 'The not callable condition is established by MethodRef.resolve when not callable(result).', 'stratbox.actions.model.methods'),
)
