"""Bounded occurrence registration with selected catalog and explicit fact ports."""
from __future__ import annotations

from dataclasses import dataclass
from collections.abc import Callable
from stratbox.shared.errors import Diagnostic, diagnostic_view
from stratbox.shared.errors.failures import DiagnosticReference
from stratbox.core.observability.diagnostics import (
    admit_diagnostic, contract_violation, diagnostic_for, normalize_exception)


@dataclass(frozen=True, slots=True)
class DiagnosticScope:
    catalog: object
    buffer: object
    location: object
    contract: object = None
    publish: Callable | None = None


class DiagnosticRegistry:
    """Retain causal identity while keeping omitted occurrences as small refs."""

    def normalize(self, scope, value, *, context=None, cause_refs=(), outcome='failed'):
        if isinstance(value, DiagnosticReference):
            return value
        if isinstance(value, Diagnostic):
            existing = scope.buffer.get(value.diagnostic_id)
            if existing is not None:
                return existing
            location = value.location if value.location.run_id == scope.location.run_id else scope.location
            return admit_diagnostic(value, catalog=scope.catalog, location=location, outcome=outcome)
        if isinstance(value, BaseException):
            return normalize_exception(value, catalog=scope.catalog, location=scope.location)[-1]
        return diagnostic_for(value, catalog=scope.catalog, location=scope.location,
            context=context, cause_refs=cause_refs, outcome=outcome)

    def retain(self, scope, occurrence, *, emergency=False, emit=True):
        if isinstance(occurrence, DiagnosticReference) or scope.buffer.seen_id(occurrence.diagnostic_id):
            return occurrence
        scope.buffer.append(occurrence, emergency=emergency)
        if emit and scope.publish is not None:
            scope.publish(occurrence.location.scope_id, diagnostic_view(occurrence))
        own_codes = ({ref.code for ref in (*scope.contract.direct_errors, *scope.contract.system_errors)}
                     if scope.contract is not None else None)
        if occurrence.code != 'diagnostic.contract_violation' and (
                occurrence.code not in scope.catalog or own_codes is not None and occurrence.code not in own_codes):
            self.retain(scope, contract_violation(occurrence, catalog=scope.catalog, location=occurrence.location),
                        emergency=emergency, emit=emit)
        return occurrence

    def record(self, scope, error, *, emergency=False, emit=True, return_occurrence=False):
        occurrences = normalize_exception(error, catalog=scope.catalog, location=scope.location)
        for occurrence in occurrences:
            self.retain(scope, occurrence, emergency=emergency, emit=emit)
        occurrence = occurrences[-1]
        retained = scope.buffer.get(occurrence.diagnostic_id)
        return retained or (occurrence if return_occurrence else DiagnosticReference(occurrence.diagnostic_id, occurrence.code))

    def findings(self, scope, values):
        result = []
        for value in values:
            if isinstance(value, Diagnostic) and value.location.run_id != scope.location.run_id:
                value = self.normalize(scope, value)
            self.retain(scope, value)
            result.append(scope.buffer.get(value.diagnostic_id) or DiagnosticReference(value.diagnostic_id, value.code))
        return tuple({item.diagnostic_id: item for item in result}.values())
