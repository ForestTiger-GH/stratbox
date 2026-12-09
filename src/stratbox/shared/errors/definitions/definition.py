"""Canonical definition failure definitions."""
from stratbox.shared.errors.contracts import ContextField, ErrorCategory, ErrorDefinition, RetryAdvice

DEFINITIONS = (
    ErrorDefinition('definition.invalid_action_stage', ErrorCategory.CATALOG,
        'Invalid action stage',
        'The declared action stage is outside the supported execution-stage vocabulary. Action grouping and output data stages have separate contracts.',
        'stratbox.actions.model'),
    ErrorDefinition('definition.invalid_data_stage', ErrorCategory.CATALOG,
        'Invalid output data stage',
        'An output declares an unsupported data stage or refers to an absent output port. Data stages classify produced values independently of the action stage.',
        'stratbox.actions.model'),
    ErrorDefinition('definition.command_composition', ErrorCategory.CATALOG, 'Command composition', 'The command composition condition is established by validate_catalog when definition.possible_calls or definition.recipe.', 'stratbox.actions.catalog.validation', context_schema={'subject': ContextField('reference')}),
    ErrorDefinition('definition.error_ref_required', ErrorCategory.CATALOG, 'Error ref required', 'The error ref required condition is established by validate_catalog when any((not isinstance(ref, ErrorRef) for ref in definition.direct_errors)).', 'stratbox.actions.catalog.validation', context_schema={'subject': ContextField('reference')}),
    ErrorDefinition('definition.id_required', ErrorCategory.CATALOG, 'Id required', 'The id required condition is established by ActionDefinition.__post_init__ when not self.id.', 'stratbox.actions.model.definitions'),
    ErrorDefinition('definition.invalid_access_requirements', ErrorCategory.CATALOG,
        'Invalid operation declaration',
        'Each declared operation requires a supported provider role, an operation in its vocabulary and one Boolean requirement per pair.',
        'stratbox.actions.model.access', context_schema={'subject': ContextField('reference')}),
    ErrorDefinition('definition.invalid_ports', ErrorCategory.CATALOG, 'Invalid ports', 'The invalid ports condition is established by ActionDefinition.__post_init__ when any((not isinstance(p, PortContract) for p in (*self.inputs.values(), *self.outputs.values()))).', 'stratbox.actions.model.definitions'),
    ErrorDefinition('definition.invalid_recipe', ErrorCategory.CATALOG, 'Invalid recipe', 'The invalid recipe condition is established by ActionDefinition.__post_init__ when self.recipe is not None and (not isinstance(self.recipe, MethodRef)).', 'stratbox.actions.model.definitions'),
    ErrorDefinition('definition.kind_namespace', ErrorCategory.CATALOG, 'Kind namespace', "The kind namespace condition is established by ActionDefinition.__post_init__ when not self.id.startswith(self.kind + '.').", 'stratbox.actions.model.definitions', context_schema={'subject': ContextField('reference')}),
    ErrorDefinition('definition.output_contract_required', ErrorCategory.CATALOG, 'Output contract required', 'The output contract required condition is established by op when set(outputs) - contracts.keys().', 'stratbox.actions.operations._builders'),
    ErrorDefinition('definition.unknown_acceptance_output', ErrorCategory.CATALOG, 'Unknown acceptance output', 'The unknown acceptance output condition is established by ActionDefinition.__post_init__ when not set(self.acceptance.coherent_outputs) <= self.outputs.keys().', 'stratbox.actions.model.definitions'),
    ErrorDefinition('definition.unknown_stage_output', ErrorCategory.CATALOG, 'Unknown stage output', 'The unknown stage output condition is established by ActionDefinition.__post_init__ when set(self.data_stages) - self.outputs.keys().', 'stratbox.actions.model.definitions'),
)
