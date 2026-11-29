"""Canonical definition failure definitions."""
from stratbox.shared.errors.contracts import ContextField, ErrorCategory, ErrorDefinition, RetryAdvice

DEFINITIONS = (
    ErrorDefinition('definition.command_composition', ErrorCategory.CATALOG, 'Command composition', 'The definition contract rejected the operation: command composition.', 'stratbox.shared.definition', context_schema={'subject':ContextField('reference')}),
    ErrorDefinition('definition.error_ref_required', ErrorCategory.CATALOG, 'Error ref required', 'The definition contract rejected the operation: error ref required.', 'stratbox.shared.definition', context_schema={'subject':ContextField('reference')}),
    ErrorDefinition('definition.id_required', ErrorCategory.CATALOG, 'Id required', 'The definition contract rejected the operation: id required.', 'stratbox.shared.definition'),
    ErrorDefinition('definition.invalid_ports', ErrorCategory.CATALOG, 'Invalid ports', 'The definition contract rejected the operation: invalid ports.', 'stratbox.shared.definition'),
    ErrorDefinition('definition.invalid_recipe', ErrorCategory.CATALOG, 'Invalid recipe', 'The definition contract rejected the operation: invalid recipe.', 'stratbox.shared.definition'),
    ErrorDefinition('definition.kind_namespace', ErrorCategory.CATALOG, 'Kind namespace', 'The definition contract rejected the operation: kind namespace.', 'stratbox.shared.definition', context_schema={'subject':ContextField('reference')}),
    ErrorDefinition('definition.output_contract_required', ErrorCategory.CATALOG, 'Output contract required', 'The definition contract rejected the operation: output contract required.', 'stratbox.shared.definition'),
    ErrorDefinition('definition.unknown_acceptance_output', ErrorCategory.CATALOG, 'Unknown acceptance output', 'The definition contract rejected the operation: unknown acceptance output.', 'stratbox.shared.definition'),
    ErrorDefinition('definition.unknown_stage_output', ErrorCategory.CATALOG, 'Unknown stage output', 'The definition contract rejected the operation: unknown stage output.', 'stratbox.shared.definition'),
)
