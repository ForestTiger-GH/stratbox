"""Canonical profile failure definitions."""
from stratbox.shared.errors.contracts import ContextField, ErrorCategory, ErrorDefinition, RetryAdvice

DEFINITIONS = (
    ErrorDefinition('profile.closed', ErrorCategory.CONFIGURATION, 'Closed', 'The profile contract rejected the operation: closed.', 'stratbox.shared.profile'),
    ErrorDefinition('profile.effect_maintenance_required', ErrorCategory.CONFIGURATION, 'Effect maintenance required', 'The profile contract rejected the operation: effect maintenance required.', 'stratbox.shared.profile'),
    ErrorDefinition('profile.maintenance_limit_invalid', ErrorCategory.CONFIGURATION, 'Maintenance limit invalid', 'The profile contract rejected the operation: maintenance limit invalid.', 'stratbox.shared.profile'),
    ErrorDefinition('profile.owned_provider_override', ErrorCategory.CONFIGURATION, 'Owned provider override', 'The profile contract rejected the operation: owned provider override.', 'stratbox.shared.profile'),
    ErrorDefinition('profile.projection_maintenance_required', ErrorCategory.CONFIGURATION, 'Projection maintenance required', 'The profile contract rejected the operation: projection maintenance required.', 'stratbox.shared.profile'),
    ErrorDefinition('profile.reserve_invalid', ErrorCategory.CONFIGURATION, 'Reserve invalid', 'The profile contract rejected the operation: reserve invalid.', 'stratbox.shared.profile'),
    ErrorDefinition('profile.restore_incomplete', ErrorCategory.CONFIGURATION, 'Restore incomplete', 'The profile contract rejected the operation: restore incomplete.', 'stratbox.shared.profile'),
    ErrorDefinition('profile.settlement_disk_reserve', ErrorCategory.CONFIGURATION, 'Settlement disk reserve', 'The profile contract rejected the operation: settlement disk reserve.', 'stratbox.shared.profile'),
    ErrorDefinition('profile.writer_namespace_closed', ErrorCategory.CONFIGURATION, 'Writer namespace closed', 'The profile contract rejected the operation: writer namespace closed.', 'stratbox.shared.profile'),
)
