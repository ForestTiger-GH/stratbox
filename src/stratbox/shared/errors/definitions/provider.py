"""Canonical provider failure definitions."""
from stratbox.shared.errors.contracts import ContextField, ErrorCategory, ErrorDefinition, RetryAdvice

DEFINITIONS = (
    ErrorDefinition('provider.binding_conflict', ErrorCategory.CONFIGURATION, 'Binding conflict', 'The binding conflict condition is established by select_provider when len(candidates) != 1.', 'stratbox.core.runtime.capabilities'),
    ErrorDefinition('provider.binding_mismatch', ErrorCategory.CONFIGURATION, 'Binding mismatch', 'The binding mismatch condition is established by preview_workbook when selected.provider is not worker.', 'stratbox.core.formats.spreadsheets.workbook_input'),
    ErrorDefinition('provider.capability_missing', ErrorCategory.CONFIGURATION, 'Capability missing', 'The capability missing condition is established by select_provider when not candidates.', 'stratbox.core.runtime.capabilities', context_schema={'subject': ContextField('reference')}),
    ErrorDefinition('provider.configuration_invalid', ErrorCategory.CONFIGURATION, 'Configuration invalid', 'A provider entry point failed during discovery or construction. The provider bundle cannot satisfy its configured runtime contract.', 'stratbox.core.runtime.providers'),
    ErrorDefinition('provider.guarantee_missing', ErrorCategory.CONFIGURATION, 'Guarantee missing', 'The guarantee missing condition is established by select_provider when not requirement.guarantees <= binding.capability.guarantees.', 'stratbox.core.runtime.capabilities'),
    ErrorDefinition('provider.missing', ErrorCategory.CONFIGURATION, 'Missing', "The missing condition is established by assess_plan when not (role in {'http', 'filestore', 'secrets'}).", 'stratbox.sdk.readiness', context_schema={'subject': ContextField('reference')}),
    ErrorDefinition('provider.not_configured', ErrorCategory.CONFIGURATION, 'Not configured', "The not configured condition is established by select_provider when binding.readiness not in {'ready', 'degraded'}.", 'stratbox.core.runtime.capabilities'),
    ErrorDefinition('provider.selection_required', ErrorCategory.CONFIGURATION, 'Selection required', 'The selection required condition is established by ProviderSelection.__post_init__ when self.provider_id is None and self.scope_id is None.', 'stratbox.core.runtime.capabilities'),
    ErrorDefinition('provider.unavailable', ErrorCategory.CONFIGURATION, 'Unavailable', 'The unavailable condition is established by ExecutionService.resolve_provider when value is None.', 'stratbox.core.execution.service', context_schema={'subject': ContextField('reference')}),
    ErrorDefinition('provider.undeclared', ErrorCategory.CONFIGURATION, 'Undeclared', 'The undeclared condition is established by CommandContext.provider when role not in declared.', 'stratbox.core.execution.context', context_schema={'subject': ContextField('reference')}),
)
