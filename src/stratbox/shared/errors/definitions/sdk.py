"""Canonical sdk failure definitions."""
from stratbox.shared.errors.contracts import ContextField, ErrorCategory, ErrorDefinition, RetryAdvice

DEFINITIONS = (
    ErrorDefinition('sdk.snapshot_capacity_exhausted', ErrorCategory.RESOURCE,
        'Snapshot ownership capacity exhausted',
        'The SDK cannot retain another immutable catalog snapshot or its live owner within the configured bound. Release unused intents or plans before preparing another overlay.',
        'stratbox.sdk.client', default_retry=RetryAdvice.AFTER_RESOURCE_REVIEW,
        context_schema={'dimension': ContextField('enum', required=True, allowed_values=('snapshots', 'owners')),
                        'current': ContextField('int', required=True, minimum=0),
                        'limit': ContextField('int', required=True, minimum=1)}),
    ErrorDefinition('sdk.snapshot_invalid', ErrorCategory.CONFIGURATION,
        'Invalid catalog snapshot',
        'The supplied snapshot is not an immutable CatalogSnapshot assembled from action, domain and error definitions.',
        'stratbox.sdk.client'),
    ErrorDefinition('sdk.template_unknown', ErrorCategory.INPUT,
        'Unknown prepared template',
        'The requested template identity does not belong to this prepared plan. Select a template reported by its bounded plan description.',
        'stratbox.sdk.machine', context_schema={'subject': ContextField('reference')}),
    ErrorDefinition('sdk.action_required', ErrorCategory.CONFIGURATION, 'Action required', 'The action required condition is established by StrategyBox.intent when not (isinstance(action, str)).', 'stratbox.sdk.client'),
    ErrorDefinition('sdk.closed', ErrorCategory.CONFIGURATION, 'Closed', 'The closed condition is established by StrategyBox._check_open when self._closed.', 'stratbox.sdk.client'),
    ErrorDefinition('sdk.intent_arguments', ErrorCategory.CONFIGURATION, 'Intent arguments', 'The intent arguments condition is established by StrategyBox.intent when any((value is not None for value in arguments)).', 'stratbox.sdk.client'),
    ErrorDefinition('sdk.kind_invalid', ErrorCategory.CONFIGURATION, 'Kind invalid', "The kind invalid condition is established by StrategyBox.discover when kind not in {None, 'command', 'operation', 'scenario', 'cascade'}.", 'stratbox.sdk.client'),
    ErrorDefinition('sdk.page_invalid', ErrorCategory.CONFIGURATION, 'Page invalid', 'The page invalid condition is established by format_result when type(max_diagnostics) is not int or not 1 <= max_diagnostics <= 200.', 'stratbox.sdk.formatting'),
    ErrorDefinition('sdk.prepared_plan_arguments', ErrorCategory.CONFIGURATION, 'Prepared plan arguments', 'The prepared plan arguments condition is established by StrategyBox.submit when any((value is not None for value in (inputs, parameters, target, outputs, constraints, anchor))).', 'stratbox.sdk.client'),
    ErrorDefinition('sdk.query_invalid', ErrorCategory.CONFIGURATION, 'Query invalid', 'The query invalid condition is established by SourceAPI.page when not (query is None or isinstance(query, str)).', 'stratbox.sdk.client'),
    ErrorDefinition('sdk.request_arguments', ErrorCategory.CONFIGURATION, 'Request arguments', 'The request arguments condition is established by StrategyBox.intent when any((value is not None for value in arguments)).', 'stratbox.sdk.client'),
    ErrorDefinition('sdk.snapshot_arguments', ErrorCategory.CONFIGURATION, 'Snapshot arguments', 'The snapshot arguments condition is established by StrategyBox.__init__ when any((value is not None for value in (catalog, domains, errors))).', 'stratbox.sdk.client'),
)
