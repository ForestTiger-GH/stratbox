"""Canonical port failure definitions."""
from stratbox.shared.errors.contracts import ContextField, ErrorCategory, ErrorDefinition, RetryAdvice

DEFINITIONS = (
    ErrorDefinition('port.duplicate_coverage_coordinate', ErrorCategory.CATALOG, 'Duplicate coverage coordinate', 'The duplicate coverage coordinate condition is established by PortContract.__post_init__ when len({item.identity for item in self.expected_coordinates}) != len(self.expected_coordinates).', 'stratbox.actions.model.contracts'),
    ErrorDefinition('port.invalid_coverage_coordinate', ErrorCategory.CATALOG, 'Invalid coverage coordinate', 'The invalid coverage coordinate condition is established by PortContract.__post_init__ when any((not isinstance(item, CoverageCoordinate) for item in self.expected_coordinates)).', 'stratbox.actions.model.contracts'),
    ErrorDefinition('port.invalid_outcomes', ErrorCategory.CATALOG, 'Invalid outcomes', "The invalid outcomes condition is established by PortContract.__post_init__ when not self.outcomes or not self.outcomes <= {'succeeded', 'partial', 'failed', 'unknown', 'cancelled'}.", 'stratbox.actions.model.contracts'),
    ErrorDefinition('port.invalid_type', ErrorCategory.CATALOG, 'Invalid type', 'The invalid type condition is established by PortContract.__post_init__ when not self.type_id or not isinstance(self.value_type, (type, tuple)).', 'stratbox.actions.model.contracts'),
    ErrorDefinition('port.invalid_qualification_requirement', ErrorCategory.CATALOG, 'Invalid qualification requirement', 'Port qualification requirements must be a bounded vector of typed requirements.', 'stratbox.actions.model.contracts'),
)
