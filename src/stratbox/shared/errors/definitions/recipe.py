"""Canonical recipe failure definitions."""
from stratbox.shared.errors.contracts import ContextField, ErrorCategory, ErrorDefinition, RetryAdvice

DEFINITIONS = (
    ErrorDefinition('recipe.archive_depth_limit', ErrorCategory.CATALOG, 'Archive depth limit', 'The recipe contract rejected the operation: archive depth limit.', 'stratbox.shared.recipe'),
    ErrorDefinition('recipe.bound_exceeded', ErrorCategory.CATALOG, 'Bound exceeded', 'The recipe contract rejected the operation: bound exceeded.', 'stratbox.shared.recipe', context_schema={'subject':ContextField('reference')}),
    ErrorDefinition('recipe.contract_conflict', ErrorCategory.CATALOG, 'Contract conflict', 'The recipe contract rejected the operation: contract conflict.', 'stratbox.shared.recipe'),
    ErrorDefinition('recipe.definition_identity_changed', ErrorCategory.CATALOG, 'Definition identity changed', 'The recipe contract rejected the operation: definition identity changed.', 'stratbox.shared.recipe'),
    ErrorDefinition('recipe.graph_required', ErrorCategory.CATALOG, 'Graph required', 'The recipe contract rejected the operation: graph required.', 'stratbox.shared.recipe'),
    ErrorDefinition('recipe.invalid_bound', ErrorCategory.CATALOG, 'Invalid bound', 'The recipe contract rejected the operation: invalid bound.', 'stratbox.shared.recipe'),
    ErrorDefinition('recipe.member_limit', ErrorCategory.CATALOG, 'Member limit', 'The recipe contract rejected the operation: member limit.', 'stratbox.shared.recipe'),
    ErrorDefinition('recipe.no_supported_representation', ErrorCategory.CATALOG, 'No supported representation', 'The recipe contract rejected the operation: no supported representation.', 'stratbox.shared.recipe', context_schema={'subject':ContextField('reference')}),
    ErrorDefinition('recipe.structured_format_required', ErrorCategory.CATALOG, 'Structured format required', 'The recipe contract rejected the operation: structured format required.', 'stratbox.shared.recipe'),
    ErrorDefinition('recipe.unbounded_recursion', ErrorCategory.CATALOG, 'Unbounded recursion', 'The recipe contract rejected the operation: unbounded recursion.', 'stratbox.shared.recipe', context_schema={'subject':ContextField('reference')}),
    ErrorDefinition('recipe.undeclared_call', ErrorCategory.CATALOG, 'Undeclared call', 'The recipe contract rejected the operation: undeclared call.', 'stratbox.shared.recipe'),
    ErrorDefinition('recipe.undeclared_port', ErrorCategory.CATALOG, 'Undeclared port', 'The recipe contract rejected the operation: undeclared port.', 'stratbox.shared.recipe'),
)
