"""Canonical recipe failure definitions."""
from stratbox.shared.errors.contracts import ContextField, ErrorCategory, ErrorDefinition, RetryAdvice

DEFINITIONS = (
    ErrorDefinition('recipe.archive_depth_limit', ErrorCategory.CATALOG, 'Archive depth limit', 'The archive depth limit condition is established by any_representation when depth >= limit.', 'stratbox.actions.operations.records.extraction._extraction'),
    ErrorDefinition('recipe.bound_exceeded', ErrorCategory.CATALOG, 'Bound exceeded', 'The bound exceeded condition is established by validate_graph_size when depth > max_depth.', 'stratbox.actions.catalog.closure', context_schema={'subject': ContextField('reference')}),
    ErrorDefinition('recipe.contract_conflict', ErrorCategory.CATALOG, 'Contract conflict', 'The contract conflict condition is established by preserve_port_contract when not outcomes.', 'stratbox.actions.preparation.binding'),
    ErrorDefinition('recipe.definition_identity_changed', ErrorCategory.CATALOG, 'Definition identity changed', 'The definition identity changed condition is established by resolve_recipe when type(resolved) is not type(definition) or resolved.id != definition.id.', 'stratbox.actions.preparation.recipes'),
    ErrorDefinition('recipe.graph_required', ErrorCategory.CATALOG, 'Graph required', 'The graph required condition is established by validate_graph_body when not isinstance(body, GraphBody).', 'stratbox.actions.catalog.validation'),
    ErrorDefinition('recipe.invalid_bound', ErrorCategory.CATALOG, 'Invalid bound', 'The invalid bound condition is established by ActionDefinition.__post_init__ when any((type(value) is not int or value < 1 for value in self.recipe_bounds.values())).', 'stratbox.actions.model.definitions'),
    ErrorDefinition('recipe.member_limit', ErrorCategory.CATALOG, 'Member limit', 'The member limit condition is established by _compose when isinstance(members, (tuple, list)) and len(members) > limit.', 'stratbox.actions.cascades._composition'),
    ErrorDefinition('recipe.no_supported_representation', ErrorCategory.CATALOG, 'No supported representation', 'The no supported representation condition is established by Compiler.graph when not alternatives.', 'stratbox.actions.preparation.compilation', context_schema={'subject': ContextField('reference')}),
    ErrorDefinition('recipe.structured_format_required', ErrorCategory.CATALOG, 'Structured format required', "The structured format required condition is established by structured when fmt not in {'json', 'csv', 'dbf'}.", 'stratbox.actions.operations.records.extraction._extraction'),
    ErrorDefinition('recipe.unbounded_recursion', ErrorCategory.CATALOG, 'Unbounded recursion', 'The unbounded recursion condition is established by validate_catalog.envelope when len(path) > len(potential).', 'stratbox.actions.catalog.validation', context_schema={'subject': ContextField('reference')}),
    ErrorDefinition('recipe.undeclared_call', ErrorCategory.CATALOG, 'Undeclared call', 'The undeclared call condition is established by resolve_recipe when graph_calls(resolved.body) - allowed.', 'stratbox.actions.preparation.recipes'),
    ErrorDefinition('recipe.undeclared_port', ErrorCategory.CATALOG, 'Undeclared port', 'The undeclared port condition is established by validate_graph_body when not isinstance(reference, OutputRef).', 'stratbox.actions.catalog.validation'),
)
