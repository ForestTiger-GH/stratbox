"""Canonical document failure definitions."""
from stratbox.shared.errors.contracts import ContextField, ErrorCategory, ErrorDefinition, RetryAdvice

DEFINITIONS = (
    ErrorDefinition('document.conversion_invalid', ErrorCategory.FORMAT, 'Conversion invalid', "The conversion invalid condition is established by document_convert when converted.source_id not in {None, material.source_id} or len(converted.data) > limit or (not converted.data.startswith(b'PK')).", 'stratbox.core.commands.decoding'),
    ErrorDefinition('document.docx_required', ErrorCategory.FORMAT, 'Docx required', "The docx required condition is established by document_decode when 'word/document.xml' not in package.namelist().", 'stratbox.core.commands.decoding'),
    ErrorDefinition('document.format_unsupported', ErrorCategory.FORMAT, 'Format unsupported', "The format unsupported condition is established by document_decode when not (signature.startswith(b'%PDF-')).", 'stratbox.core.commands.decoding'),
    ErrorDefinition('document.input_limit', ErrorCategory.FORMAT, 'Input limit', "The input limit condition is established by document_decode when material.identity.size > _option(context, settings, 'max_bytes', 128 * 1024 ** 2).", 'stratbox.core.commands.decoding'),
    ErrorDefinition('document.pdf_limits', ErrorCategory.FORMAT, 'Pdf limits', "The pdf limits condition is established by document_decode when reader.is_encrypted or len(reader.pages) > _option(context, settings, 'max_pages', 10000).", 'stratbox.core.commands.decoding'),
)
