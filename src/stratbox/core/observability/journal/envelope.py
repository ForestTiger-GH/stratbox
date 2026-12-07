"""Normalize the shared metadata envelope for journal facts."""
from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, field
from types import MappingProxyType

from stratbox.shared.errors import Diagnostic, diagnostic_view
from stratbox.shared.errors.failures import DiagnosticReference


@dataclass(frozen=True, slots=True)
class FactContext:
    run_id: str
    scope_id: str = ''
    command_id: str | None = None
    physical_work_id: str | None = None
    attempt_id: str | None = None
    metadata: Mapping = field(default_factory=dict)
    catalog: object = None

    def __post_init__(self):
        object.__setattr__(self, 'metadata', MappingProxyType(dict(self.metadata)))


def fact_data(context, data):
    """Normalize fact metadata once while preserving explicit fields."""
    data = dict(data)
    diagnostic = data.get('diagnostic')
    if isinstance(diagnostic, Mapping):
        # The full occurrence lives in immutable details. These fixed
        # selectors support notifications without reading its context.
        for source, target in (('diagnostic_id', 'diagnostic_id'), ('code', 'diagnostic_code'),
                               ('severity', 'diagnostic_severity'), ('outcome', 'diagnostic_outcome')):
            if source in diagnostic:
                data[target] = diagnostic[source]
    if 'findings' in data:
        data['findings'] = tuple(
            diagnostic_view(value) if isinstance(value, Diagnostic) else
            {'diagnostic_id': value.diagnostic_id, 'code': value.code, 'retained': False}
            if isinstance(value, DiagnosticReference) else value for value in data['findings'])
    for name, value in context.metadata.items():
        data.setdefault(name, value)
    return data
