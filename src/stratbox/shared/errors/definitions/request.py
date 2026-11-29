"""Canonical request failure definitions."""
from stratbox.shared.errors.contracts import ContextField, ErrorCategory, ErrorDefinition, RetryAdvice

DEFINITIONS = (
    ErrorDefinition('request.ambiguous_body', ErrorCategory.INPUT, 'Ambiguous body', 'The ambiguous body condition is established by RequestSpec.__post_init__ when self.body is not None and self.form is not None.', 'stratbox.shared.data.materials.acquisition'),
    ErrorDefinition('request.invalid', ErrorCategory.INPUT, 'Invalid', "The invalid condition is established by RequestSpec.__post_init__ when self.method not in {'GET', 'POST', 'HEAD'} or type(self.max_bytes) is not int or self.max_bytes <= 0 or (type(self.timeout) not in (int, float)) or (not isfinite(self.timeout)) or (self.timeout <= 0).", 'stratbox.shared.data.materials.acquisition'),
    ErrorDefinition('request.locator_required', ErrorCategory.INPUT, 'Locator required', 'The locator required condition is established by request_prepare when not isinstance(locator, str).', 'stratbox.core.commands.materials'),
)
