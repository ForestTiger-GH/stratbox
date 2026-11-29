"""Canonical table failure definitions."""
from stratbox.shared.errors.contracts import ContextField, ErrorCategory, ErrorDefinition, RetryAdvice

DEFINITIONS = (
    ErrorDefinition('table.semantic_specification_required', ErrorCategory.SCHEMA, 'Semantic specification required', 'Interpreting selected tables requires the domain method and settings defining their scientific meaning; the generic command cannot invent that interpretation.', 'stratbox.shared.table'),
    ErrorDefinition('table.source_specification_required', ErrorCategory.SCHEMA, 'Source specification required', 'Extracting domain tables requires a CommandSpec defining the selected physical layout; the generic extraction placeholder cannot choose a publisher layout.', 'stratbox.shared.table'),
)
