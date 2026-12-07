"""Publish ordinary facts and offer committed facts for optional observation."""
from __future__ import annotations

from threading import Lock
from types import MappingProxyType

from stratbox.core.observability.journal.envelope import fact_data


class FactPublisher:
    def __init__(self, journal, observer=None):
        self.journal, self.observer = journal, observer
        self._published = self._failed = self._observation_failed = 0
        self._counter_lock = Lock()

    def append(self, context, kind, *, output_name=None, reservation_id=None, **data):
        data = fact_data(context, data)
        try:
            fact = self.journal.append(kind=kind, run_id=context.run_id, scope_id=context.scope_id,
                command_id=context.command_id, output_name=output_name,
                physical_work_id=context.physical_work_id, attempt_id=context.attempt_id,
                reservation_id=reservation_id, data=data)
        except Exception:
            self.record_publication_failure()
            raise
        self.observe_committed(fact, error_catalog=context.catalog)
        return fact

    def observe_committed(self, fact, *, error_catalog=None):
        """Count the confirmed write and offer its fact to the optional queue."""
        with self._counter_lock:
            self._published += 1
        if self.observer is not None:
            try:
                self.observer.offer(fact, error_catalog=error_catalog)
            except Exception:
                with self._counter_lock:
                    self._observation_failed += 1

    def record_publication_failure(self):
        with self._counter_lock:
            self._failed += 1

    @property
    def statistics(self):
        with self._counter_lock:
            return MappingProxyType({'published': self._published, 'failed': self._failed,
                'observation_failed': self._observation_failed})
