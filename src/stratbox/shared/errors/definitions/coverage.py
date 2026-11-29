"""Canonical coverage failure definitions."""
from stratbox.shared.errors.contracts import ContextField, ErrorCategory, ErrorDefinition, RetryAdvice

DEFINITIONS = (
    ErrorDefinition('coverage.axis_name_invalid', ErrorCategory.VALIDATION, 'Axis name invalid', 'The axis name invalid condition is established by CoverageDimension.__post_init__ when not isinstance(self.name, str) or not self.name or len(self.name) > 128.', 'stratbox.shared.data.coverage'),
    ErrorDefinition('coverage.selected_members_invalid', ErrorCategory.VALIDATION, 'Selected members invalid', 'The selected members invalid condition is established by SelectedScopeCoverage.__post_init__ when len(values) > 1000000 or len(values) != len(set(values)) or any((not isinstance(v, str) or not v for v in values)).', 'stratbox.shared.data.coverage'),
    ErrorDefinition('coverage.selected_scope_conflict', ErrorCategory.VALIDATION, 'Selected scope conflict', 'The selected scope conflict condition is established by SelectedScopeCoverage.__post_init__ when set(self.selected) & set(self.missing) or not set(self.missing) <= set(self.requested).', 'stratbox.shared.data.coverage'),
    ErrorDefinition('coverage.selected_scope_invalid', ErrorCategory.VALIDATION, 'Selected scope invalid', 'The selected scope invalid condition is established by SelectedScopeCoverage.__post_init__ when not self.parent_identity or not self.selector_identity or type(self.membership_closed) is not bool.', 'stratbox.shared.data.coverage'),
)
