"""Canonical document failure definitions."""
from stratbox.shared.errors.contracts import ContextField, ErrorCategory, ErrorDefinition, RetryAdvice

DEFINITIONS = (
    ErrorDefinition('document.conversion_invalid', ErrorCategory.FORMAT, 'Conversion invalid', 'The document contract rejected the operation: conversion invalid.', 'stratbox.shared.document'),
    ErrorDefinition('document.docx_required', ErrorCategory.FORMAT, 'Docx required', 'The document contract rejected the operation: docx required.', 'stratbox.shared.document'),
    ErrorDefinition('document.format_unsupported', ErrorCategory.FORMAT, 'Format unsupported', 'The document contract rejected the operation: format unsupported.', 'stratbox.shared.document'),
    ErrorDefinition('document.input_limit', ErrorCategory.FORMAT, 'Input limit', 'The document contract rejected the operation: input limit.', 'stratbox.shared.document'),
    ErrorDefinition('document.pdf_limits', ErrorCategory.FORMAT, 'Pdf limits', 'The document contract rejected the operation: pdf limits.', 'stratbox.shared.document'),
)
