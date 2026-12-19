"""Canonical provider failure definitions."""
from stratbox.shared.errors.contracts import ContextField, ErrorCategory, ErrorDefinition

_SELECTION_CONTEXT = {
    'subject': ContextField('reference'),
    'phase': ContextField('enum', allowed_values=('discovery', 'selection', 'initialization')),
}

DEFINITIONS = (
    ErrorDefinition('provider.binding_conflict', ErrorCategory.CONFIGURATION, 'Binding conflict', 'Multiple candidates or conflicting origins prevent an unambiguous provider selection.', 'stratbox.core.runtime.capabilities', context_schema=_SELECTION_CONTEXT),
    ErrorDefinition('provider.binding_mismatch', ErrorCategory.CONFIGURATION, 'Binding mismatch', 'The binding mismatch condition is established by preview_workbook when selected.provider is not worker.', 'stratbox.core.formats.spreadsheets.workbook_input'),
    ErrorDefinition('provider.capability_missing', ErrorCategory.CONFIGURATION, 'Capability missing', 'No provider binding matches the requested capability or the selected adapter does not provide the requested operation.', 'stratbox.core.runtime.capabilities', context_schema=_SELECTION_CONTEXT),
    ErrorDefinition('provider.configuration_invalid', ErrorCategory.CONFIGURATION, 'Configuration invalid', 'Provider discovery or initialization failed to produce a valid runtime adapter.', 'stratbox.core.runtime.activation', context_schema=_SELECTION_CONTEXT),
    ErrorDefinition('provider.guarantee_missing', ErrorCategory.CONFIGURATION, 'Guarantee missing', 'The selected provider binding lacks a required guarantee.', 'stratbox.core.runtime.capabilities', context_schema=_SELECTION_CONTEXT),
    ErrorDefinition('provider.missing', ErrorCategory.CONFIGURATION, 'Missing', 'The runtime has neither an explicit provider nor a default recipe for the requested role.', 'stratbox.core.runtime.activation', context_schema=_SELECTION_CONTEXT),
    ErrorDefinition('provider.not_configured', ErrorCategory.CONFIGURATION, 'Not configured', 'The selected provider binding reports that its configuration is incomplete.', 'stratbox.core.runtime.capabilities', context_schema=_SELECTION_CONTEXT),
    ErrorDefinition('provider.optional_dependency_missing', ErrorCategory.CONFIGURATION, 'Required optional dependency is unavailable', 'The selected format or numerical backend cannot import its required module. Install the declared package extra or repair that dependency before retrying the selected action.', 'stratbox.core.runtime.dependencies', context_schema={'module': ContextField('reference', required=True), 'extra': ContextField('reference', required=True),
        'reason': ContextField('enum', allowed_values=('missing_module', 'missing_dependency', 'import_failed',
                                                       'missing_distribution', 'version_incompatible'))}),
    ErrorDefinition('provider.selection_required', ErrorCategory.CONFIGURATION, 'Selection required', 'The selection required condition is established by ProviderSelection.__post_init__ when self.provider_id is None and self.scope_id is None.', 'stratbox.core.runtime.capabilities'),
    ErrorDefinition('provider.unavailable', ErrorCategory.CONFIGURATION, 'Unavailable', 'The runtime role is explicitly disabled or its selected binding reports that the adapter is unavailable.', 'stratbox.core.runtime.activation', context_schema=_SELECTION_CONTEXT),
    ErrorDefinition('provider.undeclared', ErrorCategory.CONFIGURATION, 'Undeclared', 'The command did not declare the requested provider role or operation.', 'stratbox.core.execution.context', context_schema={'subject': ContextField('reference')}),
)
