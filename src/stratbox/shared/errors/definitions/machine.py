"""Canonical machine failure definitions."""
from stratbox.shared.errors.contracts import ContextField, ErrorCategory, ErrorDefinition, RetryAdvice

DEFINITIONS = (
    ErrorDefinition('machine.invalid_projection_limit', ErrorCategory.CONFIGURATION, 'Invalid projection limit', 'The invalid projection limit condition is established by project when type(max_items) is not int or max_items < 1 or type(max_depth) is not int or (max_depth < 1) or (type(max_text) is not int) or (max_text < 1) or (type(max_bytes) is not int) or (max_bytes < 128).', 'stratbox.sdk.machine'),
    ErrorDefinition('machine.invocation_required', ErrorCategory.CONFIGURATION, 'Invocation required', 'The invocation required condition is established by invoke when not isinstance(request, Mapping).', 'stratbox.sdk.machine'),
    ErrorDefinition('machine.nonfinite', ErrorCategory.CONFIGURATION, 'Nonfinite', 'The nonfinite condition is established by project.convert when not isfinite(item).', 'stratbox.sdk.machine'),
    ErrorDefinition('machine.request_field_type', ErrorCategory.CONFIGURATION, 'Request field type', 'The request field type condition is established by invoke when name in request and request[name] is not None and (not isinstance(request[name], Mapping)).', 'stratbox.sdk.machine'),
    ErrorDefinition('machine.string_keys_required', ErrorCategory.CONFIGURATION, 'String keys required', 'The string keys required condition is established by project.convert when not isinstance(key, str).', 'stratbox.sdk.machine'),
    ErrorDefinition('machine.unknown_request_fields', ErrorCategory.CONFIGURATION, 'Unknown request fields', 'The unknown request fields condition is established by invoke when request.keys() - allowed.', 'stratbox.sdk.machine'),
    ErrorDefinition('machine.unsupported_projection', ErrorCategory.CONFIGURATION, 'Unsupported projection', 'The unsupported projection condition is established by format_diagnostic when not isinstance(diagnostic, Diagnostic).', 'stratbox.sdk.formatting', context_schema={'subject': ContextField('reference')}),
)
