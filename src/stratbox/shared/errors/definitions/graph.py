"""Canonical graph failure definitions."""
from stratbox.shared.errors.contracts import ContextField, ErrorCategory, ErrorDefinition, RetryAdvice

DEFINITIONS = (
    ErrorDefinition('graph.cycle', ErrorCategory.CATALOG, 'Cycle', 'The graph contract rejected the operation: cycle.', 'stratbox.shared.graph', context_schema={'subject':ContextField('reference')}),
    ErrorDefinition('graph.definition_cycle', ErrorCategory.CATALOG, 'Definition cycle', 'The graph contract rejected the operation: definition cycle.', 'stratbox.shared.graph', context_schema={'subject':ContextField('reference')}),
    ErrorDefinition('graph.duplicate_step', ErrorCategory.CATALOG, 'Duplicate step', 'The graph contract rejected the operation: duplicate step.', 'stratbox.shared.graph'),
    ErrorDefinition('graph.forward_or_unknown_reference', ErrorCategory.CATALOG, 'Forward or unknown reference', 'The graph contract rejected the operation: forward or unknown reference.', 'stratbox.shared.graph', context_schema={'subject':ContextField('reference')}),
    ErrorDefinition('graph.invalid_collection_completion', ErrorCategory.CATALOG, 'Invalid collection completion', 'The graph contract rejected the operation: invalid collection completion.', 'stratbox.shared.graph'),
    ErrorDefinition('graph.invalid_collection_minimum', ErrorCategory.CATALOG, 'Invalid collection minimum', 'The graph contract rejected the operation: invalid collection minimum.', 'stratbox.shared.graph'),
    ErrorDefinition('graph.invalid_kind', ErrorCategory.CATALOG, 'Invalid kind', 'The graph contract rejected the operation: invalid kind.', 'stratbox.shared.graph', context_schema={'subject':ContextField('reference')}),
    ErrorDefinition('graph.invalid_map', ErrorCategory.CATALOG, 'Invalid map', 'The graph contract rejected the operation: invalid map.', 'stratbox.shared.graph'),
    ErrorDefinition('graph.invalid_map_kind', ErrorCategory.CATALOG, 'Invalid map kind', 'The graph contract rejected the operation: invalid map kind.', 'stratbox.shared.graph', context_schema={'subject':ContextField('reference')}),
    ErrorDefinition('graph.invalid_map_limits', ErrorCategory.CATALOG, 'Invalid map limits', 'The graph contract rejected the operation: invalid map limits.', 'stratbox.shared.graph', context_schema={'subject':ContextField('reference')}),
    ErrorDefinition('graph.invalid_optional_member', ErrorCategory.CATALOG, 'Invalid optional member', 'The graph contract rejected the operation: invalid optional member.', 'stratbox.shared.graph'),
    ErrorDefinition('graph.invalid_repeat_limit', ErrorCategory.CATALOG, 'Invalid repeat limit', 'The graph contract rejected the operation: invalid repeat limit.', 'stratbox.shared.graph', context_schema={'subject':ContextField('reference')}),
    ErrorDefinition('graph.map_output_required', ErrorCategory.CATALOG, 'Map output required', 'The graph contract rejected the operation: map output required.', 'stratbox.shared.graph', context_schema={'subject':ContextField('reference')}),
    ErrorDefinition('graph.port_mismatch', ErrorCategory.CATALOG, 'Port mismatch', 'The graph contract rejected the operation: port mismatch.', 'stratbox.shared.graph', context_schema={'subject':ContextField('reference')}),
    ErrorDefinition('graph.unknown_dispatch_alternative', ErrorCategory.CATALOG, 'Unknown dispatch alternative', 'The graph contract rejected the operation: unknown dispatch alternative.', 'stratbox.shared.graph'),
    ErrorDefinition('graph.unknown_input', ErrorCategory.CATALOG, 'Unknown input', 'The graph contract rejected the operation: unknown input.', 'stratbox.shared.graph', context_schema={'subject':ContextField('reference')}),
    ErrorDefinition('graph.unknown_obligation', ErrorCategory.CATALOG, 'Unknown obligation', 'The graph contract rejected the operation: unknown obligation.', 'stratbox.shared.graph'),
    ErrorDefinition('graph.unknown_output', ErrorCategory.CATALOG, 'Unknown output', 'The graph contract rejected the operation: unknown output.', 'stratbox.shared.graph', context_schema={'subject':ContextField('reference')}),
    ErrorDefinition('graph.unknown_parameter', ErrorCategory.CATALOG, 'Unknown parameter', 'The graph contract rejected the operation: unknown parameter.', 'stratbox.shared.graph', context_schema={'subject':ContextField('reference')}),
    ErrorDefinition('graph.unknown_step', ErrorCategory.CATALOG, 'Unknown step', 'The graph contract rejected the operation: unknown step.', 'stratbox.shared.graph', context_schema={'subject':ContextField('reference')}),
    ErrorDefinition('graph.unsupported_node', ErrorCategory.CATALOG, 'Unsupported node', 'The graph contract rejected the operation: unsupported node.', 'stratbox.shared.graph', context_schema={'subject':ContextField('reference')}),
)
