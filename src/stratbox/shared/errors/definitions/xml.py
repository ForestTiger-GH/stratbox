"""Canonical xml failure definitions."""
from stratbox.shared.errors.contracts import ContextField, ErrorCategory, ErrorDefinition, RetryAdvice

DEFINITIONS = (
    ErrorDefinition('xml.dtd_forbidden', ErrorCategory.FORMAT, 'Dtd forbidden', 'The XML document contains a DTD or an external entity declaration. The bounded XML reader rejects these declarations before interpreting the document.', 'stratbox.core.formats.xml'),
    ErrorDefinition('xml.invalid', ErrorCategory.FORMAT, 'Invalid', 'The XML parser rejected malformed document syntax; no complete XML structure was accepted.', 'stratbox.core.formats.xml'),
    ErrorDefinition('xml.size_limit', ErrorCategory.FORMAT, 'Size limit', 'The size limit condition is established by inspect_xml when size > limit.', 'stratbox.core.formats.xml'),
    ErrorDefinition('xml.structure_limit', ErrorCategory.FORMAT, 'Structure limit', 'The structure limit condition is established by inspect_xml.opened when depth > _MAX_DEPTH or count > _MAX_NODES or len(attributes) > 128.', 'stratbox.core.formats.xml'),
    ErrorDefinition('xml.text_limit', ErrorCategory.FORMAT, 'Text limit', 'The text limit condition is established by inspect_xml.characters when text_sizes[-1] > text_limit.', 'stratbox.core.formats.xml'),
)
