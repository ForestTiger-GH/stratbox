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
        self._published = self._failed = self._observation_failed = 0
        self._counter_lock = Lock()

    def _data(self, context, data):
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

    def _publish(self, context, publish):
        try:
            fact = publish()
        except Exception:
            with self._counter_lock:
                self._failed += 1
            raise
        with self._counter_lock:
            self._published += 1
        if self.observer is not None:
            try:
                self.observer.offer(fact, error_catalog=context.catalog)
            except Exception:
                # Even failure of the optional queue admission occurs after
                # canonical publication and cannot revoke that commitment.
                with self._counter_lock:
                    self._observation_failed += 1
        return fact

    def append(self, context, kind, *, output_name=None, reservation_id=None, **data):
        data = self._data(context, data)
        return self._publish(context, lambda: self.journal.append(kind=kind,
            run_id=context.run_id, scope_id=context.scope_id,
            command_id=context.command_id, output_name=output_name,
            physical_work_id=context.physical_work_id, attempt_id=context.attempt_id,
            reservation_id=reservation_id, data=data))

    def commit_acceptance(self, context, *, commit_id, records,
                          kind='acceptance.committed', reservation_id=None, **data):
        """Observe one group only after its members and fact commit together."""
        data = self._data(context, data)
        expected = dict(records=records, kind=kind, run_id=context.run_id,
            scope_id=context.scope_id, command_id=context.command_id,
            physical_work_id=context.physical_work_id, attempt_id=context.attempt_id, data=data)
        def publish():
            try:
                return self.journal.commit_acceptance(commit_id=commit_id,
                    reservation_id=reservation_id, **expected)
            except Exception as failure:
                from stratbox.shared.errors.failures import ExecutionFailure, error_code
                if error_code(failure) in {'evidence.commit_conflict', 'acceptance.commit_conflict'}:
                    raise ExecutionFailure('acceptance.commit_conflict') from failure
                # A lost response may follow a successful durable transaction.
                # Resolve that exact content before classifying the candidate.
                try:
                    committed = self.journal.resolve_commit(commit_id, **expected)
                except Exception as error:
                    if error_code(error) in {'evidence.commit_conflict', 'acceptance.commit_conflict'}:
                        raise ExecutionFailure('acceptance.commit_conflict') from error
                    raise ExecutionFailure('acceptance.commit_unknown', outcome='unknown') from error
                if committed is not None:
                    return committed
                raise
        return self._publish(context, publish)

    @property
    def statistics(self):
        with self._counter_lock:
            return MappingProxyType({'published': self._published, 'failed': self._failed,
                'observation_failed': self._observation_failed})
