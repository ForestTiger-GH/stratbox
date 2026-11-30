"""Canonical failure definitions, occurrences and safe public projections."""
from stratbox.shared.errors.catalog import ErrorCatalog, standard_error_catalog
from stratbox.shared.errors.contracts import ContextField, DiagnosticContract, DisclosurePolicy, ErrorCategory, ErrorDefinition, ErrorRef, RetryAdvice, Severity, error_refs
from stratbox.shared.errors.exceptions import StratboxError, StratboxKeyError, StratboxTypeError, StratboxValueError, StratboxRuntimeError
from stratbox.shared.errors.occurrence import Diagnostic, DiagnosticBuffer, DiagnosticLocation, SafeCauseSnapshot
from stratbox.shared.errors.projection import diagnostic_view, error_definition_view

__all__ = ["ContextField","Diagnostic","DiagnosticBuffer","DiagnosticContract","DiagnosticLocation",
    "DisclosurePolicy","ErrorCatalog","ErrorCategory","ErrorDefinition","ErrorRef","RetryAdvice",
    "SafeCauseSnapshot","Severity","StratboxError","StratboxKeyError","StratboxTypeError",
    "StratboxValueError","StratboxRuntimeError","diagnostic_view","error_definition_view","error_refs","standard_error_catalog"]
