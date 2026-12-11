"""Canonical document failure definitions."""
from stratbox.shared.errors.contracts import ContextField, ErrorCategory, ErrorDefinition, RetryAdvice

DEFINITIONS = (
    ErrorDefinition('document.conversion_invalid', ErrorCategory.FORMAT, 'Conversion invalid', "The conversion invalid condition is established by document_convert when converted.source_id not in {None, material.source_id} or len(converted.data) > limit or (not converted.data.startswith(b'PK')).", 'stratbox.core.formats.decoding'),
    ErrorDefinition('document.docx_required', ErrorCategory.FORMAT, 'DOCX required', 'The package lacks required word-processing document parts.', 'stratbox.core.formats.docx'),
    ErrorDefinition('document.format_unsupported', ErrorCategory.FORMAT, 'Format unsupported', "The format unsupported condition is established by document_decode when not (signature.startswith(b'%PDF-')).", 'stratbox.core.formats.decoding'),
    ErrorDefinition('document.input_limit', ErrorCategory.FORMAT, 'Input limit', "The input limit condition is established by document_decode when material.identity.size > _option(context, settings, 'max_bytes', 128 * 1024 ** 2).", 'stratbox.core.formats.decoding'),
    ErrorDefinition('document.pdf_limits', ErrorCategory.FORMAT, 'PDF limits', 'The PDF is encrypted or exceeds the admitted page count.', 'stratbox.core.formats.pdf'),
    ErrorDefinition('document.structure_limit', ErrorCategory.FORMAT, 'Document structure limit', 'The DOCX table grid exceeds the admitted cell count.', 'stratbox.core.formats.docx'),
    ErrorDefinition('document.text_limit', ErrorCategory.FORMAT, 'Document text limit', 'Extracted document text exceeds the admitted UTF-8 byte count.', 'stratbox.core.formats.decoding'),
)
