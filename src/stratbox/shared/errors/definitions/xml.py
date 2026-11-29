"""Canonical xml failure definitions."""
from stratbox.shared.errors.contracts import ContextField, ErrorCategory, ErrorDefinition, RetryAdvice

DEFINITIONS = (
    ErrorDefinition('xml.dtd_forbidden', ErrorCategory.FORMAT, 'Dtd forbidden', 'The xml contract rejected the operation: dtd forbidden.', 'stratbox.shared.xml'),
    ErrorDefinition('xml.invalid', ErrorCategory.FORMAT, 'Invalid', 'The xml contract rejected the operation: invalid.', 'stratbox.shared.xml'),
    ErrorDefinition('xml.size_limit', ErrorCategory.FORMAT, 'Size limit', 'The xml contract rejected the operation: size limit.', 'stratbox.shared.xml'),
    ErrorDefinition('xml.structure_limit', ErrorCategory.FORMAT, 'Structure limit', 'The xml contract rejected the operation: structure limit.', 'stratbox.shared.xml'),
    ErrorDefinition('xml.text_limit', ErrorCategory.FORMAT, 'Text limit', 'The xml contract rejected the operation: text limit.', 'stratbox.shared.xml'),
)
