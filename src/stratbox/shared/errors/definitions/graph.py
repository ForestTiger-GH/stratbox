"""Canonical graph failure definitions."""
from stratbox.shared.errors.contracts import ContextField, ErrorCategory, ErrorDefinition, RetryAdvice

DEFINITIONS = (
    ErrorDefinition('graph.control_unavailable', ErrorCategory.INPUT, 'Graph control source unavailable',
        'The selected logical occurrence has no usable accepted value.',
        'stratbox.core.execution.graph.control', context_schema={
            'kind': ContextField('reference'), 'subject': ContextField('reference')}),
    ErrorDefinition('graph.control_invalid', ErrorCategory.VALIDATION, 'Invalid graph control input',
        'The declaration or resolved value cannot be evaluated by the graph control contract.',
        'stratbox.core.execution.graph.control', context_schema={
            'kind': ContextField('reference'), 'subject': ContextField('reference')}),
    ErrorDefinition('graph.control_read_failed', ErrorCategory.STORAGE, 'Graph control evidence read failed',
        'The canonical reader could not establish the evidence for a graph control decision.',
        'stratbox.core.execution.graph.control'),
    ErrorDefinition('graph.control_limit', ErrorCategory.RESOURCE, 'Graph control limit exceeded',
        'The control source or mandatory decision record exceeds its admitted bound.',
        'stratbox.core.execution.graph.control', context_schema={
            'dimension': ContextField('reference'), 'current': ContextField('int'),
            'limit': ContextField('int')}),
    ErrorDefinition('graph.cycle', ErrorCategory.CATALOG, 'Cycle', 'The cycle condition is established by validate_graph_body when not ready.', 'stratbox.actions.catalog.validation', context_schema={'subject': ContextField('reference')}),
    ErrorDefinition('graph.definition_cycle', ErrorCategory.CATALOG, 'Definition cycle', 'The definition cycle condition is established by Compiler.compile when limit is None.', 'stratbox.actions.preparation.compilation', context_schema={'subject': ContextField('reference')}),
    ErrorDefinition('graph.duplicate_step', ErrorCategory.CATALOG, 'Duplicate step', 'The duplicate step condition is established by GraphBody.__post_init__ when len(names) != len(set(names)).', 'stratbox.actions.model.graph'),
    ErrorDefinition('graph.forward_or_unknown_reference', ErrorCategory.CATALOG, 'Forward or unknown reference', 'The forward or unknown reference condition is established by Compiler.resolve when value.step not in results.', 'stratbox.actions.preparation.compilation', context_schema={'subject': ContextField('reference')}),
    ErrorDefinition('graph.invalid_collection_completion', ErrorCategory.CATALOG, 'Invalid collection completion', "The invalid collection completion condition is established by CollectCall.__post_init__ when self.completion not in {'all_selected', 'eligible_subset', 'diagnostic'}.", 'stratbox.actions.model.graph'),
    ErrorDefinition('graph.invalid_collection_minimum', ErrorCategory.CATALOG, 'Invalid collection minimum', 'The invalid collection minimum condition is established by CollectCall.__post_init__ when type(self.min_items) is not int or not 0 <= self.min_items <= len(self.items).', 'stratbox.actions.model.graph'),
    ErrorDefinition('graph.invalid_kind', ErrorCategory.CATALOG, 'Invalid kind', 'The invalid kind condition is established by validate_catalog when child.kind not in allowed.', 'stratbox.actions.catalog.validation', context_schema={'subject': ContextField('reference')}),
    ErrorDefinition('graph.invalid_map', ErrorCategory.CATALOG, 'Invalid map', "The invalid map condition is established by MapCall.__post_init__ when type(self.max_items) is not int or self.max_items < 0 or type(self.window) is not int or (self.window < 1) or (self.completion not in {'all_selected', 'eligible_subset'}).", 'stratbox.actions.model.graph'),
    ErrorDefinition('graph.invalid_map_kind', ErrorCategory.CATALOG, 'Invalid map kind', 'The invalid map kind condition is established by Compiler.graph when self.catalog.get(step.action_id).kind not in allowed.', 'stratbox.actions.preparation.compilation', context_schema={'subject': ContextField('reference')}),
    ErrorDefinition('graph.invalid_map_limits', ErrorCategory.CATALOG, 'Invalid map limits', "The invalid map limits condition is established by Compiler.graph when window < 1 or max_items < 0 or completion not in {'all_selected', 'eligible_subset'}.", 'stratbox.actions.preparation.compilation', context_schema={'subject': ContextField('reference')}),
    ErrorDefinition('graph.invalid_optional_member', ErrorCategory.CATALOG, 'Invalid optional member', 'The invalid optional member condition is established by CollectCall.__post_init__ when any((type(index) is not int or not 0 <= index < len(self.items) for index in self.optional_items)).', 'stratbox.actions.model.graph'),
    ErrorDefinition('graph.invalid_repeat_limit', ErrorCategory.CATALOG, 'Invalid repeat limit', 'The invalid repeat limit condition is established by Compiler.graph when limit < 1.', 'stratbox.actions.preparation.compilation', context_schema={'subject': ContextField('reference')}),
    ErrorDefinition('graph.map_output_required', ErrorCategory.CATALOG, 'Map output required', 'The map output required condition is established by Compiler.graph when step.output_port not in template.outputs.', 'stratbox.actions.preparation.compilation', context_schema={'subject': ContextField('reference')}),
    ErrorDefinition('graph.port_mismatch', ErrorCategory.CATALOG, 'Port mismatch', 'The port mismatch condition is established by validate_graph_body.connection when value is not None.', 'stratbox.actions.catalog.validation', context_schema={'subject': ContextField('reference')}),
    ErrorDefinition('graph.unknown_dispatch_alternative', ErrorCategory.CATALOG, 'Unknown dispatch alternative', 'The unknown dispatch alternative condition is established by DispatchCall.__post_init__ when (set(self.alternative_parameters) | set(self.omitted_inputs)) - self.alternatives.keys().', 'stratbox.actions.model.graph'),
    ErrorDefinition('graph.unknown_input', ErrorCategory.CATALOG, 'Unknown input', 'The unknown input condition is established by validate_graph_body.call when names - (child.inputs.keys() | child.entrances.keys()).', 'stratbox.actions.catalog.validation', context_schema={'subject': ContextField('reference')}),
    ErrorDefinition('graph.unknown_obligation', ErrorCategory.CATALOG, 'Unknown obligation', 'The unknown obligation condition is established by GraphBody.__post_init__ when not set(roots) <= set(names).', 'stratbox.actions.model.graph'),
    ErrorDefinition('graph.unknown_output', ErrorCategory.CATALOG, 'Unknown output', 'The unknown output condition is established by validate_graph_body when step.output_port not in child.outputs.', 'stratbox.actions.catalog.validation', context_schema={'subject': ContextField('reference')}),
    ErrorDefinition('graph.unknown_parameter', ErrorCategory.CATALOG, 'Unknown parameter', 'The unknown parameter condition is established by validate_graph_body.validate_reference when isinstance(reference, ParameterRef) and reference.name not in parameter_names.', 'stratbox.actions.catalog.validation', context_schema={'subject': ContextField('reference')}),
    ErrorDefinition('graph.unknown_step', ErrorCategory.CATALOG, 'Unknown step', 'The unknown step condition is established by Compiler.graph.visit when name not in steps.', 'stratbox.actions.preparation.compilation', context_schema={'subject': ContextField('reference')}),
    ErrorDefinition('graph.unsupported_node', ErrorCategory.CATALOG, 'Unsupported node', 'The unsupported node condition is established by Compiler.graph when not (isinstance(step, RepeatUntil)).', 'stratbox.actions.preparation.compilation', context_schema={'subject': ContextField('reference')}),
)
