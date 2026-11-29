"""Canonical failure definitions, occurrences and safe public projections."""
from .catalog import ErrorCatalog, standard_error_catalog
from .contracts import (ContextField, DiagnosticContract, DisclosurePolicy, ErrorCategory,
                        ErrorDefinition, ErrorRef, RetryAdvice, Severity, error_refs)
from .exceptions import StratboxError, StratboxKeyError, StratboxTypeError, StratboxValueError, StratboxRuntimeError
from .occurrence import Diagnostic, DiagnosticBuffer, DiagnosticLocation, SafeCauseSnapshot
from .projection import diagnostic_view, error_definition_view

__all__ = ["ContextField","Diagnostic","DiagnosticBuffer","DiagnosticContract","DiagnosticLocation",
    "DisclosurePolicy","ErrorCatalog","ErrorCategory","ErrorDefinition","ErrorRef","RetryAdvice",
    "SafeCauseSnapshot","Severity","StratboxError","StratboxKeyError","StratboxTypeError",
    "StratboxValueError","StratboxRuntimeError","diagnostic_view","error_definition_view","error_refs","standard_error_catalog"]
