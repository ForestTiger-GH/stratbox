"""Mandatory fact publication followed by bounded optional observation."""
from __future__ import annotations

from dataclasses import dataclass, field
from collections.abc import Mapping
from types import MappingProxyType
from threading import Lock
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


class FactPublisher:
    """The journal commits authority; an observer only consumes committed facts."""
    def __init__(self, journal, observer=None):
        self.journal, self.observer = journal, observer
        self._published = self._failed = 0
        self._counter_lock = Lock()

    def append(self, context, kind, *, output_name=None, **data):
        if 'findings' in data:
            data['findings'] = tuple(
                diagnostic_view(value) if isinstance(value, Diagnostic) else
                {'diagnostic_id': value.diagnostic_id, 'code': value.code, 'retained': False}
                if isinstance(value, DiagnosticReference) else value for value in data['findings'])
        for name, value in context.metadata.items():
            data.setdefault(name, value)
        try:
            fact = self.journal.append(kind=kind, run_id=context.run_id, scope_id=context.scope_id,
                command_id=context.command_id, output_name=output_name,
                physical_work_id=context.physical_work_id, attempt_id=context.attempt_id, data=data)
        except Exception:
            with self._counter_lock:
                self._failed += 1
            raise
        with self._counter_lock:
            self._published += 1
        if self.observer is not None:
            self.observer.offer(fact, error_catalog=context.catalog)
        return fact

    @property
    def statistics(self):
        with self._counter_lock:
            return MappingProxyType({'published': self._published, 'failed': self._failed})
