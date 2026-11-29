"""Canonical predicate failure definitions."""
from stratbox.shared.errors.contracts import ContextField, ErrorCategory, ErrorDefinition, RetryAdvice

DEFINITIONS = (
    ErrorDefinition('predicate.invalid_operator', ErrorCategory.VALIDATION, 'Invalid operator', "The invalid operator condition is established by SemanticPredicate.__post_init__ when self.operator not in {'nonempty', 'equals', 'one_of', 'minimum', 'maximum', 'contains'}.", 'stratbox.actions.model.contracts'),
    ErrorDefinition('predicate.invalid_path', ErrorCategory.VALIDATION, 'Invalid path', "The invalid path condition is established by SemanticPredicate.__post_init__ when any((not p.isidentifier() or p.startswith('_') for p in self.path.split('.') if p)).", 'stratbox.actions.model.contracts'),
)
